# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: v1.spec.ts >> V1 — Interactive Feature Evolution Acceptance Tests >> V1-04: Camera view presets (Front, Side, Top) move camera to distinct positions
- Location: tests/v1.spec.ts:118:3

# Error details

```
Test timeout of 30000ms exceeded.
```

```
Error: locator.click: Test timeout of 30000ms exceeded.
Call log:
  - waiting for getByTestId('cam-preset-side')
    - locator resolved to <button type="button" class="camera-preset-btn " data-testid="cam-preset-side">…</button>
  - attempting click action
    2 × waiting for element to be visible, enabled and stable
      - element is visible, enabled and stable
      - scrolling into view if needed
      - done scrolling
      - <div>…</div> from <div class="viewport-canvas">…</div> subtree intercepts pointer events
    - retrying click action
    - waiting 20ms
    2 × waiting for element to be visible, enabled and stable
      - element is visible, enabled and stable
      - scrolling into view if needed
      - done scrolling
      - <div>…</div> from <div class="viewport-canvas">…</div> subtree intercepts pointer events
    - retrying click action
      - waiting 100ms
    57 × waiting for element to be visible, enabled and stable
       - element is visible, enabled and stable
       - scrolling into view if needed
       - done scrolling
       - <div>…</div> from <div class="viewport-canvas">…</div> subtree intercepts pointer events
     - retrying click action
       - waiting 500ms
    - waiting for element to be visible, enabled and stable
    - element is visible, enabled and stable
    - scrolling into view if needed
    - done scrolling

```

# Page snapshot

```yaml
- generic [ref=e3]:
  - banner [ref=e4]:
    - generic [ref=e5]:
      - generic [ref=e6]: S3
      - generic [ref=e7]:
        - heading "Articulated Robot Arm" [level=1] [ref=e8]
        - generic [ref=e9]: 6-DOF Manipulator Workstation
    - generic [ref=e10]:
      - generic [ref=e11]: READY
      - button "Toggle 3D Hotspot Annotations" [ref=e14] [cursor=pointer]:
        - generic [ref=e15]: 📍
        - generic [ref=e16]: Hide Annotations
  - main [ref=e17]:
    - generic:
      - generic [ref=e18]:
        - heading "Industrial Coating" [level=2] [ref=e20]
        - paragraph [ref=e21]: Polyurethane finish for arm chassis
        - generic [ref=e22]:
          - 'button "Industrial Orange #e85d04" [ref=e23] [cursor=pointer]':
            - generic [ref=e25]:
              - generic [ref=e26]: Industrial Orange
              - generic [ref=e27]: "#e85d04"
          - 'button "Stealth Charcoal #2b2d42" [ref=e28] [cursor=pointer]':
            - generic [ref=e30]:
              - generic [ref=e31]: Stealth Charcoal
              - generic [ref=e32]: "#2b2d42"
          - 'button "Olive Green #4f772d" [ref=e33] [cursor=pointer]':
            - generic [ref=e35]:
              - generic [ref=e36]: Olive Green
              - generic [ref=e37]: "#4f772d"
      - generic [ref=e38]:
        - heading "Camera Views" [level=2] [ref=e40]
        - paragraph [ref=e41]: Orthogonal inspection viewpoints
        - generic [ref=e42]:
          - button "👁 Front" [active] [ref=e43] [cursor=pointer]:
            - generic [ref=e44]: 👁
            - generic [ref=e45]: Front
          - button "📐 Side" [ref=e46] [cursor=pointer]:
            - generic [ref=e47]: 📐
            - generic [ref=e48]: Side
          - button "⬒ Top" [ref=e49] [cursor=pointer]:
            - generic [ref=e50]: ⬒
            - generic [ref=e51]: Top
    - generic [ref=e52]:
      - button "Elbow Actuator" [ref=e56] [cursor=pointer]
      - button "Wrist & Gripper Mount" [ref=e62] [cursor=pointer]
```

# Test source

