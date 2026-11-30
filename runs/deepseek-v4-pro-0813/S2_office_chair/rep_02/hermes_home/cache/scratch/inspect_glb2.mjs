import fs from 'node:fs';

const buf = fs.readFileSync('/Users/socslab/Documents/metric/web3d-benchmark/runs/deepseek-v4-pro-0813/S2_office_chair/rep_02/workspace/public/assets/office_chair_ref.glb');

let offset = 12;
let json = null;
while (offset < buf.length) {
  const chunkLen = buf.readUInt32LE(offset);
  const chunkType = buf.toString('ascii', offset + 4, offset + 8);
  if (chunkType === 'JSON') {
    json = JSON.parse(buf.toString('utf8', offset + 8, offset + 8 + chunkLen));
  }
  offset += 8 + chunkLen;
}

console.log('--- MATERIALS ---');
for (let i = 0; i < (json.materials || []).length; i++) {
  const m = json.materials[i];
  console.log(i, m.name, JSON.stringify(m));
}
console.log('--- MESH PRIMITIVES ---');
for (let i = 0; i < (json.meshes || []).length; i++) {
  const m = json.meshes[i];
  console.log('mesh', i, m.name, 'primitives', JSON.stringify(m.primitives.map((p) => ({ material: p.material, attributes: Object.keys(p.attributes) }))));
}