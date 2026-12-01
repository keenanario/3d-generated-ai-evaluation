import struct, json, sys

path = sys.argv[1]
data = open(path, "rb").read()
magic, version, length = struct.unpack_from("<III", data, 0)
print("magic", hex(magic), "version", version, "length", length)
off = 12
chunks = {}
while off < len(data):
    clen, ctype = struct.unpack_from("<II", data, off)
    off += 8
    cdata = data[off:off + clen]
    off += clen
    name = ctype.to_bytes(4, "little")
    chunks[name] = cdata
    print("chunk", name.decode("latin1"), "len", clen)
gltf = json.loads(chunks[b"JSON"].rstrip(b" \x00"))
print("scene roots:", gltf["scenes"])
print("nodes:")
for n in gltf.get("nodes", []):
    print("  ", repr(n.get("name")), "mesh=", n.get("mesh"), "children=", n.get("children"))
print("meshes:", [m.get("name") for m in gltf.get("meshes", [])])
print("materials:")
for mat in gltf.get("materials", []):
    p = mat.get("pbrMetallicRoughness", {})
    print("  ", mat.get("name"), "bc=", p.get("baseColorFactor"),
          "metal=", p.get("metallicFactor"), "rough=", p.get("roughnessFactor"))