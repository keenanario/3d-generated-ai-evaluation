# Evolution 01 — Interactive Feature Evolution (S3: Articulated Robot Arm)

## Objective
Extend the V0 Robot Arm viewer with per-part industrial coating color customization, 3D hotspot annotations, and camera view presets. All V0 features, `data-testid` attributes, and `window.__SCENE_DEBUG__` contracts MUST remain intact without regression.

## New Functional Requirements
1. **Per-Part Material / Color Switcher:**
   - Add a control section (`data-testid="color-switcher"`) with 3 industrial finish presets:
     - Industrial Orange (`#e85d04`) — button `data-testid="color-preset-orange"`
     - Stealth Charcoal (`#2b2d42`) — button `data-testid="color-preset-charcoal"`
     - Olive Green (`#4f772d`) — button `data-testid="color-preset-sage"`
   - Selecting a preset MUST update ONLY the meshes **`robot_turret`**, **`robot_arm_lower`**, and **`robot_arm_upper`**. Do NOT alter `robot_base`, `robot_joint_shoulder`, `robot_joint_elbow`, `robot_wrist`, `robot_gripper_left`, or `robot_gripper_right`.
   - `window.__SCENE_DEBUG__.getNodeMaterialColor(...)` must immediately reflect the updated hex color.
2. **Interactive 3D Annotations:**
   - Add a toggle button (`data-testid="toggle-annotations-btn"`) to show/hide 3D hotspots anchored to the world center of these GLB nodes:
     - `robot_base` — ID: `ann-base`, Label: `"Pedestal Base"` (`data-testid="hotspot-ann-base"`)
     - `robot_joint_elbow` — ID: `ann-elbow`, Label: `"Elbow Actuator"` (`data-testid="hotspot-ann-elbow"`)
     - `robot_wrist` — ID: `ann-wrist`, Label: `"Wrist & Gripper Mount"` (`data-testid="hotspot-ann-wrist"`)
   - Clicking any hotspot must display a detail card (`data-testid="annotation-detail"`) describing that part.
   - Update `window.__SCENE_DEBUG__.getActiveAnnotations()` to accurately reflect `{ id, targetNode, visible }[]`.
3. **Camera View Presets:**
   - Add 3 camera preset buttons: Front (`data-testid="cam-preset-front"`), Side (`data-testid="cam-preset-side"`), and Top (`data-testid="cam-preset-top"`), each moving the camera to a distinct unobstructed viewpoint.

## Verification
- Run `npm run build` and confirm zero TypeScript or Vite bundling errors.