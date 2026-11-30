import fs from 'node:fs';

const buf = fs.readFileSync('/Users/socslab/Documents/metric/web3d-benchmark/runs/deepseek-v4-pro-0813/S1_desk_lamp/rep_01/workspace/public/assets/desk_lamp_ref.glb');
console.log('magic', buf.toString('ascii', 0, 4), 'version', buf.readUInt32LE(4), 'length', buf.readUInt32LE(8));
let off = 12;
while (off < buf.length - 8) {
  const len = buf.readUInt32LE(off);
  const type = buf.toString('ascii', off + 4, off + 8);
  console.log('chunk', type, 'len', len);
  if (type === 'JSON') {
    const json = JSON.parse(buf.toString('utf8', off + 8, off + 8 + len));
    console.log('--- JSON chunk keys:', Object.keys(json));
    if (json.nodes) {
      console.log('nodes count:', json.nodes.length);
      json.nodes.forEach((n, i) => {
        const t = n.translation || [0, 0, 0];
        const r = n.rotation ? '[' + n.rotation.join(',') + ']' : '-';
        const sc = n.scale ? JSON.stringify(n.scale) : '-';
        console.log(
          i,
          'name=' + JSON.stringify(n.name),
          'mesh=' + n.mesh,
          'children=' + JSON.stringify(n.children),
          'translation=' + JSON.stringify(t),
          'rot=' + r,
          'scale=' + sc,
        );
      });
    }
    if (json.meshes) {
      console.log('meshes count:', json.meshes.length);
      json.meshes.forEach((m, i) => {
        console.log(
          ' mesh', i,
          'name=' + JSON.stringify(m.name),
          'primitives', m.primitives.map((p) => ({
            mode: p.mode,
            material: p.material,
            attributes: Object.keys(p.attributes),
          })),
        );
      });
    }
    if (json.materials) {
      console.log('materials count:', json.materials.length);
      json.materials.forEach((m, i) => {
        console.log(
          ' mat', i,
          'name=' + JSON.stringify(m.name),
          'pbr=' + JSON.stringify(m.pbrMetallicRoughness),
        );
      });
    }
    // print scene hierarchy
    if (json.scenes && json.scene !== undefined) {
      console.log('scene root children:', JSON.stringify(json.scenes[json.scene].nodes));
    }
  }
  off += 8 + len;
}