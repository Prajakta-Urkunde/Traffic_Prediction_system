import traci
import numpy as np
import random
import argparse
import os
import time

SUMO_BINARY = "sumo"
SUMO_CONFIG = r"D:\traffic-simulator\sumo\corridor\corridor.sumocfg"

# --- Configuration for adaptive controller ---
MIN_GREEN = 15        # seconds (increased from 10 to clear longer queues)
MAX_GREEN = 50        # seconds (increased from 40 to handle peak traffic)
YELLOW_DURATION = 3   # seconds (must match net XML)
PRED_HISTORY = 20     # steps to keep arrival history
COORD_OFFSET_MIN = 8  # min anticipation offset
COORD_OFFSET_MAX = 12 # max anticipation offset

# --- Emergency Vehicle Priority Configuration (HARD PREEMPTION MODE) ---
EMERGENCY_VEHICLE_TYPE = 'emergency'  # Vehicle type ID for emergency vehicles
EMERGENCY_DETECTION_DISTANCE = 150  # Distance in meters to detect emergency vehicle
EMERGENCY_CLEARANCE_DISTANCE = 50   # Distance after junction to consider emergency cleared
EMERGENCY_LOG_FILE = 'emergency.log'  # Log file for emergency events

# Phase mapping in net.xml: per tlLogic we use sequence
DIRECTION_TO_PHASE = { 'N':0, 'S':2, 'E':4, 'W':6 }
PHASE_YELLOW = {0:1, 2:3, 4:5, 6:7}

# Incoming lane mapping per junction (incoming lanes names in net.xml)
INCOMING = {
    'A': {
        'N': ['northA_A_0','northA_A_1'],
        'E': ['B_A_0','B_A_1'],
        'S': ['southA_A_0','southA_A_1'],
        'W': ['westA_A_0','westA_A_1']
    },
    'B': {
        'N': ['northB_B_0','northB_B_1'],
        'E': ['eastB_B_0','eastB_B_1'],
        'S': ['southB_B_0','southB_B_1'],
        'W': ['A_B_0','A_B_1']
    }
}

# --- Adaptive controller state ---
simulation_steps = 1500

