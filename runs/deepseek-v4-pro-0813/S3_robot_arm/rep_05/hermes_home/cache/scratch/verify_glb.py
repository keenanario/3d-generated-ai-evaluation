import json, struct, sys
from math import sqrt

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
    out = []
    for i in range(n):
        row = []
        for c in range(count):
            o = byte_off + i * stride + c * size
            row.append(struct.unpack_from(fmt, bin_chunk, o)[0])
        out.append(row if count > 1 else row[0])
    return out

def node_matrix(node):
    t = node.get('translation', [0, 0, 0])
    r = node.get('rotation')
    s = node.get('scale', [1, 1, 1])
    if r is None:
        x, y, z, w = 0, 0, 0, 1
    else:
        x, y, z, w = r
    # quaternion -> 3x3
    n = x*x + y*y + z*z + w*w
    if n == 0:
        n = 1
    ss = 2.0 / n
    wx, wy, wz = ss*w*x, ss*w*y, ss*w*z
    xx, xy, xz = ss*x*x, ss*x*y, ss*x*z
    yy, yz, zz = ss*y*y, ss*y*z, ss*z*z
    R = [
        [1-(yy+zz), xy-wz, xz+wy],
        [xy+wz, 1-(xx+zz), yz-wx],
        [xz-wy, yz+wx, 1-(xx+yy)],
    ]
    return [R[0][0]*s[0], R[0][1]*s[0], R[0][2]*s[0], t[0],
            R[1][0]*s[1], R[1][1]*s[1], R[1][2]*s[1], t[1],
            R[2][0]*s[2], R[2][1]*s[2], R[2][2]*s[2], t[2]]

def mat_mul(m, v):
    return [
        m[0]*v[0] + m[1]*v[1] + m[2]*v[2] + m[3]*v[3],
        m[4]*v[0] + m[5]*v[1] + m[6]*v[2] + m[7]*v[3],
        m[8]*v[0] + m[9]*v[1] + m[10]*v[2] + m[11]*v[3],
    ]

gltf, bin_chunk = load_glb(sys.argv[1])
nodes = gltf['nodes']
meshes = gltf['meshes']

total_tris = 0
per_node_tris = {}

mn = [float('inf')]*3
mx = [float('-inf')]*3

for mesh_i, mesh in enumerate(meshes):
    node_idx = next(i2 for i2, n in enumerate(nodes) if n.get('mesh') == mesh_i)
    prim = mesh['primitives'][0]
    pos = read_accessor(gltf, bin_chunk, prim['attributes']['POSITION'])
    idx_acc = prim.get('indices')
    if idx_acc is not None:
        indices = read_accessor(gltf, bin_chunk, idx_acc)
        tri_count = len(indices) // 3
    else:
        tri_count = len(pos) // 3
    total_tris += tri_count
    per_node_tris[nodes[node_idx]['name']] = tri_count
    m = node_matrix(nodes[node_idx])
    for p in pos:
        w = mat_mul(m, [p[0], p[1], p[2], 1.0])
        for k in range(3):
            mn[k] = min(mn[k], w[k])
            mx[k] = max(mx[k], w[k])

size = [mx[k] - mn[k] for k in range(3)]

print(f"TOTAL_TRIANGLES = {total_tris}")
for name, t in sorted(per_node_tris.items()):
    print(f"  {name:24s} {t}")
print("\nWorld-space (glTF Y-up) bounds:")
print(f"  min = {[round(v,5) for v in mn]}")
print(f"  max = {[round(v,5) for v in mx]}")
print(f"  size (x,y,z) = {[round(v,5) for v in size]}")
print("\nBlender Z-up interpretation:")
bx = size[0]
by = size[2]
bz = size[1]
print(f"  Width  (X) = {bx:.4f} m  (target 0.24 +/- 0.04)")
print(f"  Depth  (Y) = {by:.4f} m  (target 0.42 - 0.50)")
print(f"  Height (Z) = {bz:.4f} m  (target 0.58 +/- 0.05)")