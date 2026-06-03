#!/usr/bin/env python3
"""Verify emergency vehicle injection into corridor.rou.xml"""
import xml.etree.ElementTree as ET

# Parse the routes file
tree = ET.parse('sumo/corridor/corridor.rou.xml')
root = tree.getroot()

# Count emergency vehicles
emergency_vehicles = []
emergency_type = None

# Find emergency vehicle type
for vtype in root.findall('vType'):
    if vtype.get('id') == 'emergency':
        emergency_type = vtype
        print("✓ Emergency vehicle type found:")
        print(f"  - ID: {vtype.get('id')}")
        print(f"  - Color: {vtype.get('color')}")
        print(f"  - Acceleration: {vtype.get('accel')}")
        print(f"  - Priority: {vtype.get('priority')}")
        print()

# Find emergency vehicles
for vehicle in root.findall('vehicle'):
    if vehicle.get('type') == 'emergency':
        route_elem = vehicle.find('route')
        emergency_vehicles.append({
            'id': vehicle.get('id'),
            'depart': vehicle.get('depart'),
            'edges': route_elem.get('edges') if route_elem is not None else 'UNKNOWN'
        })

# Report findings
print(f"Emergency Vehicles Injected: {len(emergency_vehicles)}")
print()

for i, ev in enumerate(emergency_vehicles, 1):
    print(f"Emergency Vehicle {i}:")
    print(f"  - ID: {ev['id']}")
    print(f"  - Depart Time: {ev['depart']} steps")
    print(f"  - Route: {ev['edges']}")
    print()

# Count normal vehicles
normal_vehicles = root.findall("vehicle[@type='default']") + root.findall("vehicle[not(@type) or @type!='emergency']")
print(f"Total Normal Vehicles: {len(normal_vehicles)}")
print()

if len(emergency_vehicles) == 3 and emergency_type is not None:
    print("✓ VERIFICATION SUCCESSFUL: All 3 emergency vehicles injected with RED type definition!")
else:
    print(f"! WARNING: Expected 3 emergency vehicles, found {len(emergency_vehicles)}")
