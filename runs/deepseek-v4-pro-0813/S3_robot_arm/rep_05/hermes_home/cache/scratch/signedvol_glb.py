import json, struct, sys

def load_glb(path):
    f = open(path, 'rb').read()
    off = 12
    gltf = None; bin_chunk = None
    while off < len(f):
        clen, ctype = struct.unpack('<II', f[off:off+8]); off += 8
        chunk = f[off:off+clen]; off += clen
        if ctype == 0x4E4F534A:
            j = chunk
            while True:
                try:
                    gltf = json.loads(j.decode('utf-8')); break
                except Exception:
                    j = j.rstrip(b' \0')
                    if not j: raise
        elif ctype == 0x004E4942:
            bin_chunk = chunk
    return gltf, bin_chunk

COMP_TYPES = {5123: ('H', 2), 5126: ('f', 4)}
COMP_COUNT = {'SCALAR': 1, 'VEC3': 3}

def read_accessor(gltf, bin_chunk, idx):
    acc = gltf['accessors'][idx]
    bv = gltf['bufferViews'][acc.get('bufferView', 0)]
    fmt, size = COMP_TYPES[acc['componentType']]
    count = COMP_COUNT[acc['type']]
    byte_off = bv.get('byteOffset', 0) + acc.get('byteOffset', 0)
    n = acc['count']
    stride = bv.get('byteStride', size * count)
    rows = []
    for i in range(n):
        row = [struct.unpack_from(fmt, bin_chunk, byte_off + i*stride + c*size)[0] for c in range(count)]
        rows.append(row if count > 1 else row[0])
    return rows

def sub(a, b): return [a[i]-b[i] for i in range(3)]
def cross(a, b): return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]
def dot(a, b): return sum(a[i]*b[i] for i in range(3))

gltf, bin_chunk = load_glb(sys.argv[1])
nodes, meshes = gltf['nodes'], gltf['meshes']

print("Signed-volume outward-normal check (positive volume => outward):")
all_ok = True
for mi, mesh in enumerate(meshes):
    prim = mesh['primitives'][0]
    pos = read_accessor(gltf, bin_chunk, prim['attributes']['POSITION'])
    idx = read_accessor(gltf, bin_chunk, prim['indices'])
    if isinstance(idx[0], list):
        idx = [x[0] for x in idx]
    vol = 0.0
    for t in range(len(idx)//3):
        a, b, c = pos[idx[3*t]], pos[idx[3*t+1]], pos[idx[3*t+2]]
        n = cross(sub(b, a), sub(c, a))  # geometric normal (2x area, outward)
        # signed volume contribution
        vol += dot(a, n) / 6.0
    node = next(n for n in nodes if n.get('mesh') == mi)
    status = "OUTWARD" if vol > 0 else ("INVERTED!" if vol < 0 else "zero/deg")
    if vol <= 0:
        all_ok = False
    print(f"  {node['name']:24s} signed_volume={vol:+.4f}  {status}")

print("\nRESULT:", "ALL NORMALS OUTWARD" if all_ok else "CHECK NEEDED")