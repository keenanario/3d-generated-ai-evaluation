import bpy, mathutils
from math import sin, cos, radians

def sphere(name, radius, center, seg=32, rings=24):
    bpy.ops.mesh.primitive_uv_sphere_add(location=(0, 0, 0), radius=radius, segments=seg, ring_count=rings)
    obj = bpy.context.active_object
    obj.name = name
    obj.location = center
    print("created", name, "loc", tuple(obj.location))
    return obj

a = sphere("a", 0.025, (0, 1, 2))
bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.085, radius2=0.035, depth=0.11, location=(0, 0, 0))
cone = bpy.context.active_object
cone.name = "cone"
cone.rotation_euler = (0.3, 0.2, 0)
print("after cone: a loc", tuple(a.location), "active", bpy.context.active_object.name)

bpy.ops.object.select_all(action="DESELECT")
objs = [a, cone]
for o in objs:
    o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
for o in objs:
    print("post-apply", o.name, tuple(o.location), "minz", min(v.co.z for v in o.data.vertices))
