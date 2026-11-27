# Architecture & Testability Contract

## 1. Technology Stack
- **Frontend:** React + TypeScript + Vite
- **3D Rendering:** Three.js + React Three Fiber (`@react-three/fiber`) + Drei (`@react-three/drei`)
- **Asset Format:** glTF 2.0 Binary (`.glb`) served from `public/assets/`

## 2. Architectural Guidelines
- Separate 3D scene logic (`src/components/SceneViewer.tsx`), UI controls (`src/components/ControlPanel.tsx`), and error handling (`src/components/ErrorBoundary.tsx`) cleanly.
- Clone loaded GLB scenes and materials per mesh before mutating colors so changes to one mesh never leak to unrelated meshes.
- Render the loading indicator (`data-testid="loading-indicator"`) as a standard React DOM overlay outside `<Canvas>` rather than unmounting Drei `<Html>` inside `<Suspense>`.
- When resetting or snapping the camera with `OrbitControls` (`enableDamping`), clear residual damping velocity before setting the final camera position and target.

## 3. Mandatory Debug Contract (`window.__SCENE_DEBUG__`)
You MUST maintain `window.__SCENE_DEBUG__` (matching `src/types/debug.ts`) at all times once the application mounts:
- `getCameraPosition(): [number, number, number]` — current world `[x, y, z]` of the active Three.js camera.
- `getControlsTarget(): [number, number, number]` — current `[x, y, z]` target of `OrbitControls`.
- `getLoadedNodeNames(): string[]` — array of all named objects/meshes inside the loaded GLB scene.
- `getNodeMaterialColor(nodeName: string): string | null` — lowercase hex string (e.g., `"#2b2d42"`) of the node's primary material color, or `null` if not found.
- `getActiveAnnotations(): Array<{ id: string; targetNode: string; visible: boolean }>` — current annotation states (`[]` in V0).
- `isModelLoaded(): boolean` — `true` once the GLB is mounted, `false` while loading or on error.
- `getLastError(): string | null` — error message string if loading failed, otherwise `null`.

# V0 Specification — Interactive 3D Office Chair Viewer (S2)

## Objective
Build the initial version (V0) of an interactive 3D web viewer for an **Ergonomic Office Chair** using the provided reference asset at `public/assets/office_chair_ref.glb`.

## Functional Requirements
1. **3D Scene & Lighting:**
   - Load and render `public/assets/office_chair_ref.glb` centered cleanly in the viewport (note: the chair is ~1.0 m tall; frame the default camera appropriately so the full chair fits cleanly).
   - Configure balanced studio lighting (hemisphere/ambient + directional key light with shadows + fill light) on a neutral background (`#F3F4F6`).
2. **Camera Controls:**
   - Enable smooth Orbit, Zoom (with sensible min/max distance limits), and Pan via `OrbitControls`.
   - Add a visible Reset Camera button (`data-testid="reset-camera-btn"`) that restores the camera and controls target to the default framing.
3. **Object Information Panel:**
   - Display an information panel (`data-testid="info-panel"`) showing the object title, category, and brief description.
4. **Loading & Error Handling:**
   - Display a loading indicator (`data-testid="loading-indicator"`) while the GLB asset is loading.
   - Implement an Error Boundary fallback (`data-testid="error-fallback"`) with a Retry button (`data-testid="retry-btn"`) that clears the failed asset cache and retries loading.
5. **Responsive Layout:**
   - Ensure the canvas and UI controls remain visible and usable with zero horizontal overflow on both desktop (`1280x720`) and mobile (`390x844`) viewports.

## Verification
- Run `npm run build` and ensure it succeeds with exit code 0 and zero TypeScript errors.