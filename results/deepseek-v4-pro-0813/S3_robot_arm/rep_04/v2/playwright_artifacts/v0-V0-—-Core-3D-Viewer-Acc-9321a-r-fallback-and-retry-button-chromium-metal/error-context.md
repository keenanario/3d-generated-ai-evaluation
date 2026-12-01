# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: v0.spec.ts >> V0 — Core 3D Viewer Acceptance Tests >> V0-06: Asset load failure displays error fallback and retry button
- Location: tests/v0.spec.ts:117:3

# Error details

```
TimeoutError: page.waitForFunction: Timeout 15000ms exceeded.
```

# Page snapshot

```yaml
- generic [ref=e3]:
  - complementary [ref=e4]:
    - generic [ref=e5]: Industrial Robotics
    - heading "Articulated Robot Arm" [level=1] [ref=e6]
    - paragraph [ref=e7]: An interactive six-axis articulated robot arm, rendered from a glTF reference asset with studio lighting and full orbit, zoom, and pan controls.
    - generic [ref=e8]:
      - heading "Industrial Finish" [level=2] [ref=e9]
      - generic [ref=e10]:
        - button "Industrial Orange" [ref=e11] [cursor=pointer]
        - button "Stealth Charcoal" [ref=e14] [cursor=pointer]
        - button "Olive Green" [ref=e17] [cursor=pointer]
    - generic [ref=e20]:
      - heading "Camera Views" [level=2] [ref=e21]
      - generic [ref=e22]:
        - button "Front" [ref=e23] [cursor=pointer]
        - button "Side" [ref=e24] [cursor=pointer]
        - button "Top" [ref=e25] [cursor=pointer]
  - button "Annotations Off" [ref=e26] [cursor=pointer]:
    - generic [aria-hidden] [ref=e27]: ◎
    - text: Annotations Off
  - button "Reset Camera" [ref=e28] [cursor=pointer]:
    - generic [aria-hidden] [ref=e29]: ⟲
    - text: Reset Camera
  - main [ref=e30]:
    - alert [ref=e31]:
      - heading "Failed to load model" [level=2] [ref=e32]
      - paragraph [ref=e33]: "Could not load /assets/robot_arm_generated.glb: Failed to fetch"
      - button "Retry" [ref=e34] [cursor=pointer]
```

# Test source

