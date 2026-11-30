import fs from "node:fs";

const path = "/Users/socslab/Documents/metric/web3d-benchmark/runs/deepseek-v4-pro-0813/S3_robot_arm/rep_01/workspace/public/assets/robot_arm_generated.glb";
const d = fs.readFileSync(path);
let off = 12;
while (off < d.length) {
  const clen = d.readUInt32LE(off);
  const ctype = d.toString("ascii", off + 4, off + 8);
  const cdata = d.subarray(off + 8, off + 8 + clen);
  if (ctype === "JSON") {
    const j = JSON.parse(cdata.toString("utf-8"));
    const names = (j.nodes || []).map((n) => n.name).filter(Boolean);
    console.log("meshes:", j.meshes?.length, "nodes:", j.nodes?.length);
    console.log("names:", JSON.stringify(names));
  }
  off += 8 + clen;
}