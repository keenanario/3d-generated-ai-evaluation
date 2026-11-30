import struct, json, sys

def load_glb(path):
    d = open(path, 'rb').read()
    magic, ver, length = struct.unpack('<III', d[:12])
    off = 12
    json_body = None
    bins = []
    while off < len(d):
        clen, ctype = struct.unpack('<II', d[off:off+8])
        body = d[off+8:off+8+clen]
        if ctype == 0x4E4F534A:  # JSON
            json_body = body
        else:
            bins.append(body)
        off += 8 + clen
    return json.loads(json_body.decode('utf-8')), bins

if __name__ == '__main__':
    j, bins = load_glb(sys.argv[1])
    print('asset version', j.get('asset', {}).get('version'))
    print('materials:')
    for i, m in enumerate(j.get('materials', [])):
        pbr = m.get('pbrMetallicRoughness', {})
        bc = pbr.get('baseColorFactor')
        met = pbr.get('metallicFactor')
        rgh = pbr.get('roughnessFactor')
        print(f'  [{i}] name={m.get("name")} baseColorFactor={bc} metallic={met} roughness={rgh}')
    print('nodes:')
    for i, n in enumerate(j.get('nodes', [])):
        children = n.get('children')
        print(f'  [{i}] name={n.get("name")!r} mesh={n.get("mesh")} children={children}')
    sc = j.get('scenes', [])
    print('scenes:', json.dumps(sc))
    print('meshes:')
    for i, m in enumerate(j.get('meshes', [])):
        prims = m.get('primitives', [])
        tris = 0
        for p in prims:
            idx_acc = p.get('indices')
            if idx_acc is not None:
                tris += j['accessors'][idx_acc]['count'] // 3
            else:
                pos = p.get('attributes', {}).get('POSITION')
                if pos is not None:
                    tris += j['accessors'][pos]['count'] // 3
        print(f'  mesh[{i}] name={m.get("name")} primitives={len(prims)} triangles={tris}')