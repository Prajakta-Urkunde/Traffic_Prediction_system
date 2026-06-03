#!/usr/bin/env python3
"""
EVSP Integration Test - Runs full EVSP system with emergency routes
Combines the rl_hybrid_test.py controller with emergency test routes
"""

import sys
import traci
import numpy as np
import random

print("=" * 80)
print("EVSP INTEGRATION TEST - EMERGENCY VEHICLE DETECTION & PREEMPTION")
print("=" * 80)

# ============================================================================
# CONFIGURATION - USE EMERGENCY TEST ROUTES
# ============================================================================

SUMO_BINARY = "sumo"
SUMO_CONFIG = r"D:\traffic-simulator\sumo\corridor\corridor.sumocfg"
EMERGENCY_ROUTES = r"D:\traffic-simulator\sumo\corridor\corridor_emergency_test.rou.xml"

# EVSP Configuration
MIN_GREEN = 10
MAX_GREEN = 40
YELLOW_DURATION = 3
PRED_HISTORY = 20
COORD_OFFSET_MIN = 8
COORD_OFFSET_MAX = 12

EMERGENCY_VEHICLE_TYPE = 'emergency'
EMERGENCY_GREEN_TIME = 50
EMERGENCY_CLEARANCE_MARGIN = 5
MIN_EMERGENCY_SWITCH_GAP = 10
EMERGENCY_LOG_FILE = r"D:\traffic-simulator\emergency.log"

DIRECTION_TO_PHASE = { 'N':0, 'S':2, 'E':4, 'W':6 }
PHASE_YELLOW = {0:1, 2:3, 4:5, 6:7}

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

print(f"\nConfiguration:")
print(f"  SUMO: {SUMO_BINARY}")
print(f"  Routes: EMERGENCY TEST ROUTES")
print(f"  Emergency Type: {EMERGENCY_VEHICLE_TYPE}")
print(f"  Yellow Duration: {YELLOW_DURATION}s")
print(f"  Min Emergency Gap: {MIN_EMERGENCY_SWITCH_GAP}s")

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def log_event(message):
    try:
        with open(EMERGENCY_LOG_FILE, 'a') as f:
            f.write(f"{message}\n")
    except:
        pass

def sum_lane_vals(lanes, fn):
    s = 0
    for lane in lanes:
        try:
            s += fn(lane)
        except:
            pass
    return s

def detect_emergencies():
    emergencies = {}
    try:
        vehicles = traci.vehicle.getIDList()
    except:
        return emergencies
    
    for vid in vehicles:
        try:
            vtype = traci.vehicle.getTypeID(vid)
            if vtype != EMERGENCY_VEHICLE_TYPE:
                continue
            
            lane = traci.vehicle.getLaneID(vid)
            for j in ['A', 'B']:
                for d, lns in INCOMING[j].items():
                    if lane in lns:
                        emergencies[j] = (vid, d)
                        break
                if j in emergencies:
                    break
        except:
            pass
    
    return emergencies

def start_emergency(junction, vid, direction, step, controller):
    info = controller[junction]
    info['emergency'] = True
    info['emergency_info'] = {'vid': vid, 'direction': direction, 'started_at': step}
    log_event(f"\n{step}: *** ACTIVATE EMERGENCY ***")
    log_event(f"  Junction: {junction}")
    log_event(f"  Vehicle: {vid}")
    log_event(f"  Direction: {direction}")
    
    if info['current_dir'] != direction:
        cur_phase = DIRECTION_TO_PHASE[info['current_dir']]
        yellow_phase = PHASE_YELLOW[cur_phase]
        traci.trafficlight.setPhase(junction, yellow_phase)
        for _ in range(YELLOW_DURATION):
            traci.simulationStep()
        traci.trafficlight.setPhase(junction, DIRECTION_TO_PHASE[direction])
        info['current_dir'] = direction
        log_event(f"  Yellow transition complete, set GREEN for {direction}")

def is_cleared(vid, junction):
    try:
        lane = traci.vehicle.getLaneID(vid)
        road = traci.vehicle.getRoadID(vid)
    except:
        return True
    
    all_incoming = [l for dirs in INCOMING[junction].values() for l in dirs]
    if lane in all_incoming:
        return False
    if road.startswith(f':{junction}_'):
        return False
    return True

def clear_emergency(junction, step, controller):
    info = controller[junction]
    vid = None
    if info.get('emergency_info'):
        vid = info['emergency_info'].get('vid')
    
    duration = 0
    if info.get('emergency_info'):
        duration = step - info['emergency_info']['started_at']
    
    info['emergency'] = False
    info['emergency_info'] = None
    info['since_green_start'] = 0
    info['green_timer'] = MIN_GREEN
    
    log_event(f"\n{step}: *** RESTORE NORMAL ***")
    log_event(f"  Junction: {junction}")
    log_event(f"  Vehicle: {vid}")
    log_event(f"  Duration: {duration}s")

