import json, struct, sys

data = open('public/assets/office_chair_ref.glb','rb').read()
l1 = struct.unpack('<I', data[12:16])[0]
j = json.loads(data[20:20+l1])
print(json.dumps(j, indent=1))