import bpy
import math
import os
from mathutils import Vector, Euler

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_PATH = os.path.join(SCRIPT_DIR, "office_chair_ref.glb")


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def hex_to_linear_rgba(hex_str: str):
    hex_str = hex_str.lstrip("#")
    r, g, b = [int(hex_str[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]

    def srgb_to_linear(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return (srgb_to_linear(r), srgb_to_linear(g), srgb_to_linear(b), 1.0)


def create_pbr_material(name, hex_color, metallic=0.0, roughness=0.5):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = hex_to_linear_rgba(hex_color)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


def join_objects(objs, new_name: str):
    """Gabungkan beberapa sub-mesh menjadi satu objek bernilai tunggal untuk kontrak Three.js."""
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objs:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    joined = bpy.context.active_object
    joined.name = new_name
    return joined


def finalize_mesh(obj, mat, parent_root):
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    bpy.ops.object.shade_smooth()
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    obj.parent = parent_root


def create_cylinder_between(p1: Vector, p2: Vector, radius: float, segments=24):
    vec = p2 - p1
    mid = (p1 + p2) / 2.0
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=segments, radius=radius, depth=vec.length, location=mid
    )
    obj = bpy.context.active_object
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = vec.to_track_quat("Z", "Y")
    return obj


def create_beveled_box(size_xyz, location, rotation_euler=(0, 0, 0), bevel_width=0.015, segments=3):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location)
    obj = bpy.context.active_object
    obj.scale = size_xyz
    obj.rotation_euler = Euler(rotation_euler, "XYZ")
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bevel = obj.modifiers.new(name="Bevel", type="BEVEL")
    bevel.width = bevel_width
    bevel.segments = segments
    bpy.ops.object.modifier_apply(modifier="Bevel")
    return obj


def build_office_chair():
    clear_scene()

    root = bpy.data.objects.new("OfficeChairRoot", None)
    bpy.context.collection.objects.link(root)

    # Material PBR
    mat_fabric = create_pbr_material("MatChairFabric", "#2B2D42", metallic=0.0, roughness=0.85)
    mat_plastic = create_pbr_material("MatDarkPlastic", "#1F2229", metallic=0.1, roughness=0.5)
    mat_chrome = create_pbr_material("MatChrome", "#C8CDD5", metallic=0.9, roughness=0.2)

    # ---------------------------------------------------------
    # 1. chair_base (5-star base + 5 roda caster menapak di Z=0)
    # ---------------------------------------------------------
    base_parts = []
    hub_center = Vector((0.0, 0.0, 0.095))
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.042, depth=0.055, location=hub_center)
    base_parts.append(bpy.context.active_object)

    caster_radius = 0.025
    leg_reach = 0.29
    for i in range(5):
        angle = math.radians(i * 72.0 - 90.0)  # satu kaki mengarah lurus ke -Y
        dir_xy = Vector((math.cos(angle), math.sin(angle), 0.0))

        # Kaki miring dari hub ke atas roda
        p_leg_start = hub_center + dir_xy * 0.025
        p_leg_end = dir_xy * leg_reach + Vector((0.0, 0.0, 0.062))
        leg = create_cylinder_between(p_leg_start, p_leg_end, radius=0.016, segments=20)
        base_parts.append(leg)

        # Stem penyambung roda
        p_caster_top = dir_xy * leg_reach + Vector((0.0, 0.0, 0.055))
        p_caster_center = dir_xy * leg_reach + Vector((0.0, 0.0, caster_radius))
        stem = create_cylinder_between(p_leg_end, p_caster_center, radius=0.008, segments=12)
        base_parts.append(stem)

        # Roda caster (menapak pas di Z = 0.0)
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=24, radius=caster_radius, depth=0.028, location=p_caster_center
        )
        wheel = bpy.context.active_object
        wheel.rotation_euler = Euler((0.0, math.radians(90.0), angle), "XYZ")
        base_parts.append(wheel)

    chair_base = join_objects(base_parts, "chair_base")
    finalize_mesh(chair_base, mat_plastic, root)

    # ---------------------------------------------------------
    # 2. chair_cylinder (Tabung hidrolik gas-lift)
    # ---------------------------------------------------------
    cyl_parts = []
    # Tabung luar bawah
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.026, depth=0.22, location=(0.0, 0.0, 0.20))
    cyl_parts.append(bpy.context.active_object)
    # Piston atas
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.017, depth=0.14, location=(0.0, 0.0, 0.36))
    cyl_parts.append(bpy.context.active_object)
    # Mekanisme pengikat di bawah dudukan
    mech = create_beveled_box((0.18, 0.20, 0.04), (0.0, 0.01, 0.42), bevel_width=0.005, segments=2)
    cyl_parts.append(mech)

    chair_cylinder = join_objects(cyl_parts, "chair_cylinder")
    finalize_mesh(chair_cylinder, mat_chrome, root)

    # ---------------------------------------------------------
    # 3. chair_seat (Dudukan utama, Z center = 0.465m)
    # ---------------------------------------------------------
    chair_seat = create_beveled_box(
        size_xyz=(0.48, 0.46, 0.065),
        location=(0.0, -0.01, 0.465),
        bevel_width=0.02,
        segments=4,
    )
    chair_seat.name = "chair_seat"
    finalize_mesh(chair_seat, mat_fabric, root)

    # ---------------------------------------------------------
    # 4. chair_backrest (Sandaran + tulang penyangga ke bawah kursi)
    # ---------------------------------------------------------
    back_parts = []
    # Spine penyambung dari mekanisme bawah kursi ke belakang sandaran
    spine_h = create_cylinder_between(Vector((0.0, 0.08, 0.42)), Vector((0.0, 0.255, 0.44)), radius=0.018)
    spine_v = create_cylinder_between(Vector((0.0, 0.255, 0.44)), Vector((0.0, 0.275, 0.72)), radius=0.018)
    back_parts.extend([spine_h, spine_v])

    # Panel sandaran (miring sedikit ke belakang +Y sebesar -8 derajat di sumbu X)
    back_pad = create_beveled_box(
        size_xyz=(0.44, 0.055, 0.48),
        location=(0.0, 0.245, 0.77),
        rotation_euler=(-math.radians(8.0), 0.0, 0.0),
        bevel_width=0.018,
        segments=4,
    )
    back_parts.append(back_pad)

    chair_backrest = join_objects(back_parts, "chair_backrest")
    finalize_mesh(chair_backrest, mat_fabric, root)

    # ---------------------------------------------------------
    # 5 & 6. chair_armrest_left (-X) & chair_armrest_right (+X)
    # ---------------------------------------------------------
    for side_name, sign in [("chair_armrest_left", -1.0), ("chair_armrest_right", 1.0)]:
        arm_parts = []
        p_under = Vector((sign * 0.20, 0.0, 0.435))
        p_elbow = Vector((sign * 0.285, 0.0, 0.435))
        p_top = Vector((sign * 0.285, 0.0, 0.655))

        arm_parts.append(create_cylinder_between(p_under, p_elbow, radius=0.014, segments=16))
        arm_parts.append(create_cylinder_between(p_elbow, p_top, radius=0.014, segments=16))

        pad = create_beveled_box(
            size_xyz=(0.065, 0.26, 0.025),
            location=(sign * 0.285, -0.02, 0.665),
            bevel_width=0.008,
            segments=3,
        )
        arm_parts.append(pad)

        arm_obj = join_objects(arm_parts, side_name)
        finalize_mesh(arm_obj, mat_plastic, root)

    # Ekspor ke GLB
    bpy.ops.export_scene.gltf(
        filepath=OUTPUT_PATH,
        export_format="GLB",
        export_yup=True,
        export_apply=True,
        export_materials="EXPORT",
    )
    print(f"[OK] S2 Office Chair Reference GLB exported to: {OUTPUT_PATH}")


if __name__ == "__main__":
    build_office_chair()