def simulate_run(run_idx, sumo_binary, log_file):
    global controller, anticipations, step, total_wait, total_departed, emergency_events_count, EMERGENCY_LOG_FILE

    # initialize per-run state
    step = 0
    controller = {
        'A': {
            'current_dir': 'N',
            'green_timer': MIN_GREEN,
            'since_green_start': 0,
            'arrival_history': {d: [] for d in ['N','E','S','W']},
            'prev_lane_counts': {d: 0 for d in ['N','E','S','W']},
            'emergency_active': False,
            'emergency_lane': None,
            'emergency_vehicle_id': None,
        },
        'B': {
            'current_dir': 'N',
            'green_timer': MIN_GREEN,
            'since_green_start': 0,
            'arrival_history': {d: [] for d in ['N','E','S','W']},
            'prev_lane_counts': {d: 0 for d in ['N','E','S','W']},
            'emergency_active': False,
            'emergency_lane': None,
            'emergency_vehicle_id': None,
        }
    }
    anticipations = {}

    total_wait = 0
    total_departed = 0
    emergency_events_count = 0

    # set the emergency log file for this run
    EMERGENCY_LOG_FILE = log_file

    # initialize traffic lights to NORTH green (after TraCI connection established)
    try:
        traci.trafficlight.setPhase('A', DIRECTION_TO_PHASE['N'])
        traci.trafficlight.setPhase('B', DIRECTION_TO_PHASE['N'])
    except Exception:
        # If TraCI not connected yet, will be set after connection in main
        pass

    # Initialize emergency log
    try:
        open(EMERGENCY_LOG_FILE, 'w').close()  # Clear previous log for this run
        log_emergency_event("=" * 80)
        log_emergency_event("EMERGENCY VEHICLE HARD PREEMPTION LOG")
        log_emergency_event("=" * 80)
        log_emergency_event(f"Simulation start: Run {run_idx}")
        log_emergency_event(f"Emergency Vehicle Type: {EMERGENCY_VEHICLE_TYPE}")
        log_emergency_event(f"Detection Distance: {EMERGENCY_DETECTION_DISTANCE}m")
        log_emergency_event(f"Clearance Distance: {EMERGENCY_CLEARANCE_DISTANCE}m")
        log_emergency_event(f"Mode: HARD - Full signal override, all other lanes RED")
        log_emergency_event("=" * 80 + "\n")
    except Exception as e:
        print(f"Warning: Could not initialize emergency log: {e}")

    # main simulation loop
    while step < simulation_steps:
        traci.simulationStep()
        total_departed += traci.simulation.getDepartedNumber()

        # Log emergency vehicle count every 100 steps for debugging
        if step % 100 == 0:
            emergency_count = 0
            emergency_lanes = {}
            try:
                for v in traci.vehicle.getIDList():
                    try:
                        if traci.vehicle.getTypeID(v) == EMERGENCY_VEHICLE_TYPE:
                            emergency_count += 1
                            lane_id = traci.vehicle.getLaneID(v)
                            emergency_lanes[lane_id] = emergency_lanes.get(lane_id, 0) + 1
                    except Exception:
                        pass
            except Exception:
                pass
            if emergency_count > 0:
                lanes_str = ", ".join([f"{l}({c})" for l, c in sorted(emergency_lanes.items())])
                log_emergency_event(f"Step {step}: {emergency_count} emergency vehicles in network. Lanes: {lanes_str}")

        # accumulate waiting time for stats
        try:
            for v in traci.vehicle.getIDList():
                try:
                    total_wait += traci.vehicle.getWaitingTime(v)
                except Exception:
                    pass
        except Exception:
            pass

        # apply any scheduled anticipations (coordination)
        apply_anticipations(step)

        # update arrival histories by measuring lane count differences
        for j in ['A','B']:
            lane_counts = get_lane_counts(j)
            for d in ['N','E','S','W']:
                prev = controller[j]['prev_lane_counts'].get(d, 0)
                cur = lane_counts.get(d, 0)
                arrivals = max(0, cur - prev)
                hist = controller[j]['arrival_history'][d]
                hist.append(arrivals)
                if len(hist) > PRED_HISTORY:
                    hist.pop(0)
                controller[j]['prev_lane_counts'][d] = cur

        # for each junction decide whether to keep green or switch
        for j in ['A','B']:
            info = controller[j]
            info['since_green_start'] += 1

            # emergency detection & handling
            emergency_lane, emergency_vehicle_id = detect_emergency_vehicles(j)
            if emergency_lane is not None and not info['emergency_active']:
                info['emergency_active'] = True
                info['emergency_lane'] = emergency_lane
                info['emergency_vehicle_id'] = emergency_vehicle_id
                emergency_events_count += 1
                log_emergency_event(f"Step {step}: {j} - EMERGENCY ACTIVATED for {emergency_vehicle_id} approaching from {emergency_lane}")

            if info['emergency_active'] and info['emergency_vehicle_id'] is not None:
                try:
                    distance = get_vehicle_distance_to_junction(info['emergency_vehicle_id'], j)
                    if distance is None:
                        info['emergency_active'] = False
                        log_emergency_event(f"Step {step}: {j} - Emergency {info['emergency_vehicle_id']} CLEARED (vehicle left simulation)")
                    elif distance > EMERGENCY_CLEARANCE_DISTANCE:
                        info['emergency_active'] = False
                        log_emergency_event(f"Step {step}: {j} - Emergency {info['emergency_vehicle_id']} CLEARED (distance={distance:.1f}m > {EMERGENCY_CLEARANCE_DISTANCE}m)")
                except Exception:
                    pass

            # ===== HYBRID PRIORITY ALGORITHM =====
            # Step 1: Compute pressures for ALL directions (emergency + normal traffic)
            queues = get_queues(j)
            pressures = {}
            for d in ['N','E','S','W']:
                pred = predict_next(info['arrival_history'][d])
                pressures[d] = compute_pressure(queues[d], pred)
            
            # Step 2: Check for emergency in each direction
            emergency_direction = None
            if info['emergency_active']:
                emergency_direction = info['emergency_lane']
                # BOOST pressure for emergency direction to prioritize it
                pressures[emergency_direction] = pressures[emergency_direction] + 1000  # very high priority
                log_emergency_event(f"Step {step}: {j} - HYBRID: Emergency in {emergency_direction}, BOOSTED priority (queue={queues[emergency_direction]}, pressure={pressures[emergency_direction]})")
            
            current_dir = info['current_dir']
            
            # Step 3: Decide next direction based on hybrid pressures
            if info['since_green_start'] < MIN_GREEN:
                # Stay green for minimum time
                pass
            else:
                # Pick direction with highest pressure (emergency gets boosted priority)
                best_dir = max(pressures, key=pressures.get)
                
                if best_dir != current_dir:
                    # Switch signal: go through yellow phase
                    cur_phase = DIRECTION_TO_PHASE[current_dir]
                    yellow_phase = PHASE_YELLOW[cur_phase]
                    traci.trafficlight.setPhase(j, yellow_phase)
                    
                    for _ in range(YELLOW_DURATION):
                        traci.simulationStep()
                        step += 1
                        total_departed += traci.simulation.getDepartedNumber()
                        for v in traci.vehicle.getIDList():
                            try:
                                total_wait += traci.vehicle.getWaitingTime(v)
                            except Exception:
                                pass
                        apply_anticipations(step)
                        for jj in ['A','B']:
                            lane_counts = get_lane_counts(jj)
                            for dd in ['N','E','S','W']:
                                prev = controller[jj]['prev_lane_counts'].get(dd, 0)
                                cur = lane_counts.get(dd, 0)
                                arrivals = max(0, cur - prev)
                                hist = controller[jj]['arrival_history'][dd]
                                hist.append(arrivals)
                                if len(hist) > PRED_HISTORY:
                                    hist.pop(0)
                                controller[jj]['prev_lane_counts'][dd] = cur
                    
                    new_phase = DIRECTION_TO_PHASE[best_dir]
                    traci.trafficlight.setPhase(j, new_phase)
                    info['current_dir'] = best_dir
                    info['since_green_start'] = 0
                    
                    # Step 4: ADAPTIVE GREEN TIME
                    # If this direction has emergency, extend green time MORE
                    # Otherwise, extend based on adaptive traffic pressure
                    base_green_time = compute_green_time(queues[best_dir])
                    
                    if best_dir == emergency_direction:
                        # Emergency direction: add extra time for emergency clearance
                        extra_green = 5  # extra 5 seconds for emergency to pass
                        dynamic_green_time = min(base_green_time + extra_green, MAX_GREEN)
                        log_emergency_event(f"Step {step}: {j} - HYBRID: {best_dir} now GREEN (EMERGENCY mode), green_time={dynamic_green_time}s (base={base_green_time}s + extra={extra_green}s)")
                    else:
                        # Normal direction: extend green time based on OTHER directions' pressure
                        other_dirs = [d for d in ['N','E','S','W'] if d != best_dir]
                        max_other_pressure = max(pressures[d] for d in other_dirs) if other_dirs else 0
                        
                        # If other directions have high traffic too, don't stay green as long
                        if max_other_pressure > 0.3:  # threshold for "high traffic"
                            dynamic_green_time = min(base_green_time, MAX_GREEN * 0.8)  # reduce green time to let other dirs go sooner
                        else:
                            dynamic_green_time = base_green_time
                        
                        log_emergency_event(f"Step {step}: {j} - HYBRID: {best_dir} now GREEN (normal mode), green_time={dynamic_green_time}s (base={base_green_time}s, max_other_pressure={max_other_pressure:.2f})")
                    
                    info['green_timer'] = dynamic_green_time
                
                # Coordination: if current direction has capacity, boost connected junction
                if j == 'A' and info['current_dir'] == 'E':
                    offset = step + random.randint(COORD_OFFSET_MIN, COORD_OFFSET_MAX)
                    boost = int(max(1, queues['E'] * 0.5))
                    schedule_anticipation(offset, 'B', 'W', boost)
                if j == 'B' and info['current_dir'] == 'W':
                    offset = step + random.randint(COORD_OFFSET_MIN, COORD_OFFSET_MAX)
                    boost = int(max(1, queues['W'] * 0.5))
                    schedule_anticipation(offset, 'A', 'E', boost)

        step += 1

    # end while

    # print results
    print("\n" + "=" * 80)
    print("SIMULATION RESULTS - ADAPTIVE CONTROL WITH HYBRID EMERGENCY PRIORITY")
    print("=" * 80)
    print("\n--- TRAFFIC STATISTICS ---")
    print(f"Total Departed: {total_departed}")
    print(f"Still in Network: {traci.vehicle.getIDCount()}")
    print(f"Total Waiting Time: {total_wait}")
    print("\n--- EMERGENCY VEHICLE HYBRID PRIORITY ---")
    print(f"Emergency Preemption Events: {emergency_events_count}")
    print("(Smart hybrid mode: emergency lane gets BOOSTED priority + extended green time)")
    print("(Normal traffic also gets adaptive dynamic green times based on congestion)")
    print("(All decisions logged to 'emergency.log' for analysis)")

    print("\n--- JUNCTION STATE ---")
    for junction in ['A', 'B']:
        info = controller[junction]
        veh_count_ns = 0
        veh_count_ew = 0
        for d, lanes in INCOMING[junction].items():
            if d in ['N', 'S']:
                veh_count_ns += sum_lane_vals(lanes, traci.lane.getLastStepVehicleNumber)
            else:
                veh_count_ew += sum_lane_vals(lanes, traci.lane.getLastStepVehicleNumber)
        print(f"\n  Junction {junction}:")
        print(f"    Current Direction: {info['current_dir']}")
        print(f"    N/S Queue: {veh_count_ns}")
        print(f"    E/W Queue: {veh_count_ew}")

    print("\n" + "=" * 80)
    print(f"Emergency priority events logged to: {EMERGENCY_LOG_FILE}")
    print("=" * 80 + "\n")

    traci.close()

