import fs from 'node:fs';

const buf = fs.readFileSync('/Users/socslab/Documents/metric/web3d-benchmark/runs/deepseek-v4-pro-0813/S3_robot_arm/rep_04/workspace/public/assets/robot_arm_ref.glb');
const magic = buf.slice(0, 4).toString('ascii');
const version = buf.readUInt32LE(4);
const length = buf.readUInt32LE(8);
console.log('magic', magic, 'version', version, 'declaredLength', length, 'actualBytes', buf.length);

const chunkLen = buf.readUInt32LE(12);
const chunkType = buf.slice(16, 20).toString('ascii');
console.log('chunk:', chunkType, chunkLen);
const json = JSON.parse(buf.slice(20, 20 + chunkLen).toString('utf8'));

console.log('asset:', JSON.stringify(json.asset));

const nodes = json.nodes || [];
console.log('\nnode count:', nodes.length);
nodes.forEach((n, i) => {
  const extra = [];
  if (n.mesh !== undefined) extra.push('mesh=' + n.mesh);
  if (n.name) extra.push('name=' + n.name);
  if (n.children && n.children.length) extra.push('children=' + JSON.stringify(n.children));
  console.log(i, extra.join(' ') || '(unnamed childless)');
});

const meshes = json.meshes || [];
console.log('\nmesh count:', meshes.length);
meshes.forEach((m, i) => {
  const prims = m.primitives || [];
  const names = prims.map((p) => 'mat=' + p.material);
  console.log('mesh', i, m.name || '(unnamed)', names.join(','), 'primCount', prims.length);
});

const mats = json.materials || [];
console.log('\nmaterial count:', mats.length);
mats.forEach((m, i) => {
  const c = m.pbrMetallicRoughness && m.pbrMetallicRoughness.baseColorFactor;
  console.log('mat', i, m.name || '(unnamed)', 'baseColorFactor', JSON.stringify(c));
});

const mins = [];
(json.accessors || []).forEach((a) => {
  if (a.min) mins.push(a.min);
});
console.log('\naccessors with min:', mins.length);
if (mins.length) {
  const min = [Infinity, Infinity, Infinity];
  mins.forEach((m) => { for (let k = 0; k < 3; k++) min[k] = Math.min(min[k], m[k]); });
  console.log('global min (positions)', min);
}