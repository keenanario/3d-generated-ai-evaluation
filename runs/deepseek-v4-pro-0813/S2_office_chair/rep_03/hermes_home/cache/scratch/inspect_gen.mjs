import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { readFileSync } from 'node:fs'

const loader = new GLTFLoader()
const buf = readFileSync('/Users/socslab/Documents/metric/web3d-benchmark/runs/deepseek-v4-pro-0813/S2_office_chair/rep_03/workspace/public/assets/office_chair_generated.glb')
const arrayBuffer = buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.byteLength)

loader.parse(arrayBuffer, '', (gltf) => {
  const names = []
  gltf.scene.traverse((obj) => {
    names.push(`${obj.isMesh ? 'Mesh' : obj.type} ${JSON.stringify(obj.name)}`)
    // report material base colors
  })
  console.log(names.join('\n'))
}, (err) => { console.error('ERR', err) })
