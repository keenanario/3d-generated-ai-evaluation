import bpy, json, struct, os

print("=== test export apply behavior ===")
bpy.ops.wm.read_factory_settings(use_empty=True)

def cube(name, loc):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object
    o.name = name
    return o

c1 = cube("CubeA", (1.0, 2.0, 3.0))
c1.rotation_euler = (0.3, 0.2, 0.1)
c1.scale = (1.5, 1.0, 0.75)

out_false = "/tmp/probe_apply_false.glb"
out_true = "/tmp/probe_apply_true.glb"
bpy.ops.export_scene.gltf(filepath=out_false, export_format='GLB', export_yup=True, export_apply=False, export_materials='EXPORT')
bpy.ops.export_scene.gltf(filepath=out_true, export_format='GLB', export_yup=True, export_apply=True, export_materials='EXPORT')

def inspect(path):
    with open(path, "rb") as f:
        data = f.read()
    json_len, json_type = struct.unpack_from("<II", data, 12)
    gltf = json.loads(data[20:20+json_len])
    print("---", os.path.basename(path), "---")
    for i, n in enumerate(gltf.get("nodes", [])):
        print(i, repr(n.get("name")), "t", n.get("translation"), "r", n.get("rotation"), "s", n.get("scale"), "mesh", n.get("mesh"))
    for i, m in enumerate(gltf.get("meshes", [])):
        prim = m["primitives"][0]
        pos_acc = gltf["accessors"][prim["attributes"]["POSITION"]]
        mn = pos_acc.get("min"); mx = pos_acc.get("max")
        print("  mesh", i, "pos min", mn, "max", mx, "count", pos_acc.get("count"))

inspect(out_false)
inspect(out_true)
print("DONE")