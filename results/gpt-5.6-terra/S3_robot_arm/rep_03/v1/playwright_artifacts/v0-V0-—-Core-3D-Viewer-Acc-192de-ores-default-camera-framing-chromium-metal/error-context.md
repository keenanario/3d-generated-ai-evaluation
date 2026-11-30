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
Received:   1.1529786956005947
```

# Page snapshot

```yaml
- main [ref=e3]:
  - generic [ref=e4]:
    - generic [ref=e5]:
      - paragraph [ref=e6]: Industrial robotics
      - heading "Articulated Robot Arm" [level=1] [ref=e7]
    - paragraph [ref=e8]: Explore the assembly in three dimensions with precise, smooth camera controls.
  - region "Articulated robot arm viewer" [ref=e9]:
    - generic [ref=e14]:
      - generic [ref=e15]:
        - paragraph [ref=e16]: Object information
        - heading "Articulated Robot Arm" [level=2] [ref=e17]
        - generic [ref=e18]:
          - generic [ref=e19]:
            - term [ref=e20]: Category
            - definition [ref=e21]: Industrial automation
          - generic [ref=e22]:
            - term [ref=e23]: Description
            - definition [ref=e24]: A multi-axis robotic manipulator designed for accurate positioning, assembly, and material-handling tasks.
      - complementary "Viewer controls" [ref=e25]:
        - generic [ref=e26]:
          - paragraph [ref=e27]: 3D inspection
          - paragraph [ref=e28]: Drag to orbit · Scroll to zoom · Right-drag to pan
        - generic [ref=e29]:
          - generic [ref=e30]: Arm coating
          - generic [ref=e31]:
            - button "Industrial Orange" [pressed] [ref=e32] [cursor=pointer]
            - button "Stealth Charcoal" [ref=e33] [cursor=pointer]
            - button "Olive Green" [ref=e34] [cursor=pointer]
        - generic [ref=e35]:
          - generic [ref=e36]: Camera views
          - generic [ref=e37]:
            - button "Front" [ref=e38] [cursor=pointer]
            - button "Side" [ref=e39] [cursor=pointer]
            - button "Top" [ref=e40] [cursor=pointer]
        - generic [ref=e41]:
          - button "Show annotations" [ref=e42] [cursor=pointer]
          - button "Reset camera" [active] [ref=e43] [cursor=pointer]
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