# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: v0.spec.ts >> V0 — Core 3D Viewer Acceptance Tests >> V0-05: Reset camera button restores default camera framing
- Location: tests/v0.spec.ts:91:3

# Error details

```
Error: expect(received).toBeLessThan(expected)

Expected: < 0.08
Received:   0.6342681558316356
```

# Page snapshot

```yaml
- generic [ref=e3]:
  - main [ref=e4]:
    - generic [ref=e6]:
      - button "Lumbar Backrest" [ref=e10] [cursor=pointer]
      - button "5-Star Caster Base" [ref=e14] [cursor=pointer]
  - complementary "Scene Controls and Information":
    - generic [ref=e17]:
      - generic [ref=e18]: 3D Model Inspector
      - heading "Ergonomic Office Chair" [level=1] [ref=e19]
      - generic [ref=e20]:
        - generic [ref=e21]: "Category:"
        - generic [ref=e22]: Office Furniture / Task Seating
      - paragraph [ref=e23]: A high-performance ergonomic task chair with breathable mesh backrest, contoured cushion seat, adjustable armrests, pneumatic cylinder height adjustment, and 5-star swivel base.
      - region "Fabric Color Switcher" [ref=e24]:
        - generic [ref=e25]:
          - generic [ref=e26]: Fabric Finish
          - generic [ref=e27]: Seat & Backrest
        - radiogroup "Fabric color options" [ref=e28]:
          - 'button "Charcoal Fabric #2b2d42" [pressed] [ref=e29] [cursor=pointer]':
            - generic [ref=e31]:
              - generic [ref=e32]: Charcoal Fabric
              - generic [ref=e33]: "#2b2d42"
            - generic [aria-hidden] [ref=e34]: ✓
          - 'button "Crimson Fabric #c1121f" [ref=e35] [cursor=pointer]':
            - generic [ref=e37]:
              - generic [ref=e38]: Crimson Fabric
              - generic [ref=e39]: "#c1121f"
          - 'button "Sage Fabric #4f772d" [ref=e40] [cursor=pointer]':
            - generic [ref=e42]:
              - generic [ref=e43]: Sage Fabric
              - generic [ref=e44]: "#4f772d"
      - region "Camera Presets" [ref=e45]:
        - generic [ref=e46]: Camera Views
        - generic [ref=e48]:
          - button "Front" [ref=e49] [cursor=pointer]
          - button "Side" [ref=e50] [cursor=pointer]
          - button "Top" [ref=e51] [cursor=pointer]
        - button "Reset Camera" [active] [ref=e52] [cursor=pointer]
      - region "3D Annotations" [ref=e57]:
        - generic [ref=e58]:
          - generic [ref=e59]: 3D Hotspots
          - generic [ref=e60]: Visible
        - button "Hide Hotspots" [ref=e61] [cursor=pointer]
      - generic [ref=e66]:
        - generic [ref=e67]: Navigation Controls
        - generic [ref=e68]:
          - generic [ref=e69]:
            - generic [ref=e70]: Left Click + Drag
            - generic [ref=e71]: Orbit / Rotate
          - generic [ref=e72]:
            - generic [ref=e73]: Right Click + Drag
            - generic [ref=e74]: Pan
          - generic [ref=e75]:
            - generic [ref=e76]: Scroll Wheel / Pinch
            - generic [ref=e77]: Zoom In/Out
```

# Test source

```ts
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
  112 | 
  113 |     const resetPos = await page.evaluate(() => window.__SCENE_DEBUG__!.getCameraPosition());
> 114 |     expect(dist3D(initialPos, resetPos)).toBeLessThan(0.08);
      |                                          ^ Error: expect(received).toBeLessThan(expected)
  115 |   });
  116 | 
  117 |   test("V0-06: Asset load failure displays error fallback and retry button", async ({ page }) => {
  118 |     // Blokir request .glb untuk memicu ErrorBoundary
  119 |     await page.route("**/*.glb", (route) => route.abort("failed"));
  120 | 
  121 |     await page.goto("/");
  122 | 
  123 |     const errorFallback = page.getByTestId("error-fallback");
  124 |     const retryBtn = page.getByTestId("retry-btn");
  125 |     await expect(errorFallback).toBeVisible({ timeout: 10_000 });
  126 |     await expect(retryBtn).toBeVisible();
  127 | 
  128 |     const loaded = await page.evaluate(() => window.__SCENE_DEBUG__?.isModelLoaded() ?? false);
  129 |     expect(loaded).toBe(false);
  130 | 
  131 |     // Lepas blokir lalu klik Retry untuk menguji recovery
  132 |     await page.unroute("**/*.glb");
  133 |     await retryBtn.click();
  134 |     await waitForModelReady(page);
  135 |     await expect(errorFallback).toBeHidden();
  136 |   });
  137 | 
  138 |   test("V0-07: Layout is responsive without horizontal overflow on desktop and mobile", async ({ page }) => {
  139 |     const viewports = [
  140 |       { name: "desktop", width: 1280, height: 720 },
  141 |       { name: "mobile", width: 390, height: 844 },
  142 |     ];
  143 | 
  144 |     for (const vp of viewports) {
  145 |       await page.setViewportSize({ width: vp.width, height: vp.height });
  146 |       await page.goto("/");
  147 |       await waitForModelReady(page);
  148 | 
  149 |       const overflow = await page.evaluate(
  150 |         () => document.documentElement.scrollWidth - document.documentElement.clientWidth
  151 |       );
  152 |       expect(overflow, `Horizontal overflow detected on ${vp.name}`).toBeLessThanOrEqual(2);
  153 |       await expect(page.locator("canvas").first()).toBeVisible();
  154 |       await expect(page.getByTestId("reset-camera-btn")).toBeVisible();
  155 |     }
  156 |   });
  157 | });
```