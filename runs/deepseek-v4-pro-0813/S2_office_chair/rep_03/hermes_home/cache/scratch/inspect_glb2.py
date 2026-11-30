import struct, json
data = open('/Users/socslab/Documents/metric/web3d-benchmark/runs/deepseek-v4-pro-0813/S2_office_chair/rep_03/workspace/public/assets/office_chair_ref.glb','rb').read()
offset = 12
chunks = []
while offset < len(data):
    clen, ctype = struct.unpack_from('<II', data, offset)
    offset += 8
    cdata = data[offset:offset+clen]; offset += clen
    chunks.append((ctype, cdata))
json_chunk = next(c for ctype,c in chunks if ctype==0x4E4F534A)
gltf = json.loads(json_chunk)
for i,n in enumerate(gltf.get('nodes',[])):
    if 'mesh' in n:
        m = gltf['meshes'][n['mesh']]
        prim = m['primitives'][0]
        mat = prim.get('material')
        matname = gltf['materials'][mat]['name'] if mat is not None else None
        print(i, n['name'], '-> mesh', n['mesh'], repr(m['name']), '-> mat', mat, matname, 'translation', n.get('translation'))