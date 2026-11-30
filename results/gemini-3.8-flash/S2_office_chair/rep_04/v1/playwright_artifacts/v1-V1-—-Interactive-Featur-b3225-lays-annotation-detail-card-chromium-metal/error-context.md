# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: v1.spec.ts >> V1 — Interactive Feature Evolution Acceptance Tests >> V1-03: Clicking a 3D annotation hotspot displays annotation detail card
- Location: tests/v1.spec.ts:89:3

# Error details

```
Test timeout of 30000ms exceeded.
```

```
Error: locator.click: Test timeout of 30000ms exceeded.
Call log:
  - waiting for getByRole('button', { name: 'Contoured Seat' }).first()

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
        - button "Reset Camera" [ref=e52] [cursor=pointer]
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
  10  | async function waitForModelReady(page: Page) {
  11  |   await page.waitForFunction(
  12  |     () => Boolean(window.__SCENE_DEBUG__ && window.__SCENE_DEBUG__.isModelLoaded()),
  13  |     null,
  14  |     { timeout: 15_000 }
  15  |   );
  16  | }
  17  | 
  18  | test.describe("V1 — Interactive Feature Evolution Acceptance Tests", () => {
  19  |   test("V1-01: Color switcher updates ONLY target colorable nodes", async ({ page }) => {
  20  |     await page.goto("/");
  21  |     await waitForModelReady(page);
  22  | 
  23  |     await expect(page.getByTestId("color-switcher")).toBeVisible();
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
> 110 |       await hotspotByText.click();
      |                           ^ Error: locator.click: Test timeout of 30000ms exceeded.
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
  124 |       await page.getByTestId(`cam-preset-${preset}`).click();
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