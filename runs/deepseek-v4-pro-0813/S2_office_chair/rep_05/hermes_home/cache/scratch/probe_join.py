import bpy
from mathutils import Vector

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
for m in list(bpy.data.meshes):
    bpy.data.meshes.remove(m)

def cyl(p1, p2, r=0.016, n=16):
    p1 = Vector(p1); p2 = Vector(p2)
    v = p2 - p1
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=v.length, vertices=n, location=(p1+p2)*0.5)
    o = bpy.context.active_object
    if v.length > 1e-9:
        q = Vector((0,0,1)).rotation_difference(v.normalized())
        o.rotation_euler = q.to_euler()
    return o

def sphere(c, r=0.018):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=c, segments=16, ring_count=8)
    return bpy.context.active_object

print("=== join #1: two cylinders only ===")
a = cyl((0,0,0), (1,0,0))
b = cyl((1,0,0), (1,1,0))
bpy.ops.object.select_all(action="DESELECT")
a.select_set(True); b.select_set(True)
bpy.context.view_layer.objects.active = a
bpy.ops.object.join()
print("after join1:", bpy.context.active_object.name, bpy.context.active_object.type)

print("=== join #2: cylinder + sphere ===")
c = cyl((0,0,0), (1,0,0))
d = sphere((1,0,0))
e = cyl((1,0,0), (1,1,0))
bpy.ops.object.select_all(action="DESELECT")
c.select_set(True); d.select_set(True); e.select_set(True)
bpy.context.view_layer.objects.active = c
bpy.ops.object.join()
print("after join2:", bpy.context.active_object.name, bpy.context.active_object.type)

print("=== transform_apply ===")
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
print("applied ok")

print("=== origin_set ===")
bpy.context.scene.cursor.location = (0.5, 0, 0)
bpy.ops.object.origin_set(type="ORIGIN_CURSOR", center="MEDIAN")
print("origin ok", tuple(bpy.context.active_object.location))

print("=== normals_make_consistent ===")
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.object.mode_set(mode="OBJECT")
print("normals ok")

print("=== shade_smooth_by_angle ===")
try:
    bpy.ops.object.shade_smooth_by_angle(angle=0.7)
    print("shade_smooth_by_angle ok")
except Exception as ex:
    print("shade_smooth_by_angle FAILED", ex)
    bpy.ops.object.shade_smooth()
    print("fell back to shade_smooth")

print("DONE")