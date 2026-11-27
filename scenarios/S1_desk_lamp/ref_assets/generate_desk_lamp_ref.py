import bpy
import bmesh
import math
import os
from mathutils import Vector, Euler

# Path output relatif terhadap lokasi skrip
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_PATH = os.path.join(SCRIPT_DIR, "desk_lamp_ref.glb")


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def hex_to_linear_rgba(hex_str: str):
    """Konversi warna hex sRGB ke linear RGBA yang dipakai Blender."""
    hex_str = hex_str.lstrip("#")
    r, g, b = [int(hex_str[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]

    def srgb_to_linear(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return (srgb_to_linear(r), srgb_to_linear(g), srgb_to_linear(b), 1.0)


def create_pbr_material(name, hex_color, metallic=0.0, roughness=0.5, emission_hex=None, emission_strength=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = hex_to_linear_rgba(hex_color)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness

    if emission_hex and emission_strength > 0:
        bsdf.inputs["Emission Color"].default_value = hex_to_linear_rgba(emission_hex)
        bsdf.inputs["Emission Strength"].default_value = emission_strength

    return mat


def finalize_mesh(obj, mat, parent_root):
    obj.data.materials.append(mat)
    # Smooth shading dengan auto-angle (kompatibel Blender 4.x)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.shade_smooth()
    # Pastikan normal menghadap ke luar
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    # Parent ke root
    obj.parent = parent_root


def create_cylinder_between(name, p1: Vector, p2: Vector, radius: float, segments=32):
    vec = p2 - p1
    length = vec.length
    mid = (p1 + p2) / 2.0

    bpy.ops.mesh.primitive_cylinder_add(
        vertices=segments, radius=radius, depth=length, location=mid
    )
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = vec.to_track_quat("Z", "Y")
    return obj


def build_desk_lamp():
    clear_scene()

    # 1. Buat Root Empty
    root = bpy.data.objects.new("DeskLampRoot", None)
    bpy.context.collection.objects.link(root)

    # 2. Siapkan Material PBR
    mat_charcoal = create_pbr_material("MatCharcoal", "#2B2D42", metallic=0.2, roughness=0.6)
    mat_metal = create_pbr_material("MatSatinMetal", "#B0B5BD", metallic=0.85, roughness=0.3)
    mat_bulb = create_pbr_material(
        "MatWarmBulb", "#FFF4E0", metallic=0.0, roughness=0.1,
        emission_hex="#FFF4E0", emission_strength=2.5
    )

    # 3. lamp_base (R=0.09, H=0.025, Bevel=0.005, bottom at Z=0)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=48, radius=0.09, depth=0.025, location=(0.0, 0.0, 0.0125)
    )
    lamp_base = bpy.context.active_object
    lamp_base.name = "lamp_base"
    bevel = lamp_base.modifiers.new(name="Bevel", type="BEVEL")
    bevel.width = 0.005
    bevel.segments = 4
    bpy.ops.object.modifier_apply(modifier="Bevel")
    finalize_mesh(lamp_base, mat_charcoal, root)

    # 4. lamp_stem_lower (R=0.009, L=0.22, start (0, 0.04, 0.025), miring ke belakang +Y 15 deg)
    p_base_anchor = Vector((0.0, 0.04, 0.022))  # sedikit masuk ke base agar tidak melayang
    angle_lower = math.radians(15.0)
    len_lower = 0.22
    p_joint = p_base_anchor + Vector((
        0.0,
        len_lower * math.sin(angle_lower),
        len_lower * math.cos(angle_lower),
    ))
    lamp_stem_lower = create_cylinder_between("lamp_stem_lower", p_base_anchor, p_joint, radius=0.009)
    finalize_mesh(lamp_stem_lower, mat_metal, root)

    # 5. lamp_joint (Sphere R=0.016 di ujung atas stem_lower)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.016, location=p_joint)
    lamp_joint = bpy.context.active_object
    lamp_joint.name = "lamp_joint"
    finalize_mesh(lamp_joint, mat_metal, root)

    # 6. lamp_stem_upper (R=0.008, L=0.20, miring ke depan -Y 45 deg)
    angle_upper = math.radians(45.0)
    len_upper = 0.20
    p_upper_tip = p_joint + Vector((
        0.0,
        -len_upper * math.sin(angle_upper),
        len_upper * math.cos(angle_upper),
    ))
    lamp_stem_upper = create_cylinder_between("lamp_stem_upper", p_joint, p_upper_tip, radius=0.008)
    finalize_mesh(lamp_stem_upper, mat_metal, root)

    # 7. lamp_shade (Hollow frustum: top R=0.035, bottom R=0.085, H=0.11, wall=0.003)
    # Menghadap ke bawah & sedikit ke depan (-Y) dengan rotasi -30 deg pada sumbu X
    shade_h = 0.11
    shade_tilt = Euler((-math.radians(30.0), 0.0, 0.0), "XYZ")
    shade_dir_down = shade_tilt.to_matrix() @ Vector((0.0, 0.0, -1.0))
    p_shade_center = p_upper_tip + shade_dir_down * (shade_h / 2.0)

    bpy.ops.mesh.primitive_cone_add(
        vertices=48, radius1=0.085, radius2=0.035, depth=shade_h, location=p_shade_center
    )
    lamp_shade = bpy.context.active_object
    lamp_shade.name = "lamp_shade"
    lamp_shade.rotation_euler = shade_tilt

    # Hapus face bagian bawah agar berongga (hollow)
    bpy.ops.object.mode_set(mode="EDIT")
    bm = bmesh.from_edit_mesh(lamp_shade.data)
    bm.faces.ensure_lookup_table()
    # Face bawah memiliki normal lokal (0, 0, -1)
    bottom_faces = [f for f in bm.faces if f.normal.z < -0.9]
    bmesh.ops.delete(bm, geom=bottom_faces, context="FACES")
    bmesh.update_edit_mesh(lamp_shade.data)
    bpy.ops.object.mode_set(mode="OBJECT")

    # Tambah ketebalan dinding 0.003m
    solidify = lamp_shade.modifiers.new(name="Solidify", type="SOLIDIFY")
    solidify.thickness = 0.003
    solidify.offset = -1.0
    bpy.ops.object.modifier_apply(modifier="Solidify")
    finalize_mesh(lamp_shade, mat_charcoal, root)

    # 8. lamp_bulb (Sphere R=0.025 di dalam shade, 0.03m dari tepi bawah)
    bulb_offset_from_center = (shade_h / 2.0) - 0.03 - 0.015
    p_bulb = p_shade_center + shade_dir_down * bulb_offset_from_center
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.025, location=p_bulb)
    lamp_bulb = bpy.context.active_object
    lamp_bulb.name = "lamp_bulb"
    finalize_mesh(lamp_bulb, mat_bulb, root)

    # 9. Ekspor ke glTF 2.0 Binary (.glb)
    bpy.ops.export_scene.gltf(
        filepath=OUTPUT_PATH,
        export_format="GLB",
        export_yup=True,
        export_apply=True,
        export_materials="EXPORT",
    )
    print(f"[OK] Reference GLB exported to: {OUTPUT_PATH}")


if __name__ == "__main__":
    build_desk_lamp()