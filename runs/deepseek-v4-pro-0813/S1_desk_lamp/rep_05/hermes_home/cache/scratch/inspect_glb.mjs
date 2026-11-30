import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { readFileSync } from 'node:fs';

const buf = readFileSync('/Users/socslab/Documents/metric/web3d-benchmark/runs/deepseek-v4-pro-0813/S1_desk_lamp/rep_05/workspace/public/assets/desk_lamp_ref.glb');
const arrayBuf = buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.byteLength);

const loader = new GLTFLoader();
loader.parse(arrayBuf, '', (gltf) => {
  const scene = gltf.scene;
  const box = new THREE.Box3().setFromObject(scene);
  const size = new THREE.Vector3();
  const center = new THREE.Vector3();
  box.getSize(size);
  box.getCenter(center);
  console.log('SIZE', size.x.toFixed(4), size.y.toFixed(4), size.z.toFixed(4));
  console.log('CENTER', center.x.toFixed(4), center.y.toFixed(4), center.z.toFixed(4));

  const names = [];
  scene.traverse((o) => {
    if (o.name) names.push({ name: o.name, type: o.type, isMesh: !!o.isMesh });
  });
  console.log('NODES', JSON.stringify(names));

  const mats = new Set();
  scene.traverse((o) => {
    if (o.isMesh) {
      const m = Array.isArray(o.material) ? o.material : [o.material];
      m.forEach((mm) => {
        if (mm) mats.add(JSON.stringify({ name: mm.name, type: mm.type, color: mm.color ? '#' + mm.color.getHexString() : null }));
      });
    }
  });
  console.log('MATS', [...mats].join('\n'));
}, (e) => { console.error('ERR', e.message || e); process.exit(1); });
