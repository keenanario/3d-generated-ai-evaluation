import json, struct

data = open('/Users/socslab/Documents/metric/web3d-benchmark/runs/deepseek-v4-pro-0813/S2_office_chair/rep_04/workspace/public/assets/office_chair_ref.glb', 'rb').read()

off = 12
while off < len(data):
    clen, ctype = struct.unpack('<II', data[off:off + 8])
    chunk = data[off + 8:off + 8 + clen]
    if ctype == 0x4E4F534A:
        j = json.loads(chunk)
        nodes = j.get('nodes', [])
        meshes = j.get('meshes', [])
        for i, n in enumerate(nodes):
            print(f"NODE[{i}] name={n.get('name')} mesh={n.get('mesh')} children={n.get('children')} translation={n.get('translation')} rotation={n.get('rotation')} scale={n.get('scale')}")
        print('---MESH PRIMITIVES / materials---')
        for i, m in enumerate(meshes):
            prims = m.get('primitives', [])
            for p in prims:
                pos = p.get('attributes', {}).get('POSITION')
                print(f"MESH[{i}] name={m.get('name')} material={p.get('material')} POSITION acc={pos}")
        break
    off += 8 + clen
