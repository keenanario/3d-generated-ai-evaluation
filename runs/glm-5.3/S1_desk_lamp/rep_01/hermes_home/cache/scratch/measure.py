import bpy, sys
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="public/assets/desk_lamp_generated.glb")
import bmesh
minv = [1e9]*3; maxv = [-1e9]*3
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    for v in o.data.vertices:
        w = o.matrix_world @ v.co
        for i in range(3):
            minv[i] = min(minv[i], w[i]); maxv[i] = max(maxv[i], w[i])
print("BOUNDS min", minv, "max", maxv)
print("SIZE X=%.4f Y=%.4f Z=%.4f" % (maxv[0]-minv[0], maxv[1]-minv[1], maxv[2]-minv[2]))
