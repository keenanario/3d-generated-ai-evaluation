import json

with open('public/assets/robot_arm_ref.glb', 'rb') as f:
    f.read(12)
    chunk_len = int.from_bytes(f.read(4), 'little')
    f.read(4)
    data = json.loads(f.read(chunk_len).decode('utf-8'))

print("Nodes:")
for i, node in enumerate(data.get('nodes', [])):
    mesh_idx = node.get('mesh')
    mesh_name = data['meshes'][mesh_idx]['name'] if mesh_idx is not None else None
    print(f"Node {i}: name={node.get('name')}, mesh={mesh_name}, translation={node.get('translation')}, rotation={node.get('rotation')}, children={node.get('children')}")

print("\nScenes:")
for i, scene in enumerate(data.get('scenes', [])):
    print(f"Scene {i}: nodes={scene.get('nodes')}")
