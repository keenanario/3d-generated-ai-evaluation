import json, struct

path = '/Users/socslab/Documents/metric/web3d-benchmark/runs/deepseek-v4-pro-0813/S1_desk_lamp/rep_02/workspace/public/assets/desk_lamp_ref.glb'
with open(path, 'rb') as f:
    data = f.read()

offset = 12
chunks = []
total = struct.unpack('<I', data[8:12])[0]
while offset < total:
    clen, ctype = struct.unpack('<I4s', data[offset:offset+8])
    cdata = data[offset+8:offset+8+clen]
    chunks.append((ctype.decode(), cdata))
    offset += 8 + clen

doc = json.loads(next(c[1] for c in chunks if c[0] == 'JSON'))
for i, n in enumerate(doc.get('nodes', [])):
    print(f'[{i}] name={n.get("name")!r}')
    print('     translation=', n.get('translation'))
    print('     rotation=', n.get('rotation'))
    print('     scale=', n.get('scale'))
    print('     matrix=', n.get('matrix'))
    print('     children=', n.get('children'))
