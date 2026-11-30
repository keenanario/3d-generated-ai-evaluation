import json, struct
d = open('public/assets/office_chair_generated.glb', 'rb').read()
l = struct.unpack('<I', d[12:16])[0]
j = json.loads(d[20:20 + l])
for i, n in enumerate(j['nodes']):
    print(i, n.get('name'), n.get('children'), 'mesh' in n, n.get('rotation'), n.get('scale'))
for m in j['materials']:
    print(m['name'], m['pbrMetallicRoughness'])
for a in j['accessors']:
    if a.get('type') == 'VEC3' and 'min' in a:
        print([round(x, 3) for x in a['min']], [round(x, 3) for x in a['max']])
