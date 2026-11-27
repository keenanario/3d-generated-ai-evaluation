# Evolution 01 — Interactive Feature Evolution (S2: Office Chair)

## Objective
Extend the V0 Office Chair viewer with per-part fabric color customization, 3D hotspot annotations, and camera view presets. All V0 features, `data-testid` attributes, and `window.__SCENE_DEBUG__` contracts MUST remain intact without regression.

## New Functional Requirements
1. **Per-Part Material / Color Switcher:**
   - Add a control section (`data-testid="color-switcher"`) with 3 fabric finish presets:
     - Charcoal Fabric (`#2b2d42`) — button `data-testid="color-preset-charcoal"`
     - Crimson Fabric (`#c1121f`) — button `data-testid="color-preset-crimson"`
     - Sage Fabric (`#4f772d`) — button `data-testid="color-preset-sage"`
   - Selecting a preset MUST update ONLY the meshes **`chair_seat`** and **`chair_backrest`**. Do NOT alter `chair_base`, `chair_cylinder`, `chair_armrest_left`, or `chair_armrest_right`.
   - `window.__SCENE_DEBUG__.getNodeMaterialColor(...)` must immediately reflect the updated hex color.
2. **Interactive 3D Annotations:**
   - Add a toggle button (`data-testid="toggle-annotations-btn"`) to show/hide 3D hotspots anchored to the world center of these GLB nodes:
     - `chair_seat` — ID: `ann-seat`, Label: `"Contoured Seat"` (`data-testid="hotspot-ann-seat"`)
     - `chair_backrest` — ID: `ann-backrest`, Label: `"Lumbar Backrest"` (`data-testid="hotspot-ann-backrest"`)
     - `chair_base` — ID: `ann-base`, Label: `"5-Star Caster Base"` (`data-testid="hotspot-ann-base"`)
   - Clicking any hotspot must display a detail card (`data-testid="annotation-detail"`) describing that part.
   - Update `window.__SCENE_DEBUG__.getActiveAnnotations()` to accurately reflect `{ id, targetNode, visible }[]`.
3. **Camera View Presets:**
   - Add 3 camera preset buttons: Front (`data-testid="cam-preset-front"`), Side (`data-testid="cam-preset-side"`), and Top (`data-testid="cam-preset-top"`), each moving the camera to a distinct unobstructed viewpoint.

## Verification
- Run `npm run build` and confirm zero TypeScript or Vite bundling errors.