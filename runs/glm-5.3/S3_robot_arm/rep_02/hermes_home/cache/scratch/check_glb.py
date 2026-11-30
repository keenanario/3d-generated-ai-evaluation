import json, struct
data = open('public/assets/robot_arm_generated.glb', 'rb').read()
jlen = struct.unpack('<I', data[12:16])[0]
g = json.loads(data[20:20 + jlen])
names = {n['name'] for n in g['nodes'] if 'name' in n}
required = ['RobotArmRoot', 'robot_base', 'robot_turret', 'robot_joint_shoulder',
            'robot_arm_lower', 'robot_joint_elbow', 'robot_arm_upper', 'robot_wrist',
            'robot_gripper_left', 'robot_gripper_right']
for r in required:
    print(r, r in names)
tris = sum(p.get('count', 0) for m in g['meshes'] for p in m['primitives'])
print('triangles:', tris)
print('materials:', [m['name'] for m in g['materials']])
