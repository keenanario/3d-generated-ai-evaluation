import struct, json, sys
data = open(sys.argv[1], 'rb').read()
length, = struct.unpack('<I', data[12:16])
g = json.loads(data[20:20+length])
print('asset:', g.get('asset'))
for n in g.get('nodes', []):
    print('node:', repr(n.get('name')), 'mesh:', n.get('mesh'), 'children:', n.get('children'),
          't:', n.get('translation'), 'r:', n.get('rotation'), 's:', n.get('scale'))
print('meshes:', [(m.get('name'), len(m.get('primitives', []))) for m in g.get('meshes', [])])
print('materials:', [m.get('name') for m in g.get('materials', [])])
for i, a in enumerate(g.get('accessors', [])):
    if a.get('type') == 'VEC3' and 'min' in a:
        print('acc', i, 'min', a['min'], 'max', a['max'])
