import traci
import time

SUMO_BINARY = "sumo-gui"
SUMO_CONFIG = r"D:\traffic-simulator\sumo\intersection\intersection.sumocfg"

traci.start([SUMO_BINARY, "-c", SUMO_CONFIG])

tls_id = "center"

step = 0
min_green_time = 30
last_switch = 0
current_phase = 0

traci.trafficlight.setPhase(tls_id, current_phase)

# --- Metrics ---
total_waiting_time = 0
total_vehicles_seen = 0

while step < 600:
    traci.simulationStep()

    lanes = traci.lane.getIDList()

    ns_wait = 0
    ew_wait = 0

    for lane in lanes:
        halting = traci.lane.getLastStepHaltingNumber(lane)

        if "north_center" in lane or "south_center" in lane:
            ns_wait += halting
        elif "east_center" in lane or "west_center" in lane:
            ew_wait += halting

    # Adaptive switching logic
    if step - last_switch > min_green_time:
        if ns_wait > ew_wait and current_phase != 0:
            current_phase = 0
            traci.trafficlight.setPhase(tls_id, 0)
            last_switch = step
        elif ew_wait > ns_wait and current_phase != 2:
            current_phase = 2
            traci.trafficlight.setPhase(tls_id, 2)
            last_switch = step

    # --- Collect metrics ---
    veh_ids = traci.vehicle.getIDList()

    for veh in veh_ids:
        total_waiting_time += traci.vehicle.getWaitingTime(veh)

    total_vehicles_seen += len(veh_ids)

    step += 1

traci.close()

# Final result
avg_wait = total_waiting_time / total_vehicles_seen if total_vehicles_seen > 0 else 0
print("\nFINAL AVERAGE WAITING TIME:", avg_wait)
