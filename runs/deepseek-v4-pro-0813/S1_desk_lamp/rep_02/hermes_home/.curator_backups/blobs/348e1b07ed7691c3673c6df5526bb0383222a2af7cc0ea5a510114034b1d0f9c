# OrbitControls damping-reset + the imperative debug contract

## Clearing residual damping velocity on reset (non-obvious)

drei's `<OrbitControls>` uses `three-stdlib`'s OrbitControls, which keeps `sphericalDelta`
(the orbit velocity) and `panOffset` in the CONSTRUCTOR CLOSURE — not as `this._sphericalDelta`
/`this._panOffset` like three's own `examples/jsm/controls/OrbitControls.js`. There is no
public API or instance field to zero that velocity.

The reliable public-API way to clear it, BEFORE setting the final framing:

```ts
const wasDamping = controls.enableDamping
controls.enableDamping = false
controls.update()          // the non-damping branch zeroes sphericalDelta + panOffset
camera.position.set(x, y, z)
controls.target.set(tx, ty, tz)
controls.update()          // apply with no residual velocity
controls.enableDamping = wasDamping
```

Order matters: disable damping -> update (clears velocity) -> set position/target ->
update -> restore. Do NOT try to reach `controls._sphericalDelta` — it doesn't exist on
this fork.

## The singleton debug-store pattern

A `window.__SCENE_DEBUG__`-style handle must stay valid "at all times once mounted",
including after the ErrorBoundary takes over and unmounts the viewer. Solution:

```ts
// debugStore.ts — module singleton, mutated by the React tree, read by the handle
export const sceneState = {
  camera: null, controls: null, scene: null,
  loaded: false, error: null,
  defaultCameraPos: null, defaultTarget: null,
}
export function createDebugHandle() {
  return {
    getCameraPosition: () => sceneState.camera ? [..] : [0,0,0],
    getControlsTarget: () => sceneState.controls?.target ? [...] : [0,0,0],
    getLoadedNodeNames: () => { const n=[]; sceneState.scene?.traverse(o => o.name && n.push(o.name)); return n },
    getNodeMaterialColor: (name) => { /* traverse, match obj.name, return '#'+material.color.getHexString() */ },
    getActiveAnnotations: () => [],
    isModelLoaded: () => sceneState.loaded,
    getLastError: () => sceneState.error,
  }
}
```

The top-level App (`useEffect([])`) installs `window.__SCENE_DEBUG__ = createDebugHandle()`.
The Canvas subtree writes `sceneState.camera`/`sceneState.controls`/`sceneState.scene` via
refs and effects (camera via `useLayoutEffect`; controls via a ref callback; `scene` set in
the loader's onLoad). Because the handle only reads the singleton, it never goes stale when
the viewer remounts or unmounts on error.

- Write `sceneState.error` in the loader's error callback BEFORE re-throwing so the
  boundary catches it — `getLastError()` then reports the message even while the fallback
  is showing.
- `getNodeMaterialColor` null-guard: only meshes (`.isMesh`) have a material; singular
  material is `mesh.material`, arrays use `[0]`. Cast to `THREE.MeshStandardMaterial` for
  `.color`.

## Auto-framing the camera to the model

```ts
const box = new THREE.Box3().setFromObject(object)
const sphere = box.getBoundingSphere(new THREE.Sphere())
const distance = (sphere.radius / Math.sin(degToRad(camera.fov)/2)) * 1.45   // margin
const pos = sphere.center.clone().addScaledVector(new Vector3(0.7,0.45,1).normalize(), distance)
camera.position.copy(pos)
camera.near = Math.max(0.001, distance/100); camera.far = distance*100; camera.updateProjectionMatrix()
controls.target.copy(sphere.center); controls.update()
// return box.min.y to seat the shadow plane
```

Store the resulting camera position and controls target as the reset defaults.
