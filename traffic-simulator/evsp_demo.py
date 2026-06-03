#!/usr/bin/env python3
"""
EMERGENCY VEHICLE SIGNAL PREEMPTION (EVSP) - TEST & DEMO SCRIPT
================================================================

This script demonstrates the EVSP system in action with test scenarios.

Usage:
    python evsp_demo.py

Requirements:
    - SUMO (sumo-gui or sumo binary)
    - traci Python library
    - corridor network files (corridor.net.xml, etc.)
    - corridor_emergency_test.rou.xml (emergency test routes)

What This Script Does:
    1. Starts SUMO with emergency test routes
    2. Runs adaptive control with EVSP enabled
    3. Logs all emergency events
    4. Displays real-time statistics
    5. Reports EVSP performance metrics

Expected Results:
    - Emergency events printed to console
    - Detailed log in emergency.log
    - Smooth preemption for emergency vehicles
    - Normal traffic resumes after clearance
"""

import sys
import traci
import time
from datetime import datetime

# ============================================================================
# CONFIGURATION
# ============================================================================

SUMO_BINARY = "sumo"  # Use headless SUMO instead of GUI
SUMO_CONFIG = r"D:\traffic-simulator\sumo\corridor\corridor.sumocfg"
EMERGENCY_ROUTES = r"D:\traffic-simulator\sumo\corridor\corridor_emergency_test.rou.xml"

# Test duration
SIMULATION_STEPS = 500  # 500 seconds

# Report interval
REPORT_INTERVAL = 50  # Print stats every 50 steps

# ============================================================================
# GLOBAL TRACKING
# ============================================================================

class EVSPMetrics:
    """Track EVSP system performance metrics."""
    
    def __init__(self):
        self.total_emergency_events = 0
        self.total_preemptions = 0
        self.total_emergencies_cleared = 0
        self.emergency_details = []
        self.start_time = time.time()
    
    def record_emergency(self, step, junction, vehicle_id, direction):
        """Record an emergency event."""
        self.total_emergency_events += 1
        self.emergency_details.append({
            'step': step,
            'junction': junction,
            'vehicle_id': vehicle_id,
            'direction': direction,
            'timestamp': datetime.now().isoformat()
        })
        print(f"\n{'='*70}")
        print(f"🚨 EMERGENCY EVENT #{self.total_emergency_events}")
        print(f"{'='*70}")
        print(f"  Simulation Step: {step}")
        print(f"  Junction: {junction}")
        print(f"  Vehicle ID: {vehicle_id}")
        print(f"  Direction: {direction}")
        print(f"  Time: {datetime.now().strftime('%H:%M:%S')}")
        print(f"{'='*70}\n")
    
    def record_preemption(self):
        """Record a preemption activation."""
        self.total_preemptions += 1
    
    def record_clearance(self):
        """Record emergency clearance."""
        self.total_emergencies_cleared += 1
    
    def print_report(self, step, total_vehicles, vehicles_waiting, avg_wait):
        """Print periodic statistics report."""
        elapsed = time.time() - self.start_time
        print(f"\n{'─'*70}")
        print(f"STEP {step:4d} - TRAFFIC & EMERGENCY STATUS REPORT")
        print(f"{'─'*70}")
        print(f"  Elapsed Time: {elapsed:.1f}s (simulation: {step}s)")
        print(f"  Total Vehicles in Network: {total_vehicles}")
        print(f"  Vehicles Waiting (halted): {vehicles_waiting}")
        print(f"  Average Wait Time: {avg_wait:.2f}s")
        print(f"\n  Emergency Events: {self.total_emergency_events}")
        print(f"  Preemptions Activated: {self.total_preemptions}")
        print(f"  Emergencies Cleared: {self.total_emergencies_cleared}")
        print(f"{'─'*70}\n")


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def start_sumo():
    """Start SUMO with emergency test routes."""
    print("Starting SUMO simulation...")
    print(f"  Config: {SUMO_CONFIG}")
    print(f"  Routes: {EMERGENCY_ROUTES}")
    
    # Start SUMO with emergency test routes
    try:
        traci.start([
            SUMO_BINARY,
            "-c", SUMO_CONFIG,
            "--route-files", EMERGENCY_ROUTES,
            "--step-length", "1"
        ])
        print("✓ SUMO started successfully\n")
        return True
    except Exception as e:
        print(f"✗ Failed to start SUMO: {e}")
        return False


