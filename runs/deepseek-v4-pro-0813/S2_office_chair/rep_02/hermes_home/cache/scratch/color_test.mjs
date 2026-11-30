import * as THREE from '/Users/socslab/Documents/metric/web3d-benchmark/runs/deepseek-v4-pro-0813/S2_office_chair/rep_02/workspace/node_modules/three/build/three.module.js';

const c = new THREE.Color();
console.log('ColorManagement.enabled =', THREE.ColorManagement.enabled);

c.set('#2b2d42');
console.log('after set #2b2d42 -> getHexString():', c.getHexString());
console.log('r,g,b (linear):', c.r, c.g, c.b);

const c2 = new THREE.Color();
c2.set('#c1121f');
console.log('crimson getHexString():', c2.getHexString());

const c3 = new THREE.Color();
c3.set('#4f772d');
console.log('sage getHexString():', c3.getHexString());