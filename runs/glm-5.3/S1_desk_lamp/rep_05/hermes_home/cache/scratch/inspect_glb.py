import json, struct

p = "/Users/socslab/Documents/metric/web3d-benchmark/runs/glm-5.3/S1_desk_lamp/rep_05/workspace/public/assets/desk_lamp_ref.glb"
with open(p, 'rb') as f:
    data = f.read()

length = struct.unpack('<I', data[12:16])[0]
gltf = json.loads(data[20:20 + length])

print('scenes', len(gltf.get('scenes', [])))
print('nodes:')
print(json.dumps(gltf.get('nodes', []), indent=1)[:3000])
print('materials:')
print(json.dumps(gltf.get('materials', []), indent=1)[:2000])
print('meshes:', [m.get('name') for m in gltf.get('meshes', [])])