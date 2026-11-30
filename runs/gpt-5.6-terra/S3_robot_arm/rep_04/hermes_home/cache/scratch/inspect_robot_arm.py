import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="public/assets/robot_arm_generated.glb")
meshes = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
coordinates = [obj.matrix_world @ vertex.co for obj in meshes for vertex in obj.data.vertices]
print("NAMES=" + ",".join(sorted(obj.name for obj in meshes)))
print("PARENTS=" + ",".join(sorted({obj.parent.name if obj.parent else "NONE" for obj in meshes})))
print("BBOX=%.6f,%.6f,%.6f" % (
    max(point.x for point in coordinates) - min(point.x for point in coordinates),
    max(point.y for point in coordinates) - min(point.y for point in coordinates),
    max(point.z for point in coordinates) - min(point.z for point in coordinates),
))
print("MIN=%.6f,%.6f,%.6f" % (
    min(point.x for point in coordinates),
    min(point.y for point in coordinates),
    min(point.z for point in coordinates),
))
print("TRIS=%d" % sum(len(face.vertices) - 2 for obj in meshes for face in obj.data.polygons))
