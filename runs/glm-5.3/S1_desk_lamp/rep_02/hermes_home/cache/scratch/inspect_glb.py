import json, struct
p = 'public/assets/desk_lamp_ref.glb'
with open(p, 'rb') as f:
    data = f.read()
magic, ver, total = struct.unpack('<III', data[:12])
off = 12
jsons = None
while off < total:
    clen, ctype = struct.unpack('<II', data[off:off + 8])
    if ctype == 0x4E4F534A:
        jsons = data[off + 8:off + 8 + clen]
    off += 8 + clen
g = json.loads(jsons)
print('scene:', g.get('scene'), 'generator:', g.get('asset', {}).get('generator'))
print('nodes:')
for n in g['nodes']:
    print(' ', n.get('name'), 'mesh=', n.get('mesh'), 'TR=', n.get('translation'), 'rot' if n.get('rotation') else '', 'SC=', n.get('scale'))
print('meshes:', len(g.get('meshes', [])))
print('materials:')
for m in g.get('materials', []):
    pbr = m.get('pbrMetallicRoughness', {})
    print(' ', m.get('name'), 'baseColor=', pbr.get('baseColorFactor'), 'metal=', pbr.get('metallicFactor'), 'rough=', pbr.get('roughnessFactor'))
print('accessors:')
for a in g.get('accessors', []):
    print(' ', a)