# ============================================================================
# START SIMULATION
# ============================================================================

print(f"\nStarting SUMO with emergency test routes...")
try:
    traci.start([
        SUMO_BINARY,
        "-c", SUMO_CONFIG,
        "--route-files", EMERGENCY_ROUTES,
        "--step-length", "1",
        "--verbose", "false"
    ])
    print("✓ SUMO started successfully\n")
except Exception as e:
    print(f"✗ Failed to start SUMO: {e}")
    sys.exit(1)

# ============================================================================
# INITIALIZE
# ============================================================================

# Clear log
try:
    open(EMERGENCY_LOG_FILE, 'w').close()
    log_event("=" * 80)
    log_event("EMERGENCY VEHICLE SIGNAL PREEMPTION TEST")
    log_event("=" * 80)
    log_event("Starting test with emergency test routes\n")
except:
    pass

# Initialize controller
controller = {
    'A': {
        'current_dir': 'N',
        'green_timer': MIN_GREEN,
        'since_green_start': 0,
        'emergency': False,
        'emergency_info': None,
        'last_emergency_step': None,
    },
    'B': {
        'current_dir': 'N',
        'green_timer': MIN_GREEN,
        'since_green_start': 0,
        'emergency': False,
        'emergency_info': None,
        'last_emergency_step': None,
    }
}

traci.trafficlight.setPhase('A', DIRECTION_TO_PHASE['N'])
traci.trafficlight.setPhase('B', DIRECTION_TO_PHASE['N'])

# ============================================================================
# SIMULATION LOOP
# ============================================================================

print("Running simulation with EVSP system...\n")

step = 0
max_steps = 500
emergency_activations = 0
emergency_clearances = 0

try:
    while step < max_steps:
        traci.simulationStep()
        
        # Check for emergencies each step
        emergencies = detect_emergencies()
        
        for junction in ['A', 'B']:
            info = controller[junction]
            
            # Check if emergency detected
            if junction in emergencies:
                vid, direction = emergencies[junction]
                
                # If not in emergency mode, activate
                if not info.get('emergency', False):
                    emergency_activations += 1
                    start_emergency(junction, vid, direction, step, controller)
                    print(f"Step {step}: ✓ EMERGENCY ACTIVATED at {junction} - {vid} ({direction})")
                else:
                    # Keep green for emergency direction
                    try:
                        ep = DIRECTION_TO_PHASE[info['emergency_info']['direction']]
                        traci.trafficlight.setPhase(junction, ep)
                    except:
                        pass
                
                # Check if cleared
                if is_cleared(info['emergency_info']['vid'], junction):
                    emergency_clearances += 1
                    clear_emergency(junction, step, controller)
                    print(f"Step {step}: ✓ EMERGENCY CLEARED at {junction}")
            else:
                # No emergency - check if we need to clear
                if info.get('emergency', False):
                    if is_cleared(info['emergency_info']['vid'], junction):
                        emergency_clearances += 1
                        clear_emergency(junction, step, controller)
                        print(f"Step {step}: ✓ EMERGENCY CLEARED at {junction}")
        
        # Progress indicator
        if step % 100 == 0:
            veh_count = len(traci.vehicle.getIDList())
            print(f"Step {step}: {veh_count} vehicles in network")
        
        step += 1

except KeyboardInterrupt:
    print("\n⚠ Simulation interrupted by user")
except Exception as e:
    print(f"\n✗ Error: {e}")
    import traceback
    traceback.print_exc()
finally:
    traci.close()
    print("\n✓ SUMO closed")

# ============================================================================
# RESULTS
# ============================================================================

print("\n" + "=" * 80)
print("TEST RESULTS")
print("=" * 80)

print(f"\nSimulation Steps: {step}")
print(f"Emergency Activations: {emergency_activations}")
print(f"Emergency Clearances: {emergency_clearances}")

# Check log
print(f"\nEmergency Log Content:")
print("-" * 80)
try:
    with open(EMERGENCY_LOG_FILE, 'r') as f:
        lines = f.readlines()
        for line in lines[-30:]:  # Last 30 lines
            print(line.rstrip())
except Exception as e:
    print(f"Could not read log: {e}")

print("\n" + "=" * 80)

if emergency_activations > 0:
    print(f"\n✅ SUCCESS! {emergency_activations} emergency events detected and handled!")
    print("   Full log saved to: D:\\traffic-simulator\\emergency.log")
else:
    print("\n⚠️  No emergencies detected - check vehicle types in test routes")

print("=" * 80 + "\n")
