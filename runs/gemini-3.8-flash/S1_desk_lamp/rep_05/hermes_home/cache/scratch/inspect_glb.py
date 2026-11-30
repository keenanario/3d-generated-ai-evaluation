import json
import struct

with open('/Users/socslab/Documents/metric/web3d-benchmark/runs/gemini-3.8-flash/S1_desk_lamp/rep_05/workspace/public/assets/desk_lamp_ref.glb', 'rb') as f:
    magic, version, length = struct.unpack('<4sII', f.read(12))
    chunk_len, chunk_type = struct.unpack('<I4s', f.read(8))
    json_data = json.loads(f.read(chunk_len))
    print('Nodes in GLB:')
    for i, node in enumerate(json_data.get('nodes', [])):
        print(f"  {i}: {node.get('name')} (mesh={node.get('mesh')})")
    print('Meshes:')
    for i, m in enumerate(json_data.get('meshes', [])):
        print(f"  {i}: {m.get('name')}")
    print('Materials:')
    for i, mat in enumerate(json_data.get('materials', [])):
        print(f"  {i}: {mat.get('name')}, pbr: {mat.get('pbrMetallicRoughness')}")
