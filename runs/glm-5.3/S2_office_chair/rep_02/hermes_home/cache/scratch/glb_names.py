import struct, json
buf = open('public/assets/office_chair_ref.glb', 'rb').read()
json_len = struct.unpack('<I', buf[12:16])[0]
g = json.loads(buf[20:20 + json_len])
print(json.dumps([n.get('name') for n in g.get('nodes', [])], indent=0))