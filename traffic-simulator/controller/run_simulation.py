import traci
import time

SUMO_BINARY = "sumo-gui"
SUMO_CONFIG = r"D:\traffic-simulator\sumo\intersection\intersection.sumocfg"

traci.start([SUMO_BINARY, "-c", SUMO_CONFIG])

step = 0

while step < 200:
    traci.simulationStep()

    # Get vehicle count in simulation
    veh_count = traci.vehicle.getIDCount()
    print(f"Step {step}, Vehicles in network: {veh_count}")

    step += 1
    time.sleep(0.1)

traci.close()
