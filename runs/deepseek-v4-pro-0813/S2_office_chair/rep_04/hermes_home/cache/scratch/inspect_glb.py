import json, struct

data = open('/Users/socslab/Documents/metric/web3d-benchmark/runs/deepseek-v4-pro-0813/S2_office_chair/rep_04/workspace/public/assets/office_chair_ref.glb', 'rb').read()

magic, version, length = struct.unpack('<III', data[:12])
print('magic', magic, 'version', version, 'length', length)

off = 12
node_names = []
mesh_names = []
while off < len(data):
    clen, ctype = struct.unpack('<II', data[off:off + 8])
    chunk = data[off + 8:off + 8 + clen]
    if ctype == 0x4E4F534A:  # JSON
        j = json.loads(chunk)
        for n in j.get('nodes', []):
            node_names.append(n.get('name'))
        for m in j.get('meshes', []):
            mesh_names.append(m.get('name'))
    off += 8 + clen

print('MESHES:')
for n in mesh_names:
    print(repr(n))
print('NODES:')
for n in node_names:
    print(repr(n))