```ts
  1   | import { test, expect, type Page } from "@playwright/test";
  2   | import { getActiveScenario } from "../scenarios.meta";
  3   | 
  4   | const scenario = getActiveScenario();
  5   | 
  6   | function dist3D(a: [number, number, number], b: [number, number, number]): number {
  7   |   return Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
  8   | }
  9   | 
  10  | async function waitForModelReady(page: Page) {
> 11  |   await page.waitForFunction(
      |              ^ TimeoutError: page.waitForFunction: Timeout 15000ms exceeded.
  12  |     () => Boolean(window.__SCENE_DEBUG__ && window.__SCENE_DEBUG__.isModelLoaded()),
  13  |     null,
  14  |     { timeout: 15_000 }
  15  |   );
  16  | }
  17  | 
  18  | test.describe("V0 — Core 3D Viewer Acceptance Tests", () => {
  19  |   test("V0-01: Canvas renders without fatal runtime errors and loads 3D model", async ({ page }) => {
  20  |     const pageErrors: string[] = [];
  21  |     page.on("pageerror", (err) => pageErrors.push(err.message));
  22  | 
  23  |     await page.goto("/");
  24  |     await waitForModelReady(page);
  25  | 
  26  |     const canvas = page.locator("canvas").first();
  27  |     await expect(canvas).toBeVisible();
  28  |     const box = await canvas.boundingBox();
  29  |     expect(box).not.toBeNull();
  30  |     expect(box!.width).toBeGreaterThan(200);
  31  |     expect(box!.height).toBeGreaterThan(200);
  32  | 
  33  |     const lastError = await page.evaluate(() => window.__SCENE_DEBUG__?.getLastError());
  34  |     expect(lastError).toBeNull();
  35  |     expect(pageErrors).toEqual([]);
  36  |   });
  37  | 
  38  |   test("V0-02: Loaded GLB exposes all required structural node names", async ({ page }) => {
  39  |     await page.goto("/");
  40  |     await waitForModelReady(page);
  41  | 
  42  |     const loadedNodes = await page.evaluate(
  43  |       () => window.__SCENE_DEBUG__?.getLoadedNodeNames() ?? []
  44  |     );
  45  | 
  46  |     for (const nodeName of scenario.requiredNodes) {
  47  |       expect(loadedNodes, `Missing required GLB node: ${nodeName}`).toContain(nodeName);
  48  |     }
  49  |   });
  50  | 
  51  |   test("V0-03: Object information panel is visible and populated", async ({ page }) => {
  52  |     await page.goto("/");
  53  |     await waitForModelReady(page);
  54  | 
  55  |     const infoPanel = page.getByTestId("info-panel");
  56  |     await expect(infoPanel).toBeVisible();
  57  |     const text = (await infoPanel.innerText()).trim();
  58  |     expect(text.length).toBeGreaterThan(15);
  59  |   });
  60  | 
  61  |   test("V0-04: Orbit drag and wheel zoom move the Three.js camera", async ({ page }) => {
  62  |     await page.goto("/");
  63  |     await waitForModelReady(page);
  64  | 
  65  |     const canvas = page.locator("canvas").first();
  66  |     const box = (await canvas.boundingBox())!;
  67  |     const cx = box.x + box.width / 2;
  68  |     const cy = box.y + box.height / 2;
  69  | 
  70  |     const initialPos = await page.evaluate(() => window.__SCENE_DEBUG__!.getCameraPosition());
  71  | 
  72  |     // Simulasi Orbit (drag horizontal & vertikal)
  73  |     await page.mouse.move(cx, cy);
  74  |     await page.mouse.down();
  75  |     await page.mouse.move(cx + 120, cy - 50, { steps: 10 });
  76  |     await page.mouse.up();
  77  |     await page.waitForTimeout(300);
  78  | 
  79  |     const afterOrbitPos = await page.evaluate(() => window.__SCENE_DEBUG__!.getCameraPosition());
  80  |     expect(dist3D(initialPos, afterOrbitPos)).toBeGreaterThan(0.05);
  81  | 
  82  |     // Simulasi Zoom (mouse wheel)
  83  |     await page.mouse.move(cx, cy);
  84  |     await page.mouse.wheel(0, -300);
  85  |     await page.waitForTimeout(300);
  86  | 
  87  |     const afterZoomPos = await page.evaluate(() => window.__SCENE_DEBUG__!.getCameraPosition());
  88  |     expect(dist3D(afterOrbitPos, afterZoomPos)).toBeGreaterThan(0.02);
  89  |   });
  90  | 
  91  |   test("V0-05: Reset camera button restores default camera framing", async ({ page }) => {
  92  |     await page.goto("/");
  93  |     await waitForModelReady(page);
  94  | 
  95  |     const initialPos = await page.evaluate(() => window.__SCENE_DEBUG__!.getCameraPosition());
  96  | 
  97  |     // Geser kamera dulu lewat drag
  98  |     const canvas = page.locator("canvas").first();
  99  |     const box = (await canvas.boundingBox())!;
  100 |     await page.mouse.move(box.x + box.width / 2, box.y + box.height / 2);
  101 |     await page.mouse.down();
  102 |     await page.mouse.move(box.x + box.width / 2 + 150, box.y + box.height / 2 - 40, { steps: 10 });
  103 |     await page.mouse.up();
  104 |     await page.waitForTimeout(300);
  105 | 
  106 |     const movedPos = await page.evaluate(() => window.__SCENE_DEBUG__!.getCameraPosition());
  107 |     expect(dist3D(initialPos, movedPos)).toBeGreaterThan(0.05);
  108 | 
  109 |     // Klik Reset Camera
  110 |     await page.getByTestId("reset-camera-btn").click();
  111 |     await page.waitForTimeout(600); // beri jeda jika LLM pakai smooth transition
```