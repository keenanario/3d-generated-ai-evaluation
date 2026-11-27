# Evolution 01 — Interactive Feature Evolution (S1: Desk Lamp)

## Objective
Extend the V0 Desk Lamp viewer with per-part material customization, 3D hotspot annotations, and camera view presets. All V0 features, `data-testid` attributes, and `window.__SCENE_DEBUG__` contracts MUST remain intact without regression.

## New Functional Requirements
1. **Per-Part Material / Color Switcher:**
   - Add a control section (`data-testid="color-switcher"`) with 3 finish presets:
     - Charcoal (`#2b2d42`) — button `data-testid="color-preset-charcoal"`
     - Crimson Red (`#c1121f`) — button `data-testid="color-preset-crimson"`
     - Sage Green (`#4f772d`) — button `data-testid="color-preset-sage"`
   - Selecting a preset MUST update ONLY the meshes **`lamp_base`** and **`lamp_shade`**. Do NOT alter `lamp_stem_lower`, `lamp_joint`, `lamp_stem_upper`, or `lamp_bulb`.
   - `window.__SCENE_DEBUG__.getNodeMaterialColor(...)` must immediately reflect the updated hex color.
2. **Interactive 3D Annotations:**
   - Add a toggle button (`data-testid="toggle-annotations-btn"`) to show/hide 3D hotspots anchored to the world center of these GLB nodes:
     - `lamp_base` — ID: `ann-base`, Label: `"Weighted Base"` (`data-testid="hotspot-ann-base"`)
     - `lamp_joint` — ID: `ann-joint`, Label: `"Articulated Hinge"` (`data-testid="hotspot-ann-joint"`)
     - `lamp_shade` — ID: `ann-shade`, Label: `"Directional Shade"` (`data-testid="hotspot-ann-shade"`)
   - Clicking any hotspot must display a detail card (`data-testid="annotation-detail"`) describing that part.
   - Update `window.__SCENE_DEBUG__.getActiveAnnotations()` to accurately reflect `{ id, targetNode, visible }[]`.
3. **Camera View Presets:**
   - Add 3 camera preset buttons: Front (`data-testid="cam-preset-front"`), Side (`data-testid="cam-preset-side"`), and Top (`data-testid="cam-preset-top"`), each moving the camera to a distinct unobstructed viewpoint.

## Verification
- Run `npm run build` and confirm zero TypeScript or Vite bundling errors.