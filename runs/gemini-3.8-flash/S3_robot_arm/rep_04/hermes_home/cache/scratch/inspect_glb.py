import json

with open('public/assets/robot_arm_ref.glb', 'rb') as f:
    magic = f.read(4)
    version = f.read(4)
    length = f.read(4)
    chunk_len = int.from_bytes(f.read(4), 'little')
    chunk_type = f.read(4)
    json_bytes = f.read(chunk_len)
    data = json.loads(json_bytes.decode('utf-8'))
    print('Nodes in GLB:')
    for i, node in enumerate(data.get('nodes', [])):
        print(f"  {i}: {node.get('name')}")
    print('Meshes:')
    for i, mesh in enumerate(data.get('meshes', [])):
        print(f"  {i}: {mesh.get('name')}")
    print('Materials:')
    for i, mat in enumerate(data.get('materials', [])):
        print(f"  {i}: {mat.get('name')} color: {mat.get('pbrMetallicRoughness', {}).get('baseColorFactor')}")
