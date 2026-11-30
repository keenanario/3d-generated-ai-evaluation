import json, struct, sys

path = sys.argv[1]
data = open(path, "rb").read()
assert struct.unpack_from("<I", data, 0)[0] == 0x46546C67
off = 12
clen, ctype = struct.unpack_from("<II", data, off)
off += 8
gltf = json.loads(data[off:off + clen])
print("NODES:")
for i, n in enumerate(gltf["nodes"]):
    print("  %d %r mesh=%s children=%s trans=%s" % (
        i, n.get("name"), n.get("mesh"), n.get("children"), n.get("translation")))
print("MESHES:", [m.get("name") for m in gltf["meshes"]])
for m in gltf.get("materials", []):
    p = m.get("pbrMetallicRoughness", {})
    ext = (m.get("extensions") or {}).get("KHR_materials_emissive_strength", {})
    print("MAT", m.get("name"),
          "base", p.get("baseColorFactor"),
          "metal", p.get("metallicFactor"),
          "rough", p.get("roughnessFactor"),
          "emissive", m.get("emissiveFactor"),
          "strength", ext.get("emissiveStrength"))
print("extUsed", gltf.get("extensionsUsed"))
print("BOUNDS:")
for mi, mesh in enumerate(gltf["meshes"]):
    prim = mesh["primitives"][0]
    pa = gltf["accessors"][prim["attributes"]["POSITION"]]
    print("  ", mesh.get("name"),
          "min", [round(x, 4) for x in pa.get("min", [])],
          "max", [round(x, 4) for x in pa.get("max", [])])
