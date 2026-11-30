import struct, json, sys

def load_glb(path):
    d = open(path, 'rb').read()
    off = 12
    json_body = None
    while off < len(d):
        clen, ctype = struct.unpack('<II', d[off:off+8])
        body = d[off+8:off+8+clen]
        if ctype == 0x4E4F534A:
            json_body = body
        off += 8 + clen
    return json.loads(json_body.decode('utf-8'))

j = load_glb(sys.argv[1])
for i, n in enumerate(j.get('nodes', [])):
    print(f'[{i}] name={n.get("name")!r} translation={n.get("translation")} rotation={n.get("rotation")} scale={n.get("scale")} matrix={n.get("matrix")} children={n.get("children")}')