```ts
  24  | 
  25  |     const initialUntouchedColor = await page.evaluate(
  26  |       (node) => window.__SCENE_DEBUG__!.getNodeMaterialColor(node),
  27  |       scenario.untouchedNode
  28  |     );
  29  | 
  30  |     // Uji pergantian ke preset ke-2 dan ke-3
  31  |     for (const preset of scenario.colorPresets.slice(1)) {
  32  |       await page.getByTestId(`color-preset-${preset.id}`).click();
  33  |       await page.waitForTimeout(200);
  34  | 
  35  |       for (const targetNode of scenario.colorableNodes) {
  36  |         const actualHex = await page.evaluate(
  37  |           (node) => window.__SCENE_DEBUG__!.getNodeMaterialColor(node),
  38  |           targetNode
  39  |         );
  40  |         expect(actualHex?.toLowerCase(), `Node ${targetNode} failed to update color`).toBe(
  41  |           preset.hex.toLowerCase()
  42  |         );
  43  |       }
  44  | 
  45  |       // Pastikan node non-target tidak ikut berubah warna
  46  |       const currentUntouchedColor = await page.evaluate(
  47  |         (node) => window.__SCENE_DEBUG__!.getNodeMaterialColor(node),
  48  |         scenario.untouchedNode
  49  |       );
  50  |       expect(
  51  |         currentUntouchedColor,
  52  |         `Non-target node ${scenario.untouchedNode} should not change color`
  53  |       ).toBe(initialUntouchedColor);
  54  |     }
  55  |   });
  56  | 
  57  |   test("V1-02: Toggle annotations button shows and hides 3D annotations state", async ({ page }) => {
  58  |     await page.goto("/");
  59  |     await waitForModelReady(page);
  60  | 
  61  |     const toggleBtn = page.getByTestId("toggle-annotations-btn");
  62  |     await expect(toggleBtn).toBeVisible();
  63  | 
  64  |     const beforeToggle = await page.evaluate(() => window.__SCENE_DEBUG__!.getActiveAnnotations());
  65  |     const initialVisibleCount = beforeToggle.filter((a) => a.visible).length;
  66  | 
  67  |     // Klik pertama: ubah state visibilitas
  68  |     await toggleBtn.click();
  69  |     await page.waitForTimeout(250);
  70  | 
  71  |     const afterFirstClick = await page.evaluate(() => window.__SCENE_DEBUG__!.getActiveAnnotations());
  72  |     const expectedNodes = scenario.annotations.map((a) => a.targetNode);
  73  | 
  74  |     // Pastikan jika awalnya tersembunyi, sekarang semua targetNode terlihat
  75  |     if (initialVisibleCount === 0) {
  76  |       const visibleNodes = afterFirstClick.filter((a) => a.visible).map((a) => a.targetNode);
  77  |       for (const node of expectedNodes) {
  78  |         expect(visibleNodes).toContain(node);
  79  |       }
  80  |     }
  81  | 
  82  |     // Klik kedua: kembali ke state awal
  83  |     await toggleBtn.click();
  84  |     await page.waitForTimeout(250);
  85  |     const afterSecondClick = await page.evaluate(() => window.__SCENE_DEBUG__!.getActiveAnnotations());
  86  |     expect(afterSecondClick.filter((a) => a.visible).length).toBe(initialVisibleCount);
  87  |   });
  88  | 
  89  |   test("V1-03: Clicking a 3D annotation hotspot displays annotation detail card", async ({ page }) => {
  90  |     await page.goto("/");
  91  |     await waitForModelReady(page);
  92  | 
  93  |     // Pastikan anotasi aktif
  94  |     const initiallyVisible = await page.evaluate(() =>
  95  |       window.__SCENE_DEBUG__!.getActiveAnnotations().some((a) => a.visible)
  96  |     );
  97  |     if (!initiallyVisible) {
  98  |       await page.getByTestId("toggle-annotations-btn").click();
  99  |       await page.waitForTimeout(300);
  100 |     }
  101 | 
  102 |     const firstAnn = scenario.annotations[0];
  103 |     // Cari hotspot via data-testid atau tombol berlabel teks anotasi
  104 |     const hotspotById = page.getByTestId(`hotspot-${firstAnn.id}`);
  105 |     const hotspotByText = page.getByRole("button", { name: firstAnn.label }).first();
  106 | 
  107 |     if ((await hotspotById.count()) > 0) {
  108 |       await hotspotById.click();
  109 |     } else {
  110 |       await hotspotByText.click();
  111 |     }
  112 | 
  113 |     const detailCard = page.getByTestId("annotation-detail");
  114 |     await expect(detailCard).toBeVisible();
  115 |     expect((await detailCard.innerText()).trim().length).toBeGreaterThan(5);
  116 |   });
  117 | 
  118 |   test("V1-04: Camera view presets (Front, Side, Top) move camera to distinct positions", async ({ page }) => {
  119 |     await page.goto("/");
  120 |     await waitForModelReady(page);
  121 | 
  122 |     const positions: Record<string, [number, number, number]> = {};
  123 |     for (const preset of ["front", "side", "top"] as const) {
> 124 |       await page.getByTestId(`cam-preset-${preset}`).click();
      |                                                      ^ Error: locator.click: Test timeout of 30000ms exceeded.
  125 |       await page.waitForTimeout(500);
  126 |       positions[preset] = await page.evaluate(() => window.__SCENE_DEBUG__!.getCameraPosition());
  127 |     }
  128 | 
  129 |     expect(dist3D(positions.front, positions.side)).toBeGreaterThan(0.15);
  130 |     expect(dist3D(positions.front, positions.top)).toBeGreaterThan(0.15);
  131 |     expect(dist3D(positions.side, positions.top)).toBeGreaterThan(0.15);
  132 |   });
  133 | });
```