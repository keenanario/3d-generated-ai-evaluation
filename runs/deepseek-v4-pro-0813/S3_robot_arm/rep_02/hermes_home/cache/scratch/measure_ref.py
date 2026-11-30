import bpy, sys, math

# Import the reference GLB and measure bounding box + tri count
bpy.ops.wm.read_factory_settings(use_empty=True)

glb = sys.argv[-1]
bpy.ops.import_scene.gltf(filepath=glb)

# Collect mesh bounds in world space
mins = [1e9, 1e9, 1e9]
maxs = [-1e9, -1e9, -1e9]
tris = 0

def update_bounds(obj):
    global tris
    for corner in obj.bound_box:
        w = obj.matrix_world @ __import__('mathutils').Vector(corner)
        for i in range(3):
            mins[i] = min(mins[i], w[i])
            maxs[i] = max(maxs[i], w[i])

for obj in bpy.data.objects:
    print('obj', obj.name, 'type', obj.type)
    if obj.type == 'MESH':
        tris += len(obj.data.polygons)
        update_bounds(obj)

print('BOUNDS min', [round(v,5) for v in mins])
print('BOUNDS max', [round(v,5) for v in maxs])
print('SIZE', [round(maxs[i]-mins[i],5) for i in range(3)])
print('TOTAL TRIS', tris)
