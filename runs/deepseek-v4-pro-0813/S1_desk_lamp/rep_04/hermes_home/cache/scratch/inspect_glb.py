import json, struct

data = open('/Users/socslab/Documents/metric/web3d-benchmark/runs/deepseek-v4-pro-0813/S1_desk_lamp/rep_04/workspace/public/assets/desk_lamp_generated.glb', 'rb').read()
magic, version, length = struct.unpack('<III', data[:12])
print('magic', hex(magic), 'version', version, 'length', length)
jlen, jtype = struct.unpack('<II', data[12:20])
js = json.loads(data[20:20 + jlen])
print('--- nodes ---')
for n in js.get('nodes', []):
    print('  node:', repr(n.get('name')), 'children', n.get('children'), 'mesh', n.get('mesh'), 'translation', n.get('translation'))
print('--- meshes ---')
for m in js.get('meshes', []):
    for p in m.get('primitives', []):
        print('  mesh', repr(m.get('name')), 'mode', p.get('mode'), 'material', p.get('material'), 'attrs', list(p.get('attributes', {}).keys()))
print('--- materials ---')
for m in js.get('materials', []):
    p = m.get('pbrMetallicRoughness', {})
    ext = m.get('extensions', {})
    print('  mat:', repr(m.get('name')), 'baseColor', p.get('baseColorFactor'), 'metallic', p.get('metallicFactor'), 'rough', p.get('roughnessFactor'), 'emissive', m.get('emissiveFactor'), 'emissiveStrength', ext.get('KHR_materials_emissive_strength'))
print('--- extensionsUsed', js.get('extensionsUsed'))
print('--- scenes ---')
for s in js.get('scenes', []):
    print('  scene', s.get('name'), 'nodes', s.get('nodes'))
