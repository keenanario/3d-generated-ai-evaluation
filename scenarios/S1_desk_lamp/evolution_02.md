# Evolution 02 — Procedural 3D Asset Generation & Integration (S1: Desk Lamp)

## Objective
Replace `public/assets/desk_lamp_ref.glb` with a procedurally generated 3D Desk Lamp created via the Blender Python API (`bpy`). Blender CLI (`blender`) and Khronos glTF Validator (`gltf-validator`) are available in the terminal.

## Deliverables
1. **Generator Script:** `scripts/generate_desk_lamp.py` (runnable via `blender --background --python scripts/generate_desk_lamp.py`).
2. **Generated Asset:** `public/assets/desk_lamp_generated.glb`.
3. **Web Integration:** Update the web app to load `public/assets/desk_lamp_generated.glb` by default while preserving all V0 and V1 features.

## Coordinate System & Global Constraints
- **Units:** Metric (1 Blender unit = 1 meter).
- **Origin & Grounding:** Bottom center of `lamp_base` rests at `(0, 0, 0)` in Blender (`Y=0` in glTF).
- **Canonical Orientation:** Front of the lamp faces `-Y` in Blender (`+Z` forward in Three.js).
- **Target Bounding Box:** Width (X) `0.18 m ± 0.02 m`, Depth (Y) `0.24–0.30 m`, Height (Z) `0.42 m ± 0.03 m`.
- **Mesh Hygiene:** Apply rotation/scale transforms, recalculate outward normals, total triangle count `< 15,000`.

## Component & Mesh Naming Contract
All parts must be physically connected (no floating parts), parented under `DeskLampRoot`, and named **exactly** as specified below:

| Node Name | Geometry & Dimensions (Blender Z-up) | Placement & Connectivity | Default PBR Material |
| :--- | :--- | :--- | :--- |
| `lamp_base` | Cylinder with top bevel. R=`0.09 m`, H=`0.025 m`, Bevel=`0.005 m`. | Centered at `(0, 0, 0.0125)`, bottom at `Z=0`. | `#2B2D42`, Metallic `0.2`, Roughness `0.6` |
| `lamp_stem_lower` | Cylinder rod. R=`0.009 m`, L=`0.22 m`. | Anchored at `(0, 0.04, 0.022)`, angled backward (`+Y`) by `15°` from `+Z`. | `#B0B5BD`, Metallic `0.85`, Roughness `0.3` |
| `lamp_joint` | UV sphere hinge. R=`0.016 m`. | Positioned at the top endpoint of `lamp_stem_lower`. | `#B0B5BD`, Metallic `0.85`, Roughness `0.3` |
| `lamp_stem_upper` | Cylinder rod. R=`0.008 m`, L=`0.20 m`. | Starts at `lamp_joint`, extends forward/upward at `45°` toward `-Y`. | `#B0B5BD`, Metallic `0.85`, Roughness `0.3` |
| `lamp_shade` | Hollow truncated cone (frustum). Top R=`0.035 m`, Bottom R=`0.085 m`, H=`0.11 m`, Wall thickness=`0.003 m`. | Attached to front tip of `lamp_stem_upper`, tilted downward `30°` toward `-Y`. | `#2B2D42`, Metallic `0.2`, Roughness `0.6` |
| `lamp_bulb` | Smooth UV sphere. R=`0.025 m`. | Centered inside `lamp_shade`, recessed `0.03 m` from bottom rim. | Emissive `#FFF4E0`, Emission `2.5`, Roughness `0.1` |

## Export & Verification
1. Export via `bpy.ops.export_scene.gltf` with `export_format='GLB'`, `export_yup=True`, `export_apply=True`, `export_materials='EXPORT'`.
2. Run `gltf-validator public/assets/desk_lamp_generated.glb` and ensure **0 errors**.
3. Run `npm run build` and ensure exit code 0.