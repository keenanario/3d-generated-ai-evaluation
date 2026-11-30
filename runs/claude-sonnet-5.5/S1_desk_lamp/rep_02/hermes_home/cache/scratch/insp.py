import json,struct
d=open('public/assets/desk_lamp_ref.glb','rb').read()
l=struct.unpack('<I',d[12:16])[0]
j=json.loads(d[20:20+l])
for n in j['nodes']:print(n)
for m in j['materials']:print(m)
for a in j['accessors']:
  if 'max' in a and a['type']=='VEC3':print(a['min'],a['max'])
