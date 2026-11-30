import struct, json, sys

path = sys.argv[1]
with open(path, "rb") as f:
    data = f.read()

magic, version, length = struct.unpack_from("<III", data, 0)
print("magic", hex(magic), "version", version, "declared", length, "actual", len(data))

json_len, json_type = struct.unpack_from("<II", data, 12)
gltf = json.loads(data[20:20+json_len])
print("JSON chunk type", json_type, "len", json_len)

print("--- scenes/root ---")
print("scene", gltf.get("scene"))
for s in gltf.get("scenes", []):
    print("scene", s.get("name"), "nodes", s.get("nodes"))

print("--- nodes ---")
nodes = gltf.get("nodes", [])
for i, n in enumerate(nodes):
    print(i, repr(n.get("name")), "mesh", n.get("mesh"), "children", n.get("children"),
          "translation", n.get("translation"), "rotation", n.get("rotation"), "scale", n.get("scale"))

print("--- materials ---")
for i, m in enumerate(gltf.get("materials", [])):
    pbr = m.get("pbrMetallicRoughness", {})
    print(i, repr(m.get("name")), "baseColorFactor=", pbr.get("baseColorFactor"),
          "metallic=", pbr.get("metallicFactor"), "rough=", pbr.get("roughnessFactor"))

print("--- meshes ---")
for i, m in enumerate(gltf.get("meshes", [])):
    print(i, repr(m.get("name")), "primitives", len(m.get("primitives", [])))
    for p in m.get("primitives", []):
        print("   mode", p.get("mode"), "material", p.get("material"), "attrs", list(p.get("attributes", {}).keys()))

print("--- accessors count ---")
print(len(gltf.get("accessors", [])))
print("--- extensionsUsed ---")
print(gltf.get("extensionsUsed"))
print("--- asset ---")
print(gltf.get("asset"))