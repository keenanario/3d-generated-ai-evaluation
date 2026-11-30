import json, struct
data = open('public/assets/desk_lamp_generated.glb', 'rb').read()
jlen = struct.unpack_from('<I', data, 12)[0]
j = json.loads(data[20:20 + jlen])
for n in j['nodes']:
    print(n.get('name'), n.get('translation'), n.get('rotation'), n.get('scale'), 'mesh' in n)
