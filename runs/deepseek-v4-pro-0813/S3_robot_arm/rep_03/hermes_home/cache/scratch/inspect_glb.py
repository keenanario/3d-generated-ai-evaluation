import json, struct

with open('/Users/socslab/Documents/metric/web3d-benchmark/runs/deepseek-v4-pro-0813/S3_robot_arm/rep_03/workspace/public/assets/robot_arm_ref.glb', 'rb') as f:
    data = f.read()

magic, version, length = struct.unpack('<III', data[:12])
print('magic', magic, 'version', version, 'length', length)

offset = 12
chunks = []
while offset < len(data):
    clen, ctype = struct.unpack('<II', data[offset:offset+8])
    chunk = data[offset+8:offset+8+clen]
    chunks.append((ctype, chunk))
    offset += 8 + clen

print('chunk types:', [hex(c[0]) for c in chunks])

json_chunk = [c for c in chunks if c[0] == 0x4E4F534A][0][1]
gltf = json.loads(json_chunk)
nodes = gltf.get('nodes', [])
print('num nodes:', len(nodes))
for i, n in enumerate(nodes):
    print(i, 'name=', n.get('name'), 'children=', n.get('children'), 'mesh=', n.get('mesh'),
          'translation=', n.get('translation'), 'scale=', n.get('scale'), 'rotation=', n.get('rotation'))
