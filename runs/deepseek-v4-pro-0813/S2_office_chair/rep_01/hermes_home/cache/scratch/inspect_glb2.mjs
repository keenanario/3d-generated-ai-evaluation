import fs from 'fs';
import * as THREE from 'three';
import { GLTFLoader } from 'three-stdlib';

const loader = new GLTFLoader();
const buf = fs.readFileSync('public/assets/office_chair_ref.glb');
const arr = buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.byteLength);

loader.parse(arr, '', (gltf) => {
  const names = [];
  gltf.scene.traverse((o) => {
    if (o.name) names.push(o.name);
    if (o.isMesh) {
      const world = new THREE.Vector3();
      o.getWorldPosition(world);
      console.log('MESH', JSON.stringify(o.name), 'local', o.position.toArray(), 'world', world.toArray());
    }
  });
  console.log('ALL NODES:', names.join(' | '));
});