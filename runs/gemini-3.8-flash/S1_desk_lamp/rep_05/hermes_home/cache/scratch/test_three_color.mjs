import * as THREE from 'three';

const c = new THREE.Color('#2b2d42');
console.log('Hex from #2b2d42:', '#' + c.getHexString());
console.log('c.r, c.g, c.b:', c.r, c.g, c.b);

const c2 = new THREE.Color();
c2.set('#c1121f');
console.log('Hex from #c1121f:', '#' + c2.getHexString());
