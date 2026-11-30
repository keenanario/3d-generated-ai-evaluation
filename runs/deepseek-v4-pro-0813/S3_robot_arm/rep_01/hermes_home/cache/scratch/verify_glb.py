import bpy
import sys
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)

path = sys.argv[-1]
bpy.ops.import_scene.gltf(filepath=path)

# world-space bounds over all mesh objects (imported scene is Z-up again)
mins = Vector((1e9, 1e9, 1e9))
maxs = Vector((-1e9, -1e9, -1e9))
for obj in bpy.data.objects:
    if obj.type != "MESH":
        continue
    for v in obj.data.vertices:
        w = obj.matrix_world @ v.co
        mins.x = min(mins.x, w.x)
        mins.y = min(mins.y, w.y)
        mins.z = min(mins.z, w.z)
        maxs.x = max(maxs.x, w.x)
        maxs.y = max(maxs.y, w.y)
        maxs.z = max(maxs.z, w.z)

print("BOUNDS_MIN = %.4f %.4f %.4f" % (mins.x, mins.y, mins.z))
print("BOUNDS_MAX = %.4f %.4f %.4f" % (maxs.x, maxs.y, maxs.z))
print("SIZE       = %.4f %.4f %.4f" % (maxs.x - mins.x, maxs.y - mins.y, maxs.z - mins.z))

# node hierarchy
for obj in bpy.data.objects:
    parent = obj.parent.name if obj.parent else "-"
    print("NODE %-22s parent=%-16s type=%s" % (obj.name, parent, obj.type))