# For each intersection: track current direction ('N','E','S','W'), timers, and arrival history
controller = {
    'A': {
        'current_dir': 'N',
        'green_timer': MIN_GREEN,
        'since_green_start': 0,
        'arrival_history': {d: [] for d in ['N','E','S','W']},
        'prev_lane_counts': {d: 0 for d in ['N','E','S','W']},
        # Emergency preemption tracking
        'emergency_active': False,        # Is emergency preemption currently active?
        'emergency_lane': None,           # Which lane has emergency vehicle
        'emergency_vehicle_id': None,     # ID of emergency vehicle
    },
    'B': {
        'current_dir': 'N',
        'green_timer': MIN_GREEN,
        'since_green_start': 0,
        'arrival_history': {d: [] for d in ['N','E','S','W']},
        'prev_lane_counts': {d: 0 for d in ['N','E','S','W']},
        # Emergency preemption tracking
        'emergency_active': False,        # Is emergency preemption currently active?
        'emergency_lane': None,           # Which lane has emergency vehicle
        'emergency_vehicle_id': None,     # ID of emergency vehicle
    }
}

# scheduled anticipations: map step -> list of (junction, direction, amount)
# These will be initialized per-run inside simulate_run


def sum_lane_vals(lanes, fn):
    """Sum a lane function (fn) for an iterable of lane ids."""
    s = 0
    for lane in lanes:
        try:
            s += fn(lane)
        except Exception:
            # lane might not exist in some configs; ignore
            pass
    return s


