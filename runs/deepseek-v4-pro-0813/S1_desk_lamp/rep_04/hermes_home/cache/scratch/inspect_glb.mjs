import { readFileSync } from "node:fs";

const path = "/Users/socslab/Documents/metric/web3d-benchmark/runs/deepseek-v4-pro-0813/S1_desk_lamp/rep_04/workspace/public/assets/desk_lamp_ref.glb";
const data = readFileSync(path);
const magic = data.readUInt32LE(0);
const length = data.readUInt32LE(8);
console.log("magic", magic.toString(16), "length", length);

let offset = 12;
const chunks = [];
while (offset < data.length) {
  const clen = data.readUInt32LE(offset);
  const ctype = data.readUInt32LE(offset + 4);
  const cdata = data.subarray(offset + 8, offset + 8 + clen);
  chunks.push([ctype, cdata]);
  offset += 8 + clen;
}

console.log("chunk types", chunks.map((c) => "0x" + c[0].toString(16)));

for (const [ctype, cdata] of chunks) {
  if (ctype === 0x4e4f534a) {
    const gltf = JSON.parse(cdata.toString("utf8"));
    const nodes = gltf.nodes || [];
    console.log("num nodes", nodes.length);
    for (const n of nodes) {
      console.log(JSON.stringify(n.name));
    }
  }
}
