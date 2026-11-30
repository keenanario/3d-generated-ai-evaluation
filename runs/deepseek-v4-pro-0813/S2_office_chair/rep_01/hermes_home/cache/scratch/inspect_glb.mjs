import fs from 'fs';
const b = fs.readFileSync('/Users/socslab/Documents/metric/web3d-benchmark/runs/deepseek-v4-pro-0813/S2_office_chair/rep_01/workspace/public/assets/office_chair_ref.glb');
console.log('magic', b.slice(0, 4).toString());
console.log('version', b.readUInt32LE(4));
console.log('total len', b.readUInt32LE(8));
let off = 12;
while (off < b.length) {
  const len = b.readUInt32LE(off);
  const type = b.slice(off + 4, off + 8).toString();
  console.log('chunk', type, 'len', len);
  if (type === 'JSON') {
    const json = JSON.parse(b.slice(off + 8, off + 8 + len).toString());
    console.log('JSON keys', Object.keys(json));
    fs.writeFileSync('/tmp/glb.json', JSON.stringify(json, null, 2));
  }
  off += 8 + len;
}
