import json, struct, sys

path = sys.argv[1]
with open(path, "rb") as f:
    data = f.read()

off = 12
chunks = []
while off < len(data):
    clen, ctype = struct.unpack("<I4s", data[off:off+8])
    chunks.append((ctype, data[off+8:off+8+clen]))
    off += 8 + clen

json_chunk = next(d for c, d in chunks if c == b'JSON')
bin_data = next(d for c, d in chunks if c == b'BIN\x00')
gltf = json.loads(json_chunk.decode('utf-8'))

def accessor_minmax(idx):
    acc = gltf["accessors"][idx]
    mn = acc.get("min")
    mx = acc.get("max")
    return acc.get("count"), mn, mx

# For each mesh, find POSITION accessor min/max (glTF Y-up) and compare.
for i, m in enumerate(gltf["meshes"]):
    for p in m["primitives"]:
        pos = p["attributes"].get("POSITION")
        n, mn, mx = accessor_minmax(pos)
        print(f"mesh[{i}] {m['name']!r}: verts={n} min={mn} max={mx}")

# Overall bounds across primitives
overall_min = [float('inf')]*3
overall_max = [float('-inf')]*3
for m in gltf["meshes"]:
    for p in m["primitives"]:
        pos = p["attributes"].get("POSITION")
        _, mn, mx = accessor_minmax(pos)
        for k in range(3):
            overall_min[k] = min(overall_min[k], mn[k])
            overall_max[k] = max(overall_max[k], mx[k])
print("OVERALL min:", [round(v,4) for v in overall_min])
print("OVERALL max:", [round(v,4) for v in overall_max])
print("OVERALL size:", [round(overall_max[k]-overall_min[k],4) for k in range(3)])

# triangle count
total_tris = 0
for m in gltf["meshes"]:
    for p in m["primitives"]:
        idx = p.get("indices")
        if idx is not None:
            total_tris += gltf["accessors"][idx]["count"] // 3
        else:
            total_tris += gltf["accessors"][p["attributes"]["POSITION"]]["count"] // 3
print("total triangles:", total_tris)