---
name: threejs-r3f-viewer
description: Use when building Three.js+R3F/Drei interactive 3D viewers.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [threejs, react-three-fiber, drei, gltf, webgl]
    related_skills: [dogfood]
---

# Interactive Three.js / React Three Fiber 3D viewers

## When to Use
Use when building or extending a React web app that renders a 3D asset (glTF/GLB)
with orbit/zoom/pan camera controls, studio lighting, and an imperative debug/test
contract (e.g. `window.__SCENE_DEBUG__`). Covers Three.js + `@react-three/fiber` +
`@react-three/drei`. Not for generic non-3D React UI work.

Building a web app that loads a glTF/GLB asset and lets the user orbit/zoom/pan it,
with a testable imperative debug API. The stack this documents: React + TypeScript +
Vite, `@react-three/fiber` + `@react-three/drei` + `three` (+ `three-stdlib`).

## Architecture
- Split cleanly: `SceneViewer` (Canvas + all scene/3D logic), `ControlPanel` (DOM UI
  controls), `ErrorBoundary` (fallback + retry). The ErrorBoundary wraps `SceneViewer`;
  its Retry clears the failed asset cache and remounts the viewer by bumping a `key`.
- Render the loading indicator (`data-testid`) as a DOM overlay OUTSIDE `<Canvas>`,
  driven by explicit `loading` state. Do NOT use Drei `<Html>` inside `<Suspense>` — it
  mounts inside the renderer and unmounts awkwardly.
- Use a module-level singleton store (camera, controls, scene Object3D, `loaded` flag,
  `error` string, default framing) to bridge imperative Three state to any external
  contract. Install the `window.__SCENE_DEBUG__`-style handle ONCE in a top-level effect
  that reads the singleton — never from inside the Canvas subtree — so it survives a
  scene unmount (ErrorBoundary) and `getLastError()` still returns the failure after the
  viewer is gone.

## Loading the asset
- Prefer a manual `new GLTFLoader().load(...)` in a `useEffect` over `useLoader`/Suspense
  when you need explicit loading/error state for a DOM overlay and cache-clearing retry.
  `gltf.scene.clone(true)` before mounting, then traverse to (a) set
  `castShadow`/`receiveShadow` and (b) clone each mesh's material so per-mesh color
  mutations never leak into shared/cached materials. Handle singular and array materials.
- glTF `pbrMetallicRoughness.baseColorFactor` is LINEAR-sRGB; `material.color` stores it
  linear and `Color.getHexString()` returns the sRGB hex. So reading the primary
  material color gives the DISPLAY color — e.g. a baseColorFactor `[0.024, 0.026, 0.054]`
  reads back `#2b2d42`. Lowercase `'#' + color.getHexString()` matches `#rrggbb` contracts.
- drei `useGLTF.clear(path)` requires a path argument (no zero-arg clear). Clear
  `THREE.Cache.clear()` for the raw loader cache on retry.

## Lighting (studio look on a neutral background)
- Hemisphere + ambient for base fill, one shadow-casting directional key, one dim
  fill directional. Set the key's `shadow-mapSize` (2048) and a small `shadow-bias`
  (~-0.0002) to fight acne. Give the model a ground plane that only catches shadow:
  `<mesh rotation-x={-Math.PI/2} receiveShadow><shadowMaterial opacity={0.2}/>`, seated
  at the model's measured `box.min.y - 0.005` (compute it, don't hardcode).

## Verification
- `npm run build` (runs `tsc -b && vite build`) must exit 0 with zero type errors;
  `npm run lint` clean. Then a browser smoke test asserting the debug handle:
  every method returns the expected shape, `getNodeMaterialColor` returns lowercase hex
  or `null`, and zero horizontal overflow (`document.documentElement.scrollWidth >
  window.innerWidth` is false) at both target viewports.

See `references/orbits-and-debug-contract.md` for the OrbitControls damping-reset
workaround and the singleton debug-store pattern.
