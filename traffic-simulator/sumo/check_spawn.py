import time
import traci
import sys

DEFAULT_PORT = 8813
DURATION = 60  # seconds to observe
INTERVAL = 1.0  # seconds between polls
RETRIES = 60
RETRY_DELAY = 1.0

def connect_with_retries(port):
    print(f"Connecting to SUMO on port {port}...")
    attempts = 0
    while attempts < RETRIES:
        try:
            traci.connect(host='127.0.0.1', port=port)
            if traci.isConnected():
                print('Connected to SUMO via TraCI')
                return True
        except Exception as e:
            attempts += 1
            print(' Retrying in 1 seconds')
            print(e)
            time.sleep(RETRY_DELAY)
    print(f'Error connecting to SUMO: Could not connect in {RETRIES} tries')
    return False


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_PORT
    duration = int(sys.argv[2]) if len(sys.argv) > 2 else DURATION

    if not connect_with_retries(port):
        sys.exit(1)

    # Print available routes and flows
    try:
        routes = traci.route.getIDList()
        print(f"Loaded routes ({len(routes)}):", routes[:20])
    except Exception:
        print('traci.route.getIDList() not available or no routes loaded')

    try:
        flows = traci.flow.getIDList()
        print(f"Loaded flows ({len(flows)}):", flows[:20])
    except Exception:
        print('traci.flow.getIDList() not available or no flows loaded')

    start = time.time()
    last_departed = 0
    spawned_total = 0
    try:
        while time.time() - start < duration:
            try:
                sim_time = traci.simulation.getTime()
                departed = traci.simulation.getDepartedNumber()
                arrived = traci.simulation.getArrivedNumber()
                veh_ids = traci.vehicle.getIDList()
                veh_count = len(veh_ids)
                new_spawned = departed - last_departed
                spawned_total += max(0, new_spawned)
                last_departed = departed

                print(f"t={sim_time:.1f}s | departed_total={departed} | arrived_total={arrived} | in_network={veh_count} | newly_spawned={new_spawned}")
                if veh_count > 0:
                    print('  sample IDs ->', veh_ids[:20])

                time.sleep(INTERVAL)
            except Exception as exc:
                print('Error during polling:', exc)
                break

        print('\nObservation complete')
        print(f'Total departed observed: {departed}, total spawned (interval sum): {spawned_total}')

    except KeyboardInterrupt:
        print('Interrupted by user')
    finally:
        try:
            traci.close()
        except Exception:
            pass


if __name__ == '__main__':
    main()
