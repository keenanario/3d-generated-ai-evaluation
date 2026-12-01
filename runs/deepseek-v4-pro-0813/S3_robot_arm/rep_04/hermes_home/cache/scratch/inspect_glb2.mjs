import fs from 'node:fs';

const buf = fs.readFileSync('/Users/socslab/Documents/metric/web3d-benchmark/runs/deepseek-v4-pro-0813/S3_robot_arm/rep_04/workspace/public/assets/robot_arm_ref.glb');
const chunkLen = buf.readUInt32LE(12);
const json = JSON.parse(buf.slice(20, 20 + chunkLen).toString('utf8'));

console.log('extensionsUsed:', JSON.stringify(json.extensionsUsed));
console.log('extensionsRequired:', JSON.stringify(json.extensionsRequired));

// scene structure
console.log('scenes:', JSON.stringify(json.scenes));
const names = (json.nodes || []).map((n) => ({ name: n.name, mesh: n.mesh, children: n.children }));
console.log('nodes:', JSON.stringify(names, null, 0));

// check for textures
const mats = json.materials || [];
mats.forEach((m, i) => {
  const keys = Object.keys(m);
  const pbr = m.pbrMetallicRoughness || {};
  console.log('mat', i, m.name, 'keys', keys.join(','), 'hasTex', !!pbr.baseColorTexture, 'hasVertexColors?', '');
});
// primitive attributes (vertex colors?)
const meshes = json.meshes || [];
meshes.forEach((m) => {
  (m.primitives || []).forEach((p) => {
    console.log('prim attrs:', Object.keys(p.attributes || {}).join(','));
  });
});