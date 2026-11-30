import json, struct, sys

path = sys.argv[1]
f = open(path, 'rb')
magic = f.read(4); ver = struct.unpack('<I', f.read(4))[0]; length = struct.unpack('<I', f.read(4))[0]
while True:
    hdr = f.read(8)
    if len(hdr) < 8: break
    clen = struct.unpack('<I', hdr[0:4])[0]; ctype = hdr[4:8].decode(); data = f.read(clen)
    if ctype == 'JSON':
        j = json.loads(data)
        print('--- nodes (world-relevant) ---')
        for i, n in enumerate(j.get('nodes', [])):
            tr = n.get('translation', [0,0,0])
            print(i, repr(n.get('name')), 'T=', [round(v,5) for v in tr], 'ROT' in n, 'SCALE' in n, 'children=', n.get('children'))
        print('--- mesh accessors vertex counts ---')
        for mi, m in enumerate(j.get('meshes', [])):
            p = m['primitives'][0]
            a = p['attributes']['POSITION']
            cnt = j['accessors'][a]['count']
            print(mi, repr(m.get('name')), 'verts', cnt, 'tris', cnt//3)
        print('--- materials ---')
        for mat in j.get('materials', []):
            pbr = mat.get('pbrMetallicRoughness', {})
            bf = pbr.get('baseColorFactor', [0,0,0,1])
            print(' ', repr(mat.get('name')), 'baseColor', [round(c,4) for c in bf], 'metallic', pbr.get('metallicFactor'), 'rough', pbr.get('roughnessFactor'))
        break
