import json
import struct

with open('/Users/socslab/Documents/metric/web3d-benchmark/runs/gemini-3.8-flash/S1_desk_lamp/rep_05/workspace/public/assets/desk_lamp_ref.glb', 'rb') as f:
    magic, version, length = struct.unpack('<4sII', f.read(12))
    chunk_len, chunk_type = struct.unpack('<I4s', f.read(8))
    json_data = json.loads(f.read(chunk_len))
    
print("Nodes:")
for i, node in enumerate(json_data.get('nodes', [])):
    print(i, node)
print("Scenes:")
for i, sc in enumerate(json_data.get('scenes', [])):
    print(i, sc)
