import json, struct, sys

def load_glb(path):
    f = open(path, 'rb').read()
    magic, ver, length = struct.unpack('<III', f[:12])
    off = 12
    gltf = None
    while off < len(f):
        clen, ctype = struct.unpack('<II', f[off:off+8]); off += 8
        chunk = f[off:off+clen]; off += clen
        if ctype == 0x4E4F534A:  # JSON
            j = chunk
            while True:
                try:
                    gltf = json.loads(j.decode('utf-8'))
                    break
                except Exception:
                    j = j.rstrip(b' \0')
                    if not j:
                        raise
    return gltf

gltf = load_glb(sys.argv[1])
nodes = gltf.get('nodes', [])
print('== nodes ==')
for i, n in enumerate(nodes):
    print(i, repr(n.get('name')), 'children', n.get('children'), 'mesh', n.get('mesh'),
          'translation', n.get('translation'), 'rotation', n.get('rotation'), 'scale', n.get('scale'))
print('== scenes ==', gltf.get('scenes'))
print('== meshes ==')
for m in gltf.get('meshes', []):
    prims = m.get('primitives', [])
    print(m.get('name'), 'prims', len(prims))
    for p in prims:
        pos = p.get('attributes', {}).get('POSITION')
        print('   mode', p.get('mode'), 'POSITION accessor', pos, 'material', p.get('material'))