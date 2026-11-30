import fs from 'fs';
const b = fs.readFileSync('public/assets/office_chair_ref.glb');
const jsonLen = b.readUInt32LE(12);
const j = JSON.parse(b.slice(20, 20 + jsonLen).toString());
console.log('nodes:', JSON.stringify((j.nodes || []).map(n => n.name || '(unnamed)')));
console.log('meshes:', JSON.stringify((j.meshes || []).map(m => m.name)));
console.log('materials:', JSON.stringify((j.materials || []).map(m => ({ name: m.name, base: m.pbrMetallicRoughness?.baseColorFactor }))));
console.log('scenes:', JSON.stringify(j.scenes));
