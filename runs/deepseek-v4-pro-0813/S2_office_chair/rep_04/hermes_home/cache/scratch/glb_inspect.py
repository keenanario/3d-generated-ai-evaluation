import json, struct, sys

path = sys.argv[1]
with open(path, "rb") as f:
    data = f.read()

magic, version, length = struct.unpack("<4sII", data[:12])
print("magic", magic, "version", version, "length", length, "actual", len(data))

off = 12
chunks = []
while off < len(data):
    clen, ctype = struct.unpack("<I4s", data[off:off+8])
    cdata = data[off+8:off+8+clen]
    chunks.append((ctype, cdata))
    print("chunk", ctype, "clen", clen, "head", repr(cdata[:15]), "tail", repr(cdata[-4:]))
    off += 8 + clen

json_chunk = next(d for c, d in chunks if c == b'JSON')
gltf = json.loads(json_chunk.decode('utf-8'))

print("nodes:")
for i, n in enumerate(gltf.get("nodes", [])):
    print(f"  [{i}] name={n.get('name')!r} mesh={n.get('mesh')} children={n.get('children')} translation={n.get('translation')} rotation={n.get('rotation')} matrix={n.get('matrix')}")

print("scenes:", gltf.get("scenes"))
print("scene root nodes:", gltf["scenes"][0].get("nodes"))

print("meshes:")
for i, m in enumerate(gltf.get("meshes", [])):
    prims = m.get("primitives", [])
    mat = prims[0].get("material") if prims else None
    print(f"  mesh[{i}] name={m.get('name')!r} primitives={len(prims)} material={mat}")

mats = gltf.get("materials", [])
print("materials:")
for i, mm in enumerate(mats):
    pbr = mm.get("pbrMetallicRoughness", {})
    print(f"  mat[{i}] name={mm.get('name')!r} baseColorFactor={pbr.get('baseColorFactor')} metallic={pbr.get('metallicFactor')} roughness={pbr.get('roughnessFactor')}")