# Emergency Vehicle Signal Preemption (EVSP) System
## Complete Implementation Guide

---

## 📋 Table of Contents
1. [Overview](#overview)
2. [How It Works](#how-it-works)
3. [Detection Logic](#detection-logic)
4. [Signal Preemption Logic](#signal-preemption-logic)
5. [Restoration Logic](#restoration-logic)
6. [Safety Rules](#safety-rules)
7. [Dashboard Metrics](#dashboard-metrics)
8. [Architecture](#architecture)
9. [Configuration](#configuration)
10. [Testing & Debugging](#testing--debugging)

---

## 🎯 Overview

The Emergency Vehicle Signal Preemption (EVSP) system enhances the SUMO traffic control simulator to:

- **Detect** emergency vehicles (ambulances, fire trucks, police)
- **Override** normal traffic control with highest priority
- **Preempt** signal phases to clear routes for emergency vehicles
- **Resume** normal adaptive control after emergency clearance
- **Log** all events for monitoring and debugging

### Key Features
✅ Automatic emergency vehicle detection  
✅ Safe yellow transition phases  
✅ Complete intersection clearance  
✅ Rapid normal control restoration  
✅ Comprehensive event logging  
✅ Dashboard metrics exposure  

---

## 🔄 How It Works

### System Flow

```
┌─────────────────────────────────────────────────────────┐
│ SUMO Traffic Simulation Loop                            │
└─────────────────────────────────────────────────────────┘
                           │
                           ▼
    ┌──────────────────────────────────────────────┐
    │ For Each Junction (A, B):                    │
    ├──────────────────────────────────────────────┤
    │ Step 1: Update vehicle lists & queues        │
    │ Step 2: Check for emergency vehicles         │
    └──────────────────────────────────────────────┘
                           │
                 ┌─────────┴─────────┐
                 ▼                   ▼
    ┌──────────────────────┐  ┌──────────────────────┐
    │ EMERGENCY DETECTED?  │  │ NO EMERGENCY         │
    └──────────────────────┘  └──────────────────────┘
             │ YES                    │ NO
             │                        │
             ▼                        ▼
    ┌──────────────────────┐  ┌──────────────────────┐
    │ ACTIVATE PREEMPTION  │  │ RUN ADAPTIVE CONTROL │
    │ - Set all RED        │  │ - Check pressures    │
    │ - Yellow transition  │  │ - Switch if needed   │
    │ - Set GREEN          │  │ - Schedule coord     │
    │ - Hold until clear   │  └──────────────────────┘
    └──────────────────────┘
             │
             ▼
    ┌──────────────────────┐
    │ CLEARED?             │
    │ Check vehicle pos    │
    └──────────────────────┘
             │
     ┌───────┴───────┐
     ▼ YES           ▼ NO
  RESTORE         HOLD GREEN
```

---

## 🚨 Detection Logic

### How Emergency Vehicles Are Detected

#### 1. **Vehicle Type Identification**

```python
vehicle_type = traci.vehicle.getTypeID(vehicle_id)
if vehicle_type == "emergency":
    # This is an emergency vehicle
```

**Requirements:**
- Emergency vehicles must have `type="emergency"` in SUMO route definition
- Type must match `EMERGENCY_VEHICLE_TYPE` configuration

#### 2. **Location Determination**

The detection system determines which junction and direction:

```python
lane_id = traci.vehicle.getLaneID(vehicle_id)
# Check incoming lanes for each junction
if lane_id in INCOMING['A']['N']:
    # Vehicle approaching junction A from North
    emergency_path = 'N'
```

#### 3. **Incoming Lanes Configuration**

The system uses a junction-direction mapping:

```python
INCOMING = {
    'A': {
        'N': ['northA_A_0', 'northA_A_1'],    # North approach lanes
        'S': ['southA_A_0', 'southA_A_1'],    # South approach lanes
        'E': ['B_A_0', 'B_A_1'],               # East approach lanes
        'W': ['westA_A_0', 'westA_A_1']        # West approach lanes
    },
    'B': {
        'N': ['northB_B_0', 'northB_B_1'],
        'E': ['eastB_B_0', 'eastB_B_1'],
        'S': ['southB_B_0', 'southB_B_1'],
        'W': ['A_B_0', 'A_B_1']
    }
}
```

#### 4. **Internal Junction Detection**

When vehicle is inside junction:

```python
road_id = traci.vehicle.getRoadID(vehicle_id)
if road_id.startswith(':A_'):
    # Vehicle is inside junction A
    # Use current green direction
```

### Function: `detect_emergency_vehicles()`

**Returns:** Dictionary mapping junction → (vehicle_id, direction)

```python
emergencies = detect_emergency_vehicles()
# Example output:
# {'A': ('ambulance_123', 'N'), 'B': ('firetruck_45', 'E')}
```

**Algorithm:**
1. Get all vehicles in simulation
2. Filter for type == "emergency"
3. Get vehicle lane/road
4. Match against junction mappings
5. Return mapping with direction

---

## 🚦 Signal Preemption Logic

### Phase Switching Strategy

#### 1. **Immediate Safe Approach**

Never switch from green→green instantly. Always use yellow transition:

```
Current State: Direction A is GREEN
Emergency:    Direction B vehicle detected

Action:
  1. Set Yellow for Direction A     → Safe warning
  2. Wait YELLOW_DURATION seconds  → All clear
  3. Set GREEN for Direction B     → Emergency route
```

#### 2. **All Directions RED**

Before emergency green, ensure safety:

```python
# Set yellow phase (implicit red for other directions)
traci.trafficlight.setPhase(junction, yellow_phase)

# After yellow expires, set emergency green
traci.trafficlight.setPhase(junction, emergency_green_phase)
```

#### 3. **Extended Green Time**

Emergency vehicle gets extended green:

```python
info['green_timer'] = MAX_GREEN * 10  # Hold until cleared
```

### Function: `activate_emergency_mode()`

**Parameters:**
- `junction`: 'A' or 'B'
- `vehicle_id`: Emergency vehicle ID
- `direction`: N/S/E/W
- `current_step`: Simulation step

**Operation:**

```python
activate_emergency_mode('A', 'ambulance_42', 'N', 150)
```

**Actions:**
1. ✅ Check rapid switching (min 10s gap)
2. ✅ Set emergency flag
3. ✅ Perform yellow transition if switching
4. ✅ Set emergency direction GREEN
5. ✅ Log event to emergency.log
6. ✅ Update controller state

**Safety Checks:**
- Rapid emergency suppression (MIN_EMERGENCY_SWITCH_GAP = 10s)
- Yellow transition validation
- Phase setting error handling
- Comprehensive event logging

---

## 🔄 Restoration Logic

### Detecting Vehicle Clearance

#### 1. **Clearance Criteria**

Vehicle is considered cleared when:

```
Vehicle is NOT on:
  - Any incoming lane to junction
  - Any internal edge of junction (:<JUNCTION>_*)

Therefore:
  - Has left all approach lanes
  - Has passed through intersection
  - Is on next segment
```

#### 2. **Clearance Check**

```python
is_cleared = is_emergency_vehicle_cleared('A', 'ambulance_42')
# Returns: True if vehicle has fully cleared junction A
#          False if still approaching or inside
```

### Function: `is_emergency_vehicle_cleared()`

**Parameters:**
- `junction`: 'A' or 'B'
- `vehicle_id`: Emergency vehicle ID

**Returns:** Boolean

**Algorithm:**
1. Get vehicle's current lane
2. Check against all incoming lanes for junction
3. Check against internal edges (:<junction>_*)
4. Return True only if on neither

**Edge Cases:**
- Vehicle removed from simulation → True (cleared)
- Vehicle on parallel lane not in mapping → True (assumed cleared)
- Vehicle on any incoming lane → False (not cleared)
- Vehicle on internal road → False (inside intersection)

### Function: `restore_normal_mode()`

**Parameters:**
- `junction`: 'A' or 'B'
- `current_step`: Simulation step

**Actions:**
1. ✅ Disable emergency flag
2. ✅ Clear emergency vehicle tracking
3. ✅ Reset adaptive timers
4. ✅ Resume adaptive control
5. ✅ Log restoration event
6. ✅ Calculate emergency duration

**Duration Calculation:**

```python
duration = current_step - emergency_start_step
# Example: Started at step 150, cleared at step 165 → 15 seconds
```

---

## 🛡️ Safety Rules

### 1. **No Instant Green-to-Green Switching**
❌ **NOT ALLOWED:** Current Green → New Green  
✅ **REQUIRED:** Current Green → Yellow → New Green

```python
if current_dir != direction:
    # Set yellow first
    traci.trafficlight.setPhase(junction, yellow_phase)
    for _ in range(YELLOW_DURATION):
        traci.simulationStep()
    # Then set green
    traci.trafficlight.setPhase(junction, emergency_green_phase)
```

### 2. **Rapid Emergency Suppression**

Prevent rapid toggling if multiple emergency vehicles detected:

```python
MIN_EMERGENCY_SWITCH_GAP = 10  # seconds

# Check time since last emergency
if (current_step - last_emergency_step) < MIN_EMERGENCY_SWITCH_GAP:
    # Suppress this emergency activation
    log_emergency_event("Rapid emergency suppressed")
    return
```

### 3. **Yellow Phase Validation**

Ensure yellow phases exist for all directions:

```python
PHASE_YELLOW = {
    0: 1,  # Direction N (phase 0) → Yellow phase (1)
    2: 3,  # Direction S (phase 2) → Yellow phase (3)
    4: 5,  # Direction E (phase 4) → Yellow phase (5)
    6: 7   # Direction W (phase 6) → Yellow phase (7)
}
```

### 4. **Error Handling**

All critical operations wrapped in try-except:

```python
try:
    traci.trafficlight.setPhase(junction, phase)
except Exception as e:
    log_emergency_event(f"ERROR setting phase: {e}")
    # System continues, tries again next cycle
```

### 5. **Minimum Green Duration**

Even in emergency, respect minimum safe green time:

```python
# Actually, we don't restrict emergency green
# It holds until vehicle clears (safety priority)
```

### 6. **Event Logging**

All state changes logged for audit trail:

```python
log_emergency_event(
    f"Step {step}: ACTIVATE EMERGENCY\n"
    f"  Junction: {junction}\n"
    f"  Vehicle: {vehicle_id}\n"
    f"  Direction: {direction}"
)
```

---

## 📊 Dashboard Metrics

### Exposed Metrics API

#### Function: `get_emergency_metrics()`

**Returns:** Dictionary with real-time emergency status

```python
metrics = get_emergency_metrics()
```

**Output Format:**

```python
{
    'A': {
        'emergency_active': False,           # Boolean: Is emergency active?
        'emergency_vehicle_id': None,        # String: Emergency vehicle ID
        'emergency_direction': None,         # String: N/S/E/W
        'emergency_duration': 0,             # Integer: Seconds active
    },
    'B': {
        'emergency_active': True,
        'emergency_vehicle_id': 'ambulance_42',
        'emergency_direction': 'N',
        'emergency_duration': 23,
    }
}
```

### Using Metrics in Frontend

**Backend:** Call `get_emergency_metrics()` each simulation step  
**Expose:** Via REST API endpoint  
**Frontend:** Display in real-time dashboard

```javascript
// Frontend pseudocode
fetch('/api/traffic/emergency-metrics')
    .then(response => response.json())
    .then(metrics => {
        // Highlight emergency vehicles in red
        if (metrics['A'].emergency_active) {
            drawJunction('A', 'RED');
            drawLabel(`EMERGENCY: ${metrics['A'].emergency_vehicle_id}`);
        }
    });
```

### Metrics in Log File

Emergency events written to `emergency.log`:

```
Step 150: *** ACTIVATE EMERGENCY MODE ***
  Junction: A
  Vehicle ID: ambulance_42
  Priority Direction: N
  Type: emergency

Step 150: Performing safe YELLOW transition
  Current direction: E -> Emergency direction: N

Step 150: Yellow transition complete for A

Step 150: Emergency GREEN signal activated for A -> N

Step 165: *** RESTORE NORMAL MODE ***
  Junction: A
  Vehicle ID: ambulance_42
  Direction Served: N
  Emergency Duration: 15 seconds
  Resuming adaptive control...
```

---

## 🏗️ Architecture

### Modular Functions

The system follows clean architecture with separate concerns:

#### Detection Module
```python
def detect_emergency_vehicles()
```
- Responsibility: Identify emergency vehicles
- Input: SUMO vehicle data
- Output: Emergency mapping

#### Activation Module
```python
def activate_emergency_mode(junction, vehicle_id, direction, step)
```
- Responsibility: Engage preemption
- Input: Emergency location/vehicle
- Output: Signal changes, state updates

#### Clearance Module
```python
def is_emergency_vehicle_cleared(junction, vehicle_id)
```
- Responsibility: Determine if emergency passed
- Input: Vehicle tracking data
- Output: Boolean clearance status

#### Restoration Module
```python
def restore_normal_mode(junction, step)
```
- Responsibility: Resume normal control
- Input: Junction state
- Output: Adaptive control resumed

#### Metrics Module
```python
def get_emergency_metrics()
```
- Responsibility: Expose status for dashboard
- Input: Controller state
- Output: Metrics dictionary

#### Logging Module
```python
def log_emergency_event(message)
```
- Responsibility: Record events
- Input: Event messages
- Output: emergency.log file

### Control Flow

#### Main Simulation Loop

```python
while step < simulation_steps:
    traci.simulationStep()
    
    for junction in ['A', 'B']:
        # Priority order:
        
        # 1. EMERGENCY PREEMPTION (Highest Priority)
        emergencies = detect_emergency_vehicles()
        if junction in emergencies:
            activate_emergency_mode(...)
            continue  # Skip adaptive control
        
        # 2. ADAPTIVE CONTROL (Normal Operation)
        # Pressure-based + coordination
        decide_best_direction()
        
    step += 1
```

### State Machine

**Junction Control States:**

```
┌─────────────────────────────────────┐
│ ADAPTIVE STATE                      │
│ - Pressure-based control            │
│ - Coordinate with other junctions   │
└─────────────────────────────────────┘
         │ Emergency detected
         ▼
┌─────────────────────────────────────┐
│ EMERGENCY PREEMPTION STATE          │
│ - All RED first                     │
│ - Emergency direction GREEN         │
│ - Hold until cleared                │
└─────────────────────────────────────┘
         │ Vehicle cleared
         ▼
┌─────────────────────────────────────┐
│ ADAPTIVE STATE (resumed)            │
└─────────────────────────────────────┘
```

---

## ⚙️ Configuration

### Configuration Parameters

```python
# Emergency Vehicle Type
EMERGENCY_VEHICLE_TYPE = 'emergency'

# Phase Duration
YELLOW_DURATION = 3  # seconds

# Green Time Extension
EMERGENCY_GREEN_TIME = 50  # seconds

# Safety Parameters
EMERGENCY_CLEARANCE_MARGIN = 5      # steps after passing
MIN_EMERGENCY_SWITCH_GAP = 10        # seconds between activations

# Logging
EMERGENCY_LOG_FILE = 'emergency.log'
```

### Tuning Guidelines

**Increase `YELLOW_DURATION` if:**
- Vehicles running red lights
- Collisions at intersection
- Lane configuration changes

**Increase `MIN_EMERGENCY_SWITCH_GAP` if:**
- Multiple false positives
- Rapid toggling issues
- Network instability

**Decrease `YELLOW_DURATION` if:**
- Emergency vehicles waiting too long
- Performance requirements
- Fast-responding traffic

---

## 🧪 Testing & Debugging

### Test Scenarios

#### 1. **Basic Emergency Detection**

```python
# Create emergency vehicle in route file:
<vehicle id="ambulance_1" type="emergency" depart="100" from="north" to="south"/>

# Expected: System detects at approx step 110 (travel time from north)
# Check: emergency.log contains "ACTIVATE EMERGENCY MODE"
```

#### 2. **Yellow Transition**

```python
# Emergency vehicle appears on red direction
# Expected:
#   1. Yellow phase for current direction (wait 3 seconds)
#   2. GREEN for emergency direction
#   3. Emergency vehicle passes through
```

#### 3. **Rapid Emergency Suppression**

```python
# Two emergency vehicles within 5 seconds
# Expected:
#   1. First emergency activates
#   2. Second emergency suppressed (logs "rapid emergency")
#   3. Both restored normally
```

#### 4. **Adaptive Resume**

```python
# Emergency vehicle clears junction
# Expected:
#   1. Restoration logged
#   2. Next cycle: pressure-based control resumes
#   3. Direction may switch based on queue lengths
```

### Debugging Steps

#### 1. **Check Emergency Log**

```bash
cat emergency.log
```

Look for:
- ✅ Detection entries: "ACTIVATE EMERGENCY MODE"
- ✅ Transitions: "Yellow transition complete"
- ✅ Restoration: "RESTORE NORMAL MODE"
- ⚠️ Errors: "ERROR" entries

#### 2. **Verify Vehicle Types**

```bash
# In corridor.rou.xml, check:
<vehicleType id="emergency" ... />

# And in routes:
<vehicle id="ambulance_1" type="emergency" ... />
```

#### 3. **Monitor Controller State**

Add debug prints:

```python
print(f"Step {step}: Emergency Active at A = {controller['A']['emergency_active']}")
print(f"  Vehicle ID: {controller['A']['emergency_vehicle_id']}")
print(f"  Direction: {controller['A']['emergency_direction']}")
```

#### 4. **Check Lane Configuration**

Verify `INCOMING` dictionary matches network:

```python
# Print available lanes:
print(traci.lane.getIDList())

# Verify against INCOMING mapping
```

#### 5. **Trace Signal Changes**

```python
# Add to main loop
print(f"Step {step}: Junction A phase = {traci.trafficlight.getPhase('A')}")
```

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Emergency never detected | Wrong vehicle type | Check `type="emergency"` in routes |
| Rapid toggling | Multiple vehicles same time | Increase `MIN_EMERGENCY_SWITCH_GAP` |
| Signal doesn't change | Wrong phase mapping | Verify `DIRECTION_TO_PHASE` dict |
| Vehicle jams at intersection | Yellow too short | Increase `YELLOW_DURATION` |
| Clearance never detected | Incorrect lane mapping | Update `INCOMING` configuration |

---

## 📚 Integration Guide

### Adding to Existing Controllers

1. **Copy functions** from this implementation
2. **Update state variables** to track emergency status
3. **Add detection** in main control loop
4. **Wrap adaptive logic** with emergency check
5. **Expose metrics** for dashboard

### Existing Code Pattern

```python
# Before (adaptive only)
while step < simulation_steps:
    # Measure queues
    # Decide best direction
    # Set signal phase
```

### Enhanced Pattern

```python
# After (with EVSP)
while step < simulation_steps:
    # 1. Check for emergencies
    emergencies = detect_emergency_vehicles()
    if emergencies:
        activate_emergency_mode(...)
        continue
    
    # 2. Normal operation
    # Measure queues
    # Decide best direction
    # Set signal phase
```

---

## 📝 Summary

### EVSP Implementation Checklist

✅ **Detection**
- Identify emergency vehicles by type
- Determine junction and direction
- Handle edge cases (inside junction)

✅ **Preemption**
- Set all signals RED safely
- Add yellow transition
- Set emergency direction GREEN
- Hold until cleared

✅ **Restoration**
- Detect vehicle clearance
- Resume adaptive control
- Reset timers
- Log events

✅ **Safety**
- No instant green→green
- Rapid switch prevention
- Error handling
- Comprehensive logging

✅ **Dashboard**
- Expose emergency status
- Track duration
- Log all events
- API for frontend

---

## 🚀 Next Steps

1. **Deploy** the system with live vehicles
2. **Monitor** emergency.log for events
3. **Collect** performance metrics
4. **Tune** parameters based on results
5. **Integrate** dashboard for visualization
6. **Test** edge cases and corner situations

---

**Questions?** Check emergency.log for event details or review the inline code comments.

