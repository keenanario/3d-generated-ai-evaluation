import json

with open('public/assets/robot_arm_ref.glb', 'rb') as f:
    f.read(12)
    chunk_len = int.from_bytes(f.read(4), 'little')
    f.read(4)
    data = json.loads(f.read(chunk_len).decode('utf-8'))

for i, node in enumerate(data.get('nodes', [])):
    mesh_idx = node.get('mesh')
    if mesh_idx is not None:
        mesh = data['meshes'][mesh_idx]
        mat_indices = [p.get('material') for p in mesh.get('primitives', [])]
        mat_names = [data['materials'][m]['name'] if m is not None else None for m in mat_indices]
        print(f"Node '{node.get('name')}': mesh '{mesh.get('name')}', materials: {mat_names}")
