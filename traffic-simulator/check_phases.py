import xml.etree.ElementTree as ET
tree = ET.parse('d:\\traffic-simulator\\sumo\\corridor\\corridor.net.xml')
root = tree.getroot()
for tl in root.findall('tlLogic'):
    print(f'TLLogic ID: {tl.get("id")}')
    for i, phase in enumerate(tl.findall('phase')):
        state = phase.get('state')
        duration = phase.get('duration')
        length = len(state)
        status = '✓' if length == 20 else '✗ LENGTH ERROR'
        print(f'  Phase {i}: duration={duration:>3}s state_len={length:>2} {status}')
        print(f'           "{state}"')
    print()
