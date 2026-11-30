import struct, json
data = open('/Users/socslab/Documents/metric/web3d-benchmark/runs/deepseek-v4-pro-0813/S2_office_chair/rep_03/workspace/public/assets/office_chair_ref.glb','rb').read()
magic, version, length = struct.unpack_from('<III', data, 0)
offset = 12
chunks = []
while offset < len(data):
    clen, ctype = struct.unpack_from('<II', data, offset)
    offset += 8
    cdata = data[offset:offset+clen]; offset += clen
    chunks.append((ctype, cdata))
json_chunk = next(c for ctype,c in chunks if ctype==0x4E4F534A)
gltf = json.loads(json_chunk)
print('scenes', gltf.get('scene'))
nodes = gltf.get('nodes',[])
print('num nodes', len(nodes))
for i,n in enumerate(nodes):
    extra = [k for k in n.keys() if k != 'name']
    print(i, repr(n.get('name')), extra)
print('---meshes---')
for i,m in enumerate(gltf.get('meshes',[])):
    print('mesh', i, repr(m.get('name')), 'prims', len(m.get('primitives',[])))
print('---materials---')
for i,mat in enumerate(gltf.get('materials',[])):
    pbr = mat.get('pbrMetallicRoughness', {})
    bc = pbr.get('baseColorFactor')
    print('mat', i, repr(mat.get('name')), 'baseColor', bc)
# bounds
print('---accessor mins/maxes for POSITION---')
for i,a in enumerate(gltf.get('accessors',[])):
    if 'min' in a:
        print('accessor', i, 'min', a['min'], 'max', a['max'])