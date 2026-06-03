import traci
import pickle
import numpy as np

SUMO_BINARY = "sumo-gui"
SUMO_CONFIG = r"D:\traffic-simulator\sumo\corridor\corridor.sumocfg"

# Load trained Q-table
with open("qtable.pkl", "rb") as f:
    Q = pickle.load(f)

# MUST MATCH TRAINING STATE FUNCTION
def get_state(corridor, cross, phase):
    return (
        min(corridor // 3, 15),
        min(cross // 3, 15),
        phase
    )

traci.start([SUMO_BINARY, "-c", SUMO_CONFIG])

traci.trafficlight.setPhase("A", 0)

step = 0
simulation_steps = 1500
last_switch = 0
min_green = 15

total_wait_time = 0
total_departed = 0

while step < simulation_steps:

    traci.simulationStep()
    total_departed += traci.simulation.getDepartedNumber()

    for v in traci.vehicle.getIDList():
        total_wait_time += traci.vehicle.getWaitingTime(v)

    lanes = traci.lane.getIDList()

    corridor = 0
    cross = 0

    for lane in lanes:
        if lane.startswith("A_B"):
            corridor += traci.lane.getLastStepHaltingNumber(lane)
        elif lane.startswith(("northA", "southA", "westA")):
            cross += traci.lane.getLastStepHaltingNumber(lane)

    current_phase = traci.trafficlight.getPhase("A")
    state = get_state(corridor, cross, current_phase)

    # If unseen state → do nothing (stay in current phase)
    if state in Q:
        action = np.argmax(Q[state])
        desired_phase = 0 if action == 0 else 2
    else:
        desired_phase = current_phase

    # Enforce minimum green
    if step - last_switch >= min_green:
        if current_phase != desired_phase:

            # Switch to yellow first
            if current_phase == 0 and desired_phase == 2:
                traci.trafficlight.setPhase("A", 1)
            elif current_phase == 2 and desired_phase == 0:
                traci.trafficlight.setPhase("A", 3)

            last_switch = step

    step += 1


print("\n==============================")
print("RL MODE RESULTS")
print("==============================")
print("Total Vehicles Departed:", total_departed)
print("Vehicles Still in Network:", traci.vehicle.getIDCount())
print("Total Accumulated Waiting Time:", total_wait_time)
print("==============================")

traci.close()
