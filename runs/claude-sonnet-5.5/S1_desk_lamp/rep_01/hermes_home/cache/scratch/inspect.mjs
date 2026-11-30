import fs from 'fs';
const d = fs.readFileSync('public/assets/desk_lamp_ref.glb');
const l = d.readUInt32LE(12);
const j = JSON.parse(d.slice(20, 20 + l).toString());
console.log(JSON.stringify(j.nodes.map((n, i) => [i, n.name, n.mesh, n.children, n.translation])));
console.log(JSON.stringify(j.materials));
console.log(JSON.stringify(j.accessors.filter(a => a.type === 'VEC3' && a.max).map(a => [a.min, a.max])));
