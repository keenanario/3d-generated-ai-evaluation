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
COMP_COUNT = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}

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

def sub(a, b):
    return [a[i]-b[i] for i in range(3)]
def cross(a, b):
    return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]
def dot(a, b):
    return sum(a[i]*b[i] for i in range(3))

gltf, bin_chunk = load_glb(sys.argv[1])
nodes = gltf['nodes']
meshes = gltf['meshes']

print("Node  -> mesh/normal presence:")
for i, n in enumerate(nodes):
    if n.get('mesh') is not None:
        prim = meshes[n['mesh']]['primitives'][0]
        has_n = 'NORMAL' in prim['attributes']
        print(f"  {n['name']:24s} NORMAL={'yes' if has_n else 'NO'}")

# Outward-normal check: geometric (face normal) vs (centroid -> face centroid)
print("\nOutward normal check (geometric normal vs radial direction):")
all_ok = True
for mi, mesh in enumerate(meshes):
    prim = mesh['primitives'][0]
    pos = read_accessor(gltf, bin_chunk, prim['attributes']['POSITION'])
    nrm = read_accessor(gltf, bin_chunk, prim['attributes']['NORMAL'])
    idx = read_accessor(gltf, bin_chunk, prim['indices']) if 'indices' in prim else None
    if idx and isinstance(idx[0], list):
        idx = [x[0] for x in idx]
    cx = sum(p[0] for p in pos)/len(pos)
    cy = sum(p[1] for p in pos)/len(pos)
    cz = sum(p[2] for p in pos)/len(pos)
    cnt = len(idx)//3 if idx else len(pos)//3
    good = 0
    for t in range(cnt):
        if idx:
            a, b, c = pos[idx[3*t]], pos[idx[3*t+1]], pos[idx[3*t+2]]
        else:
            a, b, c = pos[3*t], pos[3*t+1], pos[3*t+2]
        face_center = [(a[i]+b[i]+c[i])/3 for i in range(3)]
        radial = [face_center[i]-(cx,cy,cz)[i] for i in range(3)]
        geo = cross(sub(b, a), sub(c, a))
        # dot(radial, geometric normal) > 0 => outward
        if dot(radial, geo) > 0:
            good += 1
    frac = good/cnt
    node = next(n for n in nodes if n.get('mesh') == mi)
    status = "OK" if frac > 0.9 else ("MIXED" if frac > 0.5 else "INVERTED?")
    if frac <= 0.9:
        all_ok = False
    print(f"  {node['name']:24s} outward fraction {frac:.3f}  {status}")

print("\nRESULT:", "ALL OUTWARD OK" if all_ok else "CHECK NEEDED")