import json
import struct

with open('/Users/socslab/Documents/metric/web3d-benchmark/runs/gemini-3.8-flash/S1_desk_lamp/rep_05/workspace/public/assets/desk_lamp_ref.glb', 'rb') as f:
    magic, version, length = struct.unpack('<4sII', f.read(12))
    chunk_len, chunk_type = struct.unpack('<I4s', f.read(8))
    json_data = json.loads(f.read(chunk_len))
    bin_len, bin_type = struct.unpack('<I4s', f.read(8))
    bin_data = f.read(bin_len)

for mesh in json_data['meshes']:
    name = mesh.get('name')
    for prim in mesh['primitives']:
        pos_acc_idx = prim['attributes']['POSITION']
        acc = json_data['accessors'][pos_acc_idx]
        print(f"Mesh {name}: min={acc.get('min')}, max={acc.get('max')}")