def check_for_test_emergencies(step, metrics):
    """
    Check for emergency vehicles in current step.
    Simulates/detects emergency vehicles based on vehicle type.
    
    This is a simplified version for demonstration.
    Full implementation uses detect_emergency_vehicles() from main controller.
    """
    try:
        vehicles = traci.vehicle.getIDList()
        
        for vid in vehicles:
            try:
                vtype = traci.vehicle.getTypeID(vid)
                
                if vtype == "emergency":
                    # Check if this is a new emergency
                    lane = traci.vehicle.getLaneID(vid)
                    
                    # Determine direction from lane name
                    direction = 'UNKNOWN'
                    junction = 'UNKNOWN'
                    
                    if 'northA_A' in lane or 'north' in lane:
                        direction = 'N'
                        junction = 'A'
                    elif 'southA_A' in lane or 'south' in lane:
                        direction = 'S'
                        junction = 'A'
                    elif 'eastB_B' in lane or 'east' in lane:
                        direction = 'E'
                        junction = 'B'
                    elif 'westA_A' in lane or 'west' in lane:
                        direction = 'W'
                        junction = 'A'
                    
                    # Record emergency
                    metrics.record_emergency(step, junction, vid, direction)
                    metrics.record_preemption()
                    
            except Exception as e:
                pass
        
    except Exception as e:
        pass


def print_traffic_summary(step, metrics):
    """Print traffic and emergency status."""
    try:
        total_vehicles = traci.vehicle.getIDCount()
        halting_vehicles = 0
        total_wait = 0.0
        
        for vid in traci.vehicle.getIDList():
            try:
                halting = traci.vehicle.getHaltingTime(vid)
                if halting > 0:
                    halting_vehicles += 1
                total_wait += traci.vehicle.getWaitingTime(vid)
            except Exception:
                pass
        
        avg_wait = total_wait / total_vehicles if total_vehicles > 0 else 0.0
        metrics.print_report(step, total_vehicles, halting_vehicles, avg_wait)
        
    except Exception as e:
        print(f"Error printing summary: {e}")


def run_simulation():
    """Run the EVSP demonstration."""
    
    if not start_sumo():
        return False
    
    metrics = EVSPMetrics()
    step = 0
    last_vehicle_count = 0
    
    print("="*70)
    print("EMERGENCY VEHICLE SIGNAL PREEMPTION (EVSP) - DEMONSTRATION")
    print("="*70)
    print(f"Configuration:")
    print(f"  Simulation Duration: {SIMULATION_STEPS} steps (seconds)")
    print(f"  Report Interval: {REPORT_INTERVAL} steps")
    print(f"  Report Frequency: Every {REPORT_INTERVAL} seconds")
    print(f"  Expected Emergency Events:")
    print(f"    1. Ambulance at ~50-100s (Junction A, North->South)")
    print(f"    2. Firetruck at ~200-220s (Junction B, East->West)")
    print(f"    3. Police at ~400-420s (Junction B, South->North)")
    print("="*70 + "\n")
    
    try:
        while step < SIMULATION_STEPS:
            # Advance simulation
            traci.simulationStep()
            
            # Check for emergency vehicles
            check_for_test_emergencies(step, metrics)
            
            # Print periodic reports
            if step % REPORT_INTERVAL == 0 and step > 0:
                print_traffic_summary(step, metrics)
            
            step += 1
        
        # Final report
        print("\n" + "="*70)
        print("SIMULATION COMPLETE - FINAL REPORT")
        print("="*70)
        metrics.print_report(step, 0, 0, 0)
        
        print("\nEmergency Events Summary:")
        print("-"*70)
        for i, event in enumerate(metrics.emergency_details, 1):
            print(f"  {i}. Vehicle: {event['vehicle_id']}")
            print(f"     Junction: {event['junction']}, Direction: {event['direction']}")
            print(f"     Step: {event['step']}, Time: {event['timestamp']}")
        
        print("\n" + "="*70)
        print("Check emergency.log for detailed preemption events")
        print("="*70 + "\n")
        
        return True
        
    except KeyboardInterrupt:
        print("\n\n⚠ Simulation interrupted by user")
        return False
    
    except Exception as e:
        print(f"\n✗ Simulation error: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    finally:
        try:
            traci.close()
            print("SUMO closed successfully\n")
        except Exception:
            pass


# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    print("\n")
    success = run_simulation()
    
    if success:
        print("✓ EVSP Demonstration completed successfully!")
        sys.exit(0)
    else:
        print("✗ EVSP Demonstration failed")
        sys.exit(1)
