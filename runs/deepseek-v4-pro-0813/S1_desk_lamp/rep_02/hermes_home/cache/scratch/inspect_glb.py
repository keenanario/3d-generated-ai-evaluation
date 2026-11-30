import json, struct, sys

path = '/Users/socslab/Documents/metric/web3d-benchmark/runs/deepseek-v4-pro-0813/S1_desk_lamp/rep_02/workspace/public/assets/desk_lamp_ref.glb'
with open(path, 'rb') as f:
    data = f.read()

magic, version, length = struct.unpack('<III', data[:12])
print('magic', magic, 'version', version, 'length', length, 'filesize', len(data))

def read_chunks(offset, total):
    chunks = []
    while offset < total:
        clen, ctype = struct.unpack('<I4s', data[offset:offset+8])
        cdata = data[offset+8:offset+8+clen]
        chunks.append((ctype.decode(), cdata))
        offset += 8 + clen
    return chunks

chunks = read_chunks(12, min(length, len(data)))
print('chunks:', [c[0] for c in chunks])
json_chunk = next(c[1] for c in chunks if c[0] == 'JSON')
doc = json.loads(json_chunk)

# nodes
nodes = doc.get('nodes', [])
print('num nodes:', len(nodes))
for i, n in enumerate(nodes):
    name = n.get('name', f'<unnamed_{i}>')
    children = n.get('children', [])
    mesh = n.get('mesh')
    print(f'  [{i}] name={name!r} mesh={mesh} children={children}')

def walk(nodes, idx, depth=0):
    pass

# meshes and primitives / materials
meshes = doc.get('meshes', [])
print('num meshes:', len(meshes))
materials = doc.get('materials', [])
print('num materials:', len(materials))
for i, m in enumerate(materials):
    print(f'  mat[{i}] name={m.get("name")!r} pbr baseColorFactor={m.get("pbrMetallicRoughness",{}).get("baseColorFactor")}')

# scene / root nodes
print('scenes:', doc.get('scenes'))
print('scene default:', doc.get('scene'))

# accessors min/max for bounding box
mins = None
maxs = None
for acc in doc.get('accessors', []):
    if 'min' in acc:
        mn = acc['min']; mx = acc['max']
        if mins is None:
            mins = list(mn); maxs = list(mx)
        else:
            mins = [min(a,b) for a,b in zip(mins, mn)]
            maxs = [max(a,b) for a,b in zip(maxs, mx)]
print('global min:', mins)
print('global max:', maxs)
