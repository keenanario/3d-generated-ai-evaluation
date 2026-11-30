import fs from 'fs';
const b = fs.readFileSync('/Users/socslab/Documents/metric/web3d-benchmark/runs/deepseek-v4-pro-0813/S3_robot_arm/rep_02/workspace/public/assets/robot_arm_ref.glb');
console.log('size', b.length, 'magic', b.readUInt32LE(0).toString(16), 'version', b.readUInt32LE(4), 'totalLen', b.readUInt32LE(8));
let off = 12;
while (off < b.length) {
  const clen = b.readUInt32LE(off);
  const ctype = b.readUInt32LE(off + 4);
  const name = b.slice(off + 4, off + 8).toString('ascii');
  console.log('chunk', name, 'len', clen);
  if (ctype === 0x4e4f534a) {
    const json = JSON.parse(b.slice(off + 8, off + 8 + clen).toString('utf8'));
    console.log(JSON.stringify(json, null, 1).slice(0, 6000));
  }
  off += 8 + clen;
}
