import bpy, bmesh, math
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add(size=1.0, location=Vector((0,0,0.18)))
obj = bpy.context.active_object
half = Vector((0.022, 0.09, 0.08)) * 0.5
bm = bmesh.new(); bm.from_mesh(obj.data)
for vert in bm.verts:
    vert.co = Vector((vert.co.x*half.x, vert.co.y*half.y, vert.co.z*half.z))
print("after scale bbox:", [tuple(round(c,4) for c in v) for v in (obj.bound_box[0], obj.bound_box[6])])
amount = 0.012/math.sqrt(2)
bmesh.ops.bevel(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], offset=amount, segments=1, profile=0.5, affect='EDGES', clamp_overlap=False)
bm.to_mesh(obj.data); bm.free()
print("after bevel bbox:", [tuple(round(c,4) for c in v) for v in (obj.bound_box[0], obj.bound_box[6])])
