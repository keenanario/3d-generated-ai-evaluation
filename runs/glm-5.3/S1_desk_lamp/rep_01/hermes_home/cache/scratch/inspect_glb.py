import json, struct

data = open('public/assets/desk_lamp_generated.glb', 'rb').read()
json_len = struct.unpack('<I', data[12:16])[0]
j = json.loads(data[20:20 + json_len])
xs, ys, zs = [], [], []
for node in j['nodes']:
    if 'mesh' in node:
        acc = j['meshes'][node['mesh']]['primitives'][0]['attributes']['POSITION']
        mn, mx = j['accessors'][acc]['min'], j['accessors'][acc]['max']
        print(node['name'], 'min', mn, 'max', mx)
        xs += [mn[0], mx[0]]; ys += [mn[1], mx[1]]; zs += [mn[2], mx[2]]
print('bounds X %.4f..%.4f Y %.4f..%.4f Z %.4f..%.4f' % (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))
print('width X=%.4f depth Y=%.4f height Z=%.4f' % (max(xs)-min(xs), max(ys)-min(ys), max(zs)-min(zs)))
