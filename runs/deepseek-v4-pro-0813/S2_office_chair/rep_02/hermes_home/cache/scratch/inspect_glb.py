import struct, json
p = "public/assets/office_chair_generated.glb"
with open(p, "rb") as f:
    data = f.read()
magic, version, length = struct.unpack("<III", data[:12])
jlen, jtype = struct.unpack("<II", data[12:20])
gltf = json.loads(data[20:20 + jlen])
print("magic_ok", magic == 0x46546C67, "version", version)
print("NODES:")
for i, n in enumerate(gltf["nodes"]):
    print(f"  [{i}] name={n.get('name')!r} mesh={n.get('mesh')} children={n.get('children')}")
print("MESHES:")
for i, m in enumerate(gltf["meshes"]):
    prims = m["primitives"]
    mats = [p.get("material") for p in prims]
    print(f"  [{i}] name={m.get('name')!r} primitives={len(prims)} materials={mats}")
print("MATERIALS:")
for i, m in enumerate(gltf.get("materials", [])):
    print(f"  [{i}] name={m.get('name')!r}")
print("SCENE root nodes:", gltf["scenes"][0]["nodes"])
# total triangle-ish count via accessors is skipped; already reported by script
