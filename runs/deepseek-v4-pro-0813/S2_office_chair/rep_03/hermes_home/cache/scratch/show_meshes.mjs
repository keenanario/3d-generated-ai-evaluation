import { readFileSync } from 'node:fs'
const j = JSON.parse(readFileSync('/tmp/glb_scene.json', 'utf8'))
j.meshes.forEach((m, i) => {
  const prims = m.primitives.map((p) => ({ material: p.material, mode: p.mode, attrs: Object.keys(p.attributes || {}) }))
  console.log('mesh', i, JSON.stringify(m.name), 'primitives', JSON.stringify(prims))
})