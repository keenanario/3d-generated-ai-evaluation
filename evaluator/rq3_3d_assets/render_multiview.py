import bpy
import sys
import os
import math
import argparse
from mathutils import Vector

# 8 sudut kamera kanonik: (nama_view, azimuth_deg, elevation_deg)
# Azimuth 0° = menghadap dari depan (-Y) melihat ke +Y
VIEWS = [
    ("00_front", 0, 15),
    ("01_front_right", 45, 30),
    ("02_right", 90, 15),
    ("03_back_right", 135, 30),
    ("04_back", 180, 15),
    ("05_back_left", 225, 30),
    ("06_left", 270, 15),
    ("07_front_left", 315, 30),
]


def parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = []
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="Path ke file .glb")
    parser.add_argument("--output", required=True, help="Folder output PNG")
    parser.add_argument("--radius", type=float, default=1.0, help="Jarak kamera ke target (meter)")
    parser.add_argument("--target_z", type=float, default=0.25, help="Ketinggian titik pandang Z (meter)")
    parser.add_argument("--res", type=int, default=512, help="Resolusi persegi (default 512x512)")
    return parser.parse_args(argv)


def hex_to_linear(hex_str):
    hex_str = hex_str.lstrip("#")
    r, g, b = [int(hex_str[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]

    def s2l(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return (s2l(r), s2l(g), s2l(b), 1.0)


def setup_render_engine(res: int):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 32
    scene.cycles.use_denoising = True
    scene.render.resolution_x = res
    scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    # Gunakan Standard agar warna latar #E5E7EB akurat dan tidak terdistorsi tone-mapping
    scene.view_settings.view_transform = "Standard"

    # Aktifkan Apple Metal GPU di Mac Mini M4 (fallback otomatis ke CPU jika gagal)
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = True
        scene.cycles.device = "GPU"
    except Exception:
        scene.cycles.device = "CPU"


def setup_studio_world_and_lights(radius: float, target_z: float):
    scene = bpy.context.scene
    world = bpy.data.worlds.new("StudioWorld")
    scene.world = world
    world.use_nodes = True
    nodes = world.node_tree.nodes
    links = world.node_tree.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputWorld")
    mix = nodes.new("ShaderNodeMixShader")
    lp = nodes.new("ShaderNodeLightPath")

    # Ambient lighting netral untuk objek
    bg_light = nodes.new("ShaderNodeBackground")
    bg_light.inputs["Color"].default_value = (0.45, 0.45, 0.45, 1.0)
    bg_light.inputs["Strength"].default_value = 0.8

    # Latar kamera tepat #E5E7EB
    bg_cam = nodes.new("ShaderNodeBackground")
    bg_cam.inputs["Color"].default_value = hex_to_linear("#E5E7EB")
    bg_cam.inputs["Strength"].default_value = 1.0

    links.new(lp.outputs["Is Camera Ray"], mix.inputs["Fac"])
    links.new(bg_light.outputs["Background"], mix.inputs[1])
    links.new(bg_cam.outputs["Background"], mix.inputs[2])
    links.new(mix.outputs["Shader"], out.inputs["Surface"])

    # 3-Point Studio Area Lights (diskalakan mengikuti radius skenario)
    target = Vector((0.0, 0.0, target_z))
    light_specs = [
        ("KeyLight", Vector((radius * 1.4, -radius * 1.6, target_z + radius * 1.5)), 80.0 * (radius**2)),
        ("FillLight", Vector((-radius * 1.6, -radius * 1.0, target_z + radius * 0.8)), 35.0 * (radius**2)),
        ("RimLight", Vector((0.0, radius * 1.8, target_z + radius * 1.2)), 45.0 * (radius**2)),
    ]
    for name, pos, energy in light_specs:
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.energy = energy
        ldata.size = radius * 0.8
        lobj = bpy.data.objects.new(name=name, object_data=ldata)
        bpy.context.collection.objects.link(lobj)
        lobj.location = pos
        direction = target - pos
        lobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def render_views(glb_path: str, out_dir: str, radius: float, target_z: float, res: int):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    os.makedirs(out_dir, exist_ok=True)

    setup_render_engine(res)
    setup_studio_world_and_lights(radius, target_z)

    # Import GLB
    bpy.ops.import_scene.gltf(filepath=glb_path)

    # Buat Kamera
    cam_data = bpy.data.cameras.new("EvalCamera")
    cam_data.lens = 50.0
    cam_obj = bpy.data.objects.new("EvalCamera", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    bpy.context.scene.camera = cam_obj

    target = Vector((0.0, 0.0, target_z))

    for view_name, az_deg, el_deg in VIEWS:
        az = math.radians(az_deg)
        el = math.radians(el_deg)

        # Azimuth 0° berada di -Y (depan kanonik)
        x = radius * math.cos(el) * math.sin(az)
        y = -radius * math.cos(el) * math.cos(az)
        z = target_z + radius * math.sin(el)

        cam_obj.location = Vector((x, y, z))
        direction = target - cam_obj.location
        cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

        bpy.context.scene.render.filepath = os.path.join(out_dir, f"view_{view_name}.png")
        bpy.ops.render.render(write_still=True)

    print(f"[OK] Rendered 8 views to {out_dir}")


if __name__ == "__main__":
    args = parse_args()
    render_views(args.input, args.output, args.radius, args.target_z, args.res)