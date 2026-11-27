# Evolution 02 — Procedural 3D Asset Generation & Integration (S2: Office Chair)

## Objective
Replace `public/assets/office_chair_ref.glb` with a procedurally generated 3D Ergonomic Office Chair created via the Blender Python API (`bpy`). Blender CLI (`blender`) and Khronos glTF Validator (`gltf-validator`) are available in the terminal.

## Deliverables
1. **Generator Script:** `scripts/generate_office_chair.py` (runnable via `blender --background --python scripts/generate_office_chair.py`).
2. **Generated Asset:** `public/assets/office_chair_generated.glb`.
3. **Web Integration:** Update the web app to load `public/assets/office_chair_generated.glb` by default while preserving all V0 and V1 features.

## Coordinate System & Global Constraints
- **Units:** Metric (1 Blender unit = 1 meter).
- **Origin & Grounding:** The bottom of all 5 caster wheels in `chair_base` must rest on the ground plane at `Z = 0` in Blender (`Y = 0` in glTF), centered around `(0, 0)`.
- **Canonical Orientation:** The front of the chair faces `-Y` in Blender (`+Z` forward in Three.js), with the backrest toward `+Y`.
- **Target Bounding Box:** Width (X) `0.64 m ± 0.08 m`, Depth (Y) `0.60 m ± 0.08 m`, Height (Z) `1.01 m ± 0.08 m`.
- **Mesh Hygiene:** Apply rotation/scale transforms, recalculate outward normals, total triangle count `< 25,000`.

## Component & Mesh Naming Contract
All parts must be physically connected (no floating parts), parented under `OfficeChairRoot`, and named **exactly** as specified below (join sub-parts of each logical component into a single named mesh):

| Node Name | Geometry & Dimensions (Blender Z-up) | Placement & Connectivity | Default PBR Material |
| :--- | :--- | :--- | :--- |
| `chair_base` | Central hub cylinder (R=`0.042 m`, H=`0.055 m`) + 5 radial legs (R=`0.016 m`, reach=`0.29 m` at `72°` intervals) + 5 vertical stems + 5 caster wheels (R=`0.025 m`, width=`0.028 m`). | Hub at `(0, 0, 0.095)`; legs slope down to `Z=0.062`; wheel centers at `Z=0.025` so bottoms rest at `Z=0`. | `#1F2229`, Metallic `0.1`, Roughness `0.5` |
| `chair_cylinder` | Outer gas-lift tube (R=`0.026 m`, H=`0.22 m`) + inner piston (R=`0.017 m`, H=`0.14 m`) + under-seat mounting block (`0.18 × 0.20 × 0.04 m`). | Outer tube centered at `(0, 0, 0.20)`, piston at `(0, 0, 0.36)`, mounting block at `(0, 0.01, 0.42)`. | `#C8CDD5`, Metallic `0.9`, Roughness `0.2` |
| `chair_seat` | Beveled rectangular cushion (`0.48 × 0.46 × 0.065 m`, bevel=`0.02 m`). | Centered at `(0, -0.01, 0.465)` directly atop the mounting block. | `#2B2D42`, Metallic `0.0`, Roughness `0.85` |
| `chair_backrest` | Rear support spine (R=`0.018 m`) + beveled backrest panel (`0.44 × 0.055 × 0.48 m`, bevel=`0.018 m`). | Spine runs from `(0, 0.08, 0.42)` to `(0, 0.255, 0.44)` and up to `(0, 0.275, 0.72)`; panel centered at `(0, 0.245, 0.77)`, reclined backward (`+Y`) by `8°` around X. | `#2B2D42`, Metallic `0.0`, Roughness `0.85` |
| `chair_armrest_left` | L-shaped tubular bracket (R=`0.014 m`) + beveled top pad (`0.065 × 0.26 × 0.025 m`). | Bracket from `(-0.20, 0, 0.435)` out to `(-0.285, 0, 0.435)` and up to `(-0.285, 0, 0.655)`; pad centered at `(-0.285, -0.02, 0.665)`. | `#1F2229`, Metallic `0.1`, Roughness `0.5` |
| `chair_armrest_right` | Mirror of `chair_armrest_left` on `+X`. | Bracket from `(+0.20, 0, 0.435)` to `(+0.285, 0, 0.435)` up to `(+0.285, 0, 0.655)`; pad centered at `(+0.285, -0.02, 0.665)`. | `#1F2229`, Metallic `0.1`, Roughness `0.5` |

## Export & Verification
1. Export via `bpy.ops.export_scene.gltf` with `export_format='GLB'`, `export_yup=True`, `export_apply=True`, `export_materials='EXPORT'`.
2. Run `gltf-validator public/assets/office_chair_generated.glb` and ensure **0 errors**.
3. Run `npm run build` and ensure exit code 0.