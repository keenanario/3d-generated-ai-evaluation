---
name: desk-lamp-viewer
description: Use when extending the S1 desk lamp 3D viewer (V1+).
---

Repo: web3d-benchmark S1_desk_lamp workspace. React 19 + R3F 9 + Drei 10 + three 0.187, Vite 8 build.

Architecture (keep across stages):
- src/components/SceneViewer.tsx — Canvas, lights, OrbitControls, GLB load (`/assets/desk_lamp_generated.glb`; ASSET_URL lives in src/scene/modelInfo.ts, which also exports computeAnnotationAnchors and AnnotationAnchor).
- src/components/ControlPanel.tsx — info panel + Reset Camera button.
- src/components/ErrorBoundary.tsx — class boundary; App remounts it via `key={attempt}` after retry clears `useGLTF.clear(ASSET_URL)`.
- src/scene/debugStore.ts — mutable `sceneState` (camera, controls, modelRoot, loaded, lastError, resetCamera) + `installSceneDebug()` assigning `window.__SCENE_DEBUG__` (type in src/types/debug.ts). App installs it on mount; getters must read live refs, never snapshots. `getActiveAnnotations()` returns [] in V0.
- GLB nodes: lamp_base, lamp_bulb, lamp_joint, lamp_shade, lamp_stem_lower, lamp_stem_upper, DeskLampRoot; materials MatCharcoal/MatWarmBulb/MatSatinMetal (lamp_shade color `#2b2d42`).

Lessons:
- Clone the GLB scene AND per-mesh materials before any color mutation (spec requirement).
- Loading indicator is a DOM overlay in App outside `<Canvas>`, not Drei `<Html>` in Suspense.
- OrbitControls damping residual delta is a closure variable, NOT a `controls._sphericalDelta` property in three-stdlib; clearing it is a no-op. To snap/reset the camera exactly: set `controls.enableDamping = false; controls.update(); copy position+target; controls.update(); restore enableDamping` (SceneViewer.resetCamera).
- R3F listens to PointerEvent, not MouseEvent; synthetic browser tests must dispatch PointerEvent to drag the canvas.
- tsconfig: verbatimModuleSyntax (type-only imports), noUnusedLocals/Parameters; build = `tsc -b && vite build`.

V1 additions:
- Finish presets mutate cloned materials of `lamp_base`/`lamp_shade` only (src/scene/customization.ts); if the model isn't loaded, stash hex in `sceneState.pendingFinish` and apply on ready.
- Hotspots are drei `<Html center>` buttons at each node's world Box3 center; detail card is a DOM overlay in App, not Html.
- Camera presets reuse the resetCamera damping-drain snap with preset view directions; handler stored on `sceneState.applyCameraPreset`.
- `getActiveAnnotations()` reads `sceneState.annotations`, synced from App via `setAnnotationsVisible(visible)` effect.
