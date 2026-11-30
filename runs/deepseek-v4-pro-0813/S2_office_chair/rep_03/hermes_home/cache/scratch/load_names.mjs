import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { Cache } from 'three'
import { readFileSync } from 'node:fs'

const loader = new GLTFLoader()
loader.setCrossOrigin('anonymous')
// load from a data/arraybuffer path: use parse
const buf = readFileSync('/Users/socslab/Documents/metric/web3d-benchmark/runs/deepseek-v4-pro-0813/S2_office_chair/rep_03/workspace/public/assets/office_chair_ref.glb')
const arrayBuffer = buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.byteLength)

loader.parse(arrayBuffer, '', (gltf) => {
  gltf.scene.traverse((obj) => {
    const t = obj.isMesh ? 'Mesh' : obj.isGroup ? 'Group' : obj.type
    console.log(t, JSON.stringify(obj.name))
  })
}, (err) => { console.error('ERR', err) })