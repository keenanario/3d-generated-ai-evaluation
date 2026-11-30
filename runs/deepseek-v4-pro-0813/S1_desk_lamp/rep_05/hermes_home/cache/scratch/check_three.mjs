import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { createRequire } from 'module';
import fs from 'fs';

const path = process.argv[2];
const buf = fs.readFileSync(path);
const arr = new Uint8Array(buf);
const loader = new GLTFLoader();
const url = new URL(THREE.FileLoader.prototype).constructor === undefined
  ? null
  : null;

// Load from array buffer directly via parse
const gltf = await loader.parseAsync(arr.buffer, '');
console.log('scene type:', gltf.scene.type);
const names = [];
gltf.scene.traverse((o) => {
  if (o.isMesh) {
    names.push('MESH:' + o.name);
  } else if (o.isObject3D) {
    names.push('OBJ:' + o.name);
  }
});
console.log(names.join('\n'));