# ====================================
# EMERGENCY VEHICLE HARD PREEMPTION
# ====================================
# Hard preemption mode: Emergency vehicles trigger FULL SIGNAL OVERRIDE.
# All normal lanes turn RED immediately.
# Only emergency lane turns GREEN.
# Normal traffic stops.
# After emergency clears junction, normal adaptive control resumes.
# ====================================

def get_vehicle_distance_to_junction(vehicle_id, junction):
    """
    Calculate approximate distance from vehicle to junction center.
    Returns distance in meters, or None if unable to calculate.
    """
    try:
        x, y = traci.vehicle.getPosition(vehicle_id)
        # Junction centers (from network XML)
        if junction == 'A':
            jx, jy = 200.0, 200.0  # Junction A position
        else:  # junction == 'B'
            jx, jy = 500.0, 200.0  # Junction B position
        
        distance = ((x - jx)**2 + (y - jy)**2) ** 0.5
        return distance
    except Exception:
        return None

def log_emergency_event(message):
    """Log emergency priority events to file."""
    try:
        with open(EMERGENCY_LOG_FILE, 'a') as f:
            f.write(f"{message}\n")
    except Exception:
        pass


def detect_emergency_vehicles(junction):
    """
    SMART EMERGENCY DETECTION & PRIORITY
    =====================================
    Detect if there's an emergency vehicle within EMERGENCY_DETECTION_DISTANCE
    of the junction. Returns the FIRST detected emergency vehicle.
    
    Args:
        junction (str): 'A' or 'B'
    
    Returns: tuple (emergency_lane, vehicle_id) or (None, None)
        - emergency_lane: Direction ('N', 'S', 'E', 'W') where emergency is approaching
        - vehicle_id: ID of the emergency vehicle
        Returns (None, None) if no emergency detected
    """
    try:
        vehicle_ids = traci.vehicle.getIDList()
    except Exception:
        return None, None
    
    # Count for debugging
    emergency_count = 0
    checked_count = 0
    
    for vehicle_id in vehicle_ids:
        try:
            # Check if this is an emergency vehicle
            vehicle_type = traci.vehicle.getTypeID(vehicle_id)
            if vehicle_type != EMERGENCY_VEHICLE_TYPE:
                continue
            
            emergency_count += 1
            checked_count += 1
            
            # Check distance to junction
            distance = get_vehicle_distance_to_junction(vehicle_id, junction)
            if distance is None or distance > EMERGENCY_DETECTION_DISTANCE:
                continue  # Too far away
            
            # Get the vehicle's lane
            try:
                lane_id = traci.vehicle.getLaneID(vehicle_id)
            except Exception:
                continue
            
            # Check which direction queue this vehicle is in
            lane_found = False
            for direction, incoming_lanes in INCOMING[junction].items():
                if lane_id in incoming_lanes:
                    lane_found = True
                    # DETECTED: log emergency vehicle detection
                    try:
                        log_emergency_event(f"Step {step}: {junction} - DETECTED emergency {vehicle_id} on lane {lane_id} (direction={direction}, distance={distance:.1f}m)")
                    except Exception:
                        pass
                    return direction, vehicle_id  # Found emergency in this direction
            
            # If we got here, emergency is close but not in incoming lanes (might be in junction internal)
            # Still count it and log for debugging
            if distance < EMERGENCY_DETECTION_DISTANCE:
                try:
                    log_emergency_event(f"Step {step}: {junction} - Emergency {vehicle_id} close ({distance:.1f}m) but NOT in INCOMING (lane={lane_id})")
                except Exception:
                    pass
        except Exception:
            pass
    
    return None, None


