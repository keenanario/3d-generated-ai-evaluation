import { readFileSync, writeFileSync } from 'node:fs'

const buf = readFileSync('/Users/socslab/Documents/metric/web3d-benchmark/runs/deepseek-v4-pro-0813/S2_office_chair/rep_03/workspace/public/assets/office_chair_ref.glb')
const magic = buf.readUInt32LE(0)
const version = buf.readUInt32LE(4)
const length = buf.readUInt32LE(8)
console.log('magic', magic.toString(16), 'version', version, 'length', length)
let off = 12
let jsonChunk = null
while (off < length) {
  const clen = buf.readUInt32LE(off)
  const ctype = buf.readUInt32LE(off + 4)
  const type = ctype === 0x4e4f534a ? 'JSON' : ctype === 0x004e4942 ? 'BIN' : String(ctype)
  if (type === 'JSON') {
    jsonChunk = JSON.parse(buf.toString('utf8', off + 8, off + 8 + clen))
  }
  off += 8 + clen
}
if (!jsonChunk) throw new Error('no JSON chunk')
const json = jsonChunk
writeFileSync('/tmp/glb_scene.json', JSON.stringify(json, null, 2))
console.log('asset', JSON.stringify(json.asset))
console.log('scene', JSON.stringify(json.scenes))
console.log('num nodes', json.nodes ? json.nodes.length : 0)
console.log('num meshes', json.meshes ? json.meshes.length : 0)
console.log('num materials', json.materials ? json.materials.length : 0)

console.log('\n--- NODES (index: name) ---')
if (json.nodes) {
  json.nodes.forEach((n, i) => {
    console.log(i, JSON.stringify(n.name), 'mesh=', n.mesh, 'children=', JSON.stringify(n.children), 'matrix=', n.matrix ? 'has' : 'none', 'translation=', JSON.stringify(n.translation), 'rotation=', JSON.stringify(n.rotation), 'scale=', JSON.stringify(n.scale))
  })
}

console.log('\n--- MATERIALS ---')
if (json.materials) {
  json.materials.forEach((m, i) => {
    console.log(i, JSON.stringify(m))
  })
}