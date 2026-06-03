import traci
import random
import numpy as np
import pickle
import time

alpha = 0.1
gamma = 0.9
epsilon = 1.0
epsilon_decay = 0.99
epsilon_min = 0.05

episodes = 120
simulation_steps = 1500

Q = {}

SUMO_BINARY = "sumo"
SUMO_CONFIG = r"D:\traffic-simulator\sumo\corridor\corridor.sumocfg"

def safe_phase_switch(tls_id, target):
    current = traci.trafficlight.getPhase(tls_id)

    if current in [1,3]:
        return False

    if current == 0 and target == 2:
        traci.trafficlight.setPhase(tls_id,1)
        return True
    elif current == 2 and target == 0:
        traci.trafficlight.setPhase(tls_id,3)
        return True
    return False

def get_state(corridor, cross, phase, green_bucket):
    return (
        min(corridor//5, 10),
        min(cross//5, 10),
        phase,
        green_bucket
    )

for ep in range(episodes):

    print(f"\n===== EPISODE {ep+1} =====")

    traci.start([SUMO_BINARY, "-c", SUMO_CONFIG, "--time-to-teleport", "300"])

    traci.trafficlight.setPhase("A", 0)

    step = 0
    green_timer = 20
    current_phase = 0
    total_reward = 0

    while step < simulation_steps:

        traci.simulationStep()

        lanes = traci.lane.getIDList()

        corridor = 0
        cross = 0

        for lane in lanes:
            if lane.startswith("A_B"):
                corridor += traci.lane.getLastStepHaltingNumber(lane)
            elif lane.startswith(("northA","southA","westA")):
                cross += traci.lane.getLastStepHaltingNumber(lane)

        green_bucket = min(green_timer // 5, 5)
        state = get_state(corridor, cross,current_phase,green_bucket)

        if state not in Q:
            Q[state] = [0,0,0]

        # ------------------------------
        # Only choose action when timer expires
        # ------------------------------
        if green_timer <= 0:

            if random.random() < epsilon:
                action = random.choice([0,1,2])
            else:
                action = np.argmax(Q[state])

            extension = [10,20,30][action]
            green_timer = extension

            # Smart phase decision
            if corridor > cross + 3:
                target = 2
            elif cross > corridor + 3:
                target = 0
            else:
                target = current_phase

            if target != current_phase:
                if safe_phase_switch("A", target):
                    current_phase = target

            # -------- Reward & Q update happens HERE --------
            reward = - (corridor**2 + cross**2 + abs(corridor - cross))
            total_reward += reward

            next_state = get_state(corridor, cross,current_phase,green_bucket)

            if next_state not in Q:
                Q[next_state] = [0,0,0]

            Q[state][action] += alpha * (
                reward + gamma * max(Q[next_state]) - Q[state][action]
            )

        green_timer -= 1
        step += 1
    traci.close()

    epsilon = max(epsilon_min, epsilon * epsilon_decay)

    print("Episode reward:", total_reward)
    print("Epsilon:", epsilon)

with open("hybrid_qtable.pkl", "wb") as f:
    pickle.dump(Q, f)

print("\nHybrid training completed.")