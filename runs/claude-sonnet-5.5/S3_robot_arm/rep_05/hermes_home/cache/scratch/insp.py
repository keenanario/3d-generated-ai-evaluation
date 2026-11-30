import json,struct
d=open('public/assets/robot_arm_ref.glb','rb').read()
l=struct.unpack('<I',d[12:16])[0]
j=json.loads(d[20:20+l])
for i,n in enumerate(j['nodes']):print(i,n)
for a in j['accessors']:
  if 'min' in a and a['type']=='VEC3':print(a['min'],a['max'])
print(j['materials'])
