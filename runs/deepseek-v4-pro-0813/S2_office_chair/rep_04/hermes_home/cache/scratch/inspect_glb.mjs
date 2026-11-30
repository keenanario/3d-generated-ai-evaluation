import fs from 'fs';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';

const data = fs.readFileSync('/Users/socslab/Documents/metric/web3d-benchmark/runs/deepseek-v4-pro-0813/S2_office_chair/rep_04/workspace/public/assets/office_chair_ref.glb');
const arrayBuffer = data.buffer.slice(data.byteOffset, data.byteOffset + data.byteLength);
const loader = new GLTFLoader();
loader.parse(arrayBuffer, '', (gltf) => {
  console.log('scene node names:');
  const box = { min: [Infinity,Infinity,Infinity], max: [-Infinity,-Infinity,-Infinity] };
  gltf.scene.traverse((o) => {
    console.log('  ', o.type, o.name || '(unnamed)');
    if (o.isMesh && o.geometry) {
      o.geometry.computeBoundingBox();
      const b = o.geometry.boundingBox;
      if (b) {
        box.min[0]=Math.min(box.min[0],b.min.x); box.min[1]=Math.min(box.min[1],b.min.y); box.min[2]=Math.min(box.min[2],b.min.z);
        box.max[0]=Math.max(box.max[0],b.max.x); box.max[1]=Math.max(box.max[1],b.max.y); box.max[2]=Math.max(box.max[2],b.max.z);
      }
    }
  });
  console.log('bbox min', box.min, 'max', box.max);
});
