# Evolution 02 — Procedural 3D Asset Generation & Integration (S3: Articulated Robot Arm)

## Objective
Replace `public/assets/robot_arm_ref.glb` with a procedurally generated 3D Articulated Robot Arm created via the Blender Python API (`bpy`). Blender CLI (`blender`) and Khronos glTF Validator (`gltf-validator`) are available in the terminal.

## Deliverables
1. **Generator Script:** `scripts/generate_robot_arm.py` (runnable via `blender --background --python scripts/generate_robot_arm.py`).
2. **Generated Asset:** `public/assets/robot_arm_generated.glb`.
3. **Web Integration:** Update the web app to load `public/assets/robot_arm_generated.glb` by default while preserving all V0 and V1 features.

## Coordinate System & Global Constraints
- **Units:** Metric (1 Blender unit = 1 meter).
- **Origin & Grounding:** Bottom center of `robot_base` rests at `(0, 0, 0)` in Blender (`Y = 0` in glTF).
- **Canonical Orientation:** The robot arm reaches forward along `-Y` in Blender (`+Z` forward in Three.js).
- **Target Bounding Box:** Width (X) `0.24 m ± 0.04 m`, Depth (Y) `0.42–0.50 m`, Height (Z) `0.58 m ± 0.05 m`.
- **Mesh Hygiene:** Apply rotation/scale transforms, recalculate outward normals, total triangle count `< 25,000`.

## Component & Mesh Naming Contract
All joints and segments must be connected sequentially as a continuous kinematic chain (no floating parts), parented under `RobotArmRoot`, and named **exactly** as specified below:

| Node Name | Geometry & Dimensions (Blender Z-up) | Placement & Connectivity | Default PBR Material |
| :--- | :--- | :--- | :--- |
| `robot_base` | Bottom flange cylinder (R=`0.12 m`, H=`0.025 m`) + pedestal column (R=`0.095 m`, H=`0.07 m`). | Flange centered at `(0, 0, 0.0125)` resting on `Z=0`; column at `(0, 0, 0.06)`. | `#2A2D34`, Metallic `0.75`, Roughness `0.4` |
| `robot_turret` | Waist cylinder (R=`0.078 m`, H=`0.075 m`) + dual clevis plates (`0.022 × 0.09 × 0.08 m`). | Waist at `(0, 0, 0.1325)`; clevis plates at `(±0.052, 0, 0.18)`. | `#E85D04`, Metallic `0.35`, Roughness `0.35` |
| `robot_joint_shoulder` | Horizontal actuator cylinder aligned along X-axis (R=`0.042 m`, width=`0.135 m`). | Centered at `P_shoulder = (0, 0, 0.195)` spanning between the clevis plates. | `#2A2D34`, Metallic `0.75`, Roughness `0.4` |
| `robot_arm_lower` | Beveled rectangular link (`0.068 × 0.068 m`, length=`0.28 m`). | Connects `P_shoulder` to `P_elbow`, angled backward (`+Y`) by `18°` from `+Z`. | `#E85D04`, Metallic `0.35`, Roughness `0.35` |
| `robot_joint_elbow` | Horizontal actuator cylinder aligned along X-axis (R=`0.036 m`, width=`0.115 m`). | Centered at `P_elbow` (top endpoint of `robot_arm_lower`). | `#2A2D34`, Metallic `0.75`, Roughness `0.4` |
| `robot_arm_upper` | Beveled rectangular link (`0.054 × 0.054 m`, length=`0.26 m`). | Connects `P_elbow` to `P_wrist`, extending forward (`-Y`) and upward at `72°` from `+Z`. | `#E85D04`, Metallic `0.35`, Roughness `0.35` |
| `robot_wrist` | Horizontal wrist cylinder (R=`0.028 m`, width=`0.082 m`) + short neck (`0.036 × 0.036 m`, L=`0.055 m`) + transverse palm bar (`0.095 × 0.028 × 0.028 m`). | Cylinder at `P_wrist`; neck extends forward (`-Y`) and downward `20°` to `P_palm`; palm bar centered at `P_palm` aligned along X. | `#2A2D34`, Metallic `0.75`, Roughness `0.4` |
| `robot_gripper_left` | Two-segment jaw finger: base segment (`0.014 × 0.020 m`, L=`0.045 m`) + inward-pinching tip (`0.012 × 0.018 m`, L=`0.038 m`). | Attached to `P_palm` at `X = -0.036 m`, extending along the wrist's `-Y`/down-`20°` direction with the tip pinching `0.014 m` inward toward `+X`. | `#B8C0CC`, Metallic `0.9`, Roughness `0.25` |
| `robot_gripper_right` | Mirror of `robot_gripper_left` on `+X`. | Attached to `P_palm` at `X = +0.036 m`, pinching `0.014 m` inward toward `-X`. | `#B8C0CC`, Metallic `0.9`, Roughness `0.25` |

## Export & Verification
1. Export via `bpy.ops.export_scene.gltf` with `export_format='GLB'`, `export_yup=True`, `export_apply=True`, `export_materials='EXPORT'`.
2. Run `gltf-validator public/assets/robot_arm_generated.glb` and ensure **0 errors**.
3. Run `npm run build` and ensure exit code 0.