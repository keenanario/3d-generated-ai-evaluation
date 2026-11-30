const fs = require('fs');
const path = process.argv[2];
const d = fs.readFileSync(path);
console.log('size', d.length);
let off = 12;
while (off < d.length) {
  const clen = d.readUInt32LE(off), ct = d.readUInt32LE(off + 4);
  if (ct === 0x4E4F534A) {
    const j = JSON.parse(d.slice(off + 8, off + 8 + clen).toString());
    console.log(JSON.stringify(j, null, 1));
  }
  off += 8 + clen;
}