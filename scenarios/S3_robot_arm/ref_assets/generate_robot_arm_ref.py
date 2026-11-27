import bpy
import math
import os
from mathutils import Vector, Euler

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_PATH = os.path.join(SCRIPT_DIR, "robot_arm_ref.glb")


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


def create_link_box_between(p1: Vector, p2: Vector, width_x: float, depth_y: float, bevel_w=0.008):
    """Membuat lengan kotak ber-bevel yang membentang presisi dari p1 ke p2."""
    vec = p2 - p1
    mid = (p1 + p2) / 2.0
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=mid)
    obj = bpy.context.active_object
    obj.scale = (width_x, depth_y, vec.length)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bevel = obj.modifiers.new(name="Bevel", type="BEVEL")
    bevel.width = bevel_w
    bevel.segments = 3
    bpy.ops.object.modifier_apply(modifier="Bevel")
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = vec.to_track_quat("Z", "Y")
    return obj


def create_x_joint_cylinder(center: Vector, radius: float, width: float):
    """Silinder motor sendi sejajar sumbu X."""
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=36, radius=radius, depth=width, location=center
    )
    obj = bpy.context.active_object
    obj.rotation_euler = Euler((0.0, math.radians(90.0), 0.0), "XYZ")
    return obj


def build_robot_arm():
    clear_scene()

    root = bpy.data.objects.new("RobotArmRoot", None)
    bpy.context.collection.objects.link(root)

    # Material PBR
    mat_body = create_pbr_material("MatRobotOrange", "#E85D04", metallic=0.35, roughness=0.35)
    mat_dark = create_pbr_material("MatAnodizedDark", "#2A2D34", metallic=0.75, roughness=0.4)
    mat_steel = create_pbr_material("MatMachinedSteel", "#B8C0CC", metallic=0.9, roughness=0.25)

    # ---------------------------------------------------------
    # 1. robot_base (Pedestal berat + flange menapak di Z=0)
    # ---------------------------------------------------------
    base_parts = []
    # Flange bawah (Z=0 sampai 0.025)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.12, depth=0.025, location=(0.0, 0.0, 0.0125))
    base_parts.append(bpy.context.active_object)
    # Kolom pedestal (Z=0.025 sampai 0.095)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.095, depth=0.07, location=(0.0, 0.0, 0.06))
    base_parts.append(bpy.context.active_object)

    robot_base = join_objects(base_parts, "robot_base")
    finalize_mesh(robot_base, mat_dark, root)

    # ---------------------------------------------------------
    # 2. robot_turret (Waist housing berputar di atas base)
    # ---------------------------------------------------------
    turret_parts = []
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.078, depth=0.075, location=(0.0, 0.0, 0.1325))
    turret_parts.append(bpy.context.active_object)
    # Dua clevis penahan bahu kiri-kanan
    for sign in (-1.0, 1.0):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sign * 0.052, 0.0, 0.18))
        clevis = bpy.context.active_object
        clevis.scale = (0.022, 0.09, 0.08)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        turret_parts.append(clevis)

    robot_turret = join_objects(turret_parts, "robot_turret")
    finalize_mesh(robot_turret, mat_body, root)

    # ---------------------------------------------------------
    # 3. robot_joint_shoulder (Poros sendi bahu di Z=0.195)
    # ---------------------------------------------------------
    p_shoulder = Vector((0.0, 0.0, 0.195))
    robot_joint_shoulder = create_x_joint_cylinder(p_shoulder, radius=0.042, width=0.135)
    robot_joint_shoulder.name = "robot_joint_shoulder"
    finalize_mesh(robot_joint_shoulder, mat_dark, root)

    # ---------------------------------------------------------
    # 4. robot_arm_lower (Lengan bawah, L=0.28m, miring ke belakang +Y 18 deg)
    # ---------------------------------------------------------
    len_lower = 0.28
    angle_lower = math.radians(18.0)  # miring ke belakang (+Y)
    p_elbow = p_shoulder + Vector((
        0.0,
        len_lower * math.sin(angle_lower),
        len_lower * math.cos(angle_lower),
    ))
    robot_arm_lower = create_link_box_between(p_shoulder, p_elbow, width_x=0.068, depth_y=0.068, bevel_w=0.01)
    robot_arm_lower.name = "robot_arm_lower"
    finalize_mesh(robot_arm_lower, mat_body, root)

    # ---------------------------------------------------------
    # 5. robot_joint_elbow (Poros sendi siku di p_elbow)
    # ---------------------------------------------------------
    robot_joint_elbow = create_x_joint_cylinder(p_elbow, radius=0.036, width=0.115)
    robot_joint_elbow.name = "robot_joint_elbow"
    finalize_mesh(robot_joint_elbow, mat_dark, root)

    # ---------------------------------------------------------
    # 6. robot_arm_upper (Lengan atas, L=0.26m, menjulur ke depan -Y 72 deg dari +Z)
    # ---------------------------------------------------------
    len_upper = 0.26
    angle_upper = math.radians(72.0)  # menjulur ke depan (-Y) & sedikit naik (+Z)
    p_wrist = p_elbow + Vector((
        0.0,
        -len_upper * math.sin(angle_upper),
        len_upper * math.cos(angle_upper),
    ))
    robot_arm_upper = create_link_box_between(p_elbow, p_wrist, width_x=0.054, depth_y=0.054, bevel_w=0.008)
    robot_arm_upper.name = "robot_arm_upper"
    finalize_mesh(robot_arm_upper, mat_body, root)

    # ---------------------------------------------------------
    # 7. robot_wrist (Pergelangan + flange gripper menghadap -Y dan sedikit ke bawah)
    # ---------------------------------------------------------
    wrist_parts = []
    # Sendi pergelangan
    wrist_parts.append(create_x_joint_cylinder(p_wrist, radius=0.028, width=0.082))

    # Arah hadap gripper: -Y condong ke bawah 20 derajat
    pitch_grip = math.radians(20.0)
    grip_dir = Vector((0.0, -math.cos(pitch_grip), -math.sin(pitch_grip))).normalized()
    p_palm = p_wrist + grip_dir * 0.055

    # Batang penghubung pergelangan ke palm
    wrist_neck = create_link_box_between(p_wrist, p_palm, width_x=0.036, depth_y=0.036, bevel_w=0.004)
    wrist_parts.append(wrist_neck)

    # Palm bar melintang di sumbu X untuk dudukan kedua jari gripper
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=p_palm)
    palm = bpy.context.active_object
    palm.scale = (0.095, 0.028, 0.028)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    palm.rotation_euler = Euler((-pitch_grip, 0.0, 0.0), "XYZ")
    wrist_parts.append(palm)

    robot_wrist = join_objects(wrist_parts, "robot_wrist")
    finalize_mesh(robot_wrist, mat_dark, root)

    # ---------------------------------------------------------
    # 8 & 9. robot_gripper_left (-X) & robot_gripper_right (+X)
    # ---------------------------------------------------------
    for side_name, sign in [("robot_gripper_left", -1.0), ("robot_gripper_right", 1.0)]:
        jaw_parts = []
        p_jaw_base = p_palm + Vector((sign * 0.036, 0.0, 0.0))
        p_jaw_mid = p_jaw_base + grip_dir * 0.045
        p_jaw_tip = p_jaw_mid + grip_dir * 0.038 + Vector((-sign * 0.014, 0.0, 0.0))

        # Segmen pangkal jari sejajar
        jaw_parts.append(create_link_box_between(p_jaw_base, p_jaw_mid, width_x=0.014, depth_y=0.020, bevel_w=0.002))
        # Segmen ujung jari sedikit menjepit ke dalam
        jaw_parts.append(create_link_box_between(p_jaw_mid, p_jaw_tip, width_x=0.012, depth_y=0.018, bevel_w=0.002))

        jaw_obj = join_objects(jaw_parts, side_name)
        finalize_mesh(jaw_obj, mat_steel, root)

    # Ekspor ke GLB
    bpy.ops.export_scene.gltf(
        filepath=OUTPUT_PATH,
        export_format="GLB",
        export_yup=True,
        export_apply=True,
        export_materials="EXPORT",
    )
    print(f"[OK] S3 Articulated Robot Arm Reference GLB exported to: {OUTPUT_PATH}")


if __name__ == "__main__":
    build_robot_arm()