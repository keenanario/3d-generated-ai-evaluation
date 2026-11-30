import json, struct
d = open('public/assets/office_chair_generated.glb', 'rb').read()
l = struct.unpack('<I', d[12:16])[0]
j = json.loads(d[20:20 + l])
print([(n['name'], n.get('children'), 'mesh' in n) for n in j['nodes']])
print([(m['name'], m['pbrMetallicRoughness']) for m in j['materials']])
