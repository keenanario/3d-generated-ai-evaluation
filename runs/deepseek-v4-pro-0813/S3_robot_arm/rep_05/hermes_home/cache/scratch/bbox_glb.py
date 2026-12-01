import json, struct, sys

def load_glb(path):
    f = open(path, 'rb').read()
    off = 12
    gltf = None
    bin_chunk = None
    while off < len(f):
        clen, ctype = struct.unpack('<II', f[off:off+8]); off += 8
        chunk = f[off:off+clen]; off += clen
        if ctype == 0x4E4F534A:
            j = chunk
            while True:
                try:
                    gltf = json.loads(j.decode('utf-8'))
                    break
                except Exception:
                    j = j.rstrip(b' \0')
                    if not j:
                        raise
        elif ctype == 0x004E4942:
            bin_chunk = chunk
    return gltf, bin_chunk

COMP_TYPES = {5120: ('b', 1), 5121: ('B', 1), 5122: ('h', 2), 5123: ('H', 2),
              5125: ('I', 4), 5126: ('f', 4)}
COMP_COUNT = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}

def read_accessor(gltf, bin_chunk, idx):
    acc = gltf['accessors'][idx]
    bv = gltf['bufferViews'][acc.get('bufferView', 0)]
    fmt, size = COMP_TYPES[acc['componentType']]
    count = COMP_COUNT[acc['type']]
    byte_off = bv.get('byteOffset', 0) + acc.get('byteOffset', 0)
    n = acc['count']
    stride = bv.get('byteStride', size * count)
    return [[struct.unpack_from(fmt, bin_chunk, byte_off + i*stride + c*size)[0]
             for c in range(count)] for i in range(n)]

gltf, bin_chunk = load_glb(sys.argv[1])
nodes = gltf['nodes']
meshes = gltf['meshes']

for mesh_i, mesh in enumerate(meshes):
    node = next(n for n in nodes if n.get('mesh') == mesh_i)
    prim = mesh['primitives'][0]
    pos = read_accessor(gltf, bin_chunk, prim['attributes']['POSITION'])
    acc = gltf['accessors'][prim['attributes']['POSITION']]
    print(f"{node['name']:24s} node_translation={node.get('translation')}")
    print(f"   accessor min={[round(v,5) for v in acc.get('min',[])]}")
    print(f"   accessor max={[round(v,5) for v in acc.get('max',[])]}")