import fs from 'fs';
const buf = fs.readFileSync('/Users/socslab/Documents/metric/web3d-benchmark/runs/deepseek-v4-pro-0813/S2_office_chair/rep_05/workspace/public/assets/office_chair_ref.glb');
let off = 12;
const jsonLen = buf.readUInt32LE(off); off += 4;
off += 4;
const json = JSON.parse(buf.slice(off, off + jsonLen).toString());
function walk(nodes) {
  for (const n of nodes) {
    console.log(JSON.stringify({ name: n.name ?? null, mesh: n.mesh ?? null, children: (n.children || []).length }));
    if (n.children) walk(n.children);
  }
}
walk(json.nodes);
console.log('--- meshes ---');
(json.meshes || []).forEach((m, i) => console.log(i, m.name ?? null, 'prims', m.primitives.length));