# Soft priority boost is now applied only at phase transition decision
# (see main loop below) - not as a separate function


def get_queues(junction):
    """Return dict of queue lengths per direction for a junction."""
    q = {}
    for d, lanes in INCOMING[junction].items():
        q[d] = sum_lane_vals(lanes, traci.lane.getLastStepHaltingNumber)
    return q

def get_lane_counts(junction):
    """Return dict of total vehicles on incoming lanes per direction."""
    counts = {}
    for d, lanes in INCOMING[junction].items():
        counts[d] = sum_lane_vals(lanes, traci.lane.getLastStepVehicleNumber)
    return counts

def predict_next(arrivals):
    """Predict next arrival using simple moving average over arrival history."""
    if not arrivals:
        return 0.0
    return float(sum(arrivals))/len(arrivals)

def compute_pressure(queue_len, predicted_arrival):
    return queue_len + predicted_arrival

def compute_green_time(queue_len):
    # More aggressive green time scaling: 1 second per 2 vehicles in queue
    g = MIN_GREEN + int(queue_len * 1.0)
    return max(MIN_GREEN, min(g, MAX_GREEN))

def schedule_anticipation(at_step, junction, direction, amount):
    anticipations.setdefault(at_step, []).append((junction, direction, amount))

def apply_anticipations(current_step):

    if current_step in anticipations:
        for (j, d, amt) in anticipations[current_step]:
            # apply synthetic arrival to arrival_history (as if arrivals occurred)
            hist = controller[j]['arrival_history'][d]
            hist.append(amt)
            if len(hist) > PRED_HISTORY:
                hist.pop(0)
        del anticipations[current_step]

# NOTE: Main simulation loop moved into simulate_run(); use the CLI entrypoint at the
# bottom of this file to run multiple reproductions and select GUI vs headless.


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--gui', action='store_true', help='Use sumo-gui instead of headless sumo')
    parser.add_argument('--runs', type=int, default=1, help='Number of reproductions to run')
    args = parser.parse_args()

    for run in range(1, args.runs + 1):
        sumo_bin = 'sumo-gui' if args.gui else 'sumo'
        log_file = 'emergency.log' if args.runs == 1 else f'emergency_run_{run}.log'
        print(f"Starting run {run}/{args.runs} with {sumo_bin}; log -> {log_file}")
        traci.start([sumo_bin, '-c', SUMO_CONFIG])
        # wait for TraCI connection to be fully ready
        for attempt in range(30):
            try:
                _ = traci.simulation.getTime()
                break
            except Exception:
                time.sleep(0.1)
        else:
            print('Warning: TraCI connection not responding after start')
        simulate_run(run, sumo_bin, log_file)