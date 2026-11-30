import fs from 'node:fs';

const buf = fs.readFileSync('/Users/socslab/Documents/metric/web3d-benchmark/runs/deepseek-v4-pro-0813/S2_office_chair/rep_02/workspace/public/assets/office_chair_ref.glb');

const magic = buf.toString('ascii', 0, 4);
const version = buf.readUInt32LE(4);
const length = buf.readUInt32LE(8);
console.log('magic', magic, 'version', version, 'length', length);

let offset = 12;
let json = null;
const chunks = [];
while (offset < buf.length) {
  const chunkLen = buf.readUInt32LE(offset);
  const chunkType = buf.toString('ascii', offset + 4, offset + 8);
  chunks.push({ chunkType, chunkLen });
  if (chunkType === 'JSON') {
    json = JSON.parse(buf.toString('utf8', offset + 8, offset + 8 + chunkLen));
  }
  offset += 8 + chunkLen;
}
console.log('chunks', JSON.stringify(chunks));
console.log('asset', JSON.stringify(json.asset));
console.log('--- NODES ---');
for (const n of json.nodes) {
  console.log(JSON.stringify(n));
}
console.log('--- SCENES ---', JSON.stringify(json.scenes));
console.log('--- MESHES (count) ---', json.meshes ? json.meshes.length : 0);