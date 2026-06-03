import traci

SUMO_BINARY = "sumo-gui"
SUMO_CONFIG = r"D:\traffic-simulator\sumo\corridor\corridor.sumocfg"

traci.start([SUMO_BINARY, "-c", SUMO_CONFIG])

for tls in traci.trafficlight.getIDList():
    print(f"\nTLS {tls}")
    logic = traci.trafficlight.getAllProgramLogics(tls)[0]
    for i, phase in enumerate(logic.phases):
        print(f"Phase {i}: {phase.state}")

traci.close()
