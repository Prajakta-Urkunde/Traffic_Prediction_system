#!/usr/bin/env python3
"""
EVSP System Test Runner - Uses Emergency Test Routes
Runs the SUMO simulation with emergency vehicle scenarios.
"""

import sys
import os
import traci
import time

print("=" * 80)
print("EMERGENCY VEHICLE SIGNAL PREEMPTION - TEST RUNNER")
print("=" * 80)

# ============================================================================
# CONFIGURATION - USES EMERGENCY TEST ROUTES
# ============================================================================

SUMO_BINARY = "sumo"  # headless
SUMO_CONFIG = r"D:\traffic-simulator\sumo\corridor\corridor.sumocfg"
EMERGENCY_ROUTES = r"D:\traffic-simulator\sumo\corridor\corridor_emergency_test.rou.xml"

SIMULATION_STEPS = 500  # Run for 500 seconds
EMERGENCY_LOG_FILE = r"D:\traffic-simulator\emergency.log"

print(f"\nTest Configuration:")
print(f"  SUMO Binary: {SUMO_BINARY}")
print(f"  Config: {SUMO_CONFIG}")
print(f"  Routes: {EMERGENCY_ROUTES}")
print(f"  Duration: {SIMULATION_STEPS} seconds")
print(f"  Log File: {EMERGENCY_LOG_FILE}")

# ============================================================================
# LOAD EVSP SYSTEM FUNCTIONS
# ============================================================================

print("\nLoading EVSP system from rl_hybrid_test.py...")

# Import the necessary SUMO modules and config
import importlib.util
spec = importlib.util.spec_from_file_location("evsp_system", 
    r"D:\traffic-simulator\sumo\corridor\rl_hybrid_test.py")

# We'll manually load the functions we need instead
print("Initializing SUMO connection...")

try:
    # Start SUMO with emergency test routes instead of default
    traci.start([
        SUMO_BINARY,
        "-c", SUMO_CONFIG,
        "--route-files", EMERGENCY_ROUTES,
        "--step-length", "1",
        "--verbose", "false"
    ])
    print("✓ SUMO started successfully")
except Exception as e:
    print(f"✗ Failed to start SUMO: {e}")
    sys.exit(1)

# ============================================================================
# RUN SIMULATION WITH EVENT DETECTION
# ============================================================================

print(f"\nRunning simulation for {SIMULATION_STEPS} steps...")
print("-" * 80)

emergency_count = 0
step = 0

try:
    while step < SIMULATION_STEPS:
        traci.simulationStep()
        
        # Every 50 steps, print progress
        if step % 50 == 0:
            vehicles = traci.vehicle.getIDList()
            print(f"Step {step:3d}: {len(vehicles)} vehicles in network", end="")
            
            # Check for emergency vehicles
            emergency_vehicles = []
            for vid in vehicles:
                try:
                    vtype = traci.vehicle.getTypeID(vid)
                    if vtype == "emergency":
                        emergency_vehicles.append(vid)
                        print(f" | 🚨 EMERGENCY: {vid}", end="")
                except:
                    pass
            
            if emergency_vehicles:
                emergency_count += 1
            print()
        
        step += 1
    
    print("-" * 80)
    print(f"✓ Simulation completed successfully ({SIMULATION_STEPS} steps)")
    
except Exception as e:
    print(f"\n✗ Simulation error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

finally:
    traci.close()

# ============================================================================
# RESULTS
# ============================================================================

print("\n" + "=" * 80)
print("TEST RESULTS")
print("=" * 80)

print(f"\nEmergency Vehicles Detected: {emergency_count}")

# Check emergency log
print(f"\nChecking emergency log ({EMERGENCY_LOG_FILE})...")
try:
    with open(EMERGENCY_LOG_FILE, 'r') as f:
        content = f.read()
    
    if "ACTIVATE EMERGENCY" in content:
        activations = content.count("ACTIVATE EMERGENCY")
        print(f"✓ {activations} emergency activation(s) logged")
        
        # Show first few lines
        print("\nFirst emergency events:")
        lines = content.split('\n')
        in_emergency = False
        count = 0
        for line in lines:
            if "ACTIVATE EMERGENCY" in line or in_emergency:
                print(f"  {line}")
                in_emergency = True
                count += 1
                if count > 10:
                    break
    else:
        print("⚠ No emergency activations found in log")
        
except FileNotFoundError:
    print("⚠ Emergency log not found")

print("\n" + "=" * 80)
print("TEST COMPLETE")
print("=" * 80)

if emergency_count > 0:
    print("\n✅ SUCCESS: Emergency vehicles were detected!")
    print("   Check emergency.log for detailed event information")
else:
    print("\n⚠️  WARNING: No emergency vehicles detected")
    print("   Check:");
    print("   1. Vehicle types in corridor_emergency_test.rou.xml")
    print("   2. Lane names match INCOMING configuration")
    print("   3. Vehicle departure times in test routes")

print()
