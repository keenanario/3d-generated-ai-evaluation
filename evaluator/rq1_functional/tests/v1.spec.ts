import { test, expect, type Page } from "@playwright/test";
import { getActiveScenario } from "../scenarios.meta";

const scenario = getActiveScenario();

function dist3D(a: [number, number, number], b: [number, number, number]): number {
  return Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
}

async function waitForModelReady(page: Page) {
  await page.waitForFunction(
    () => Boolean(window.__SCENE_DEBUG__ && window.__SCENE_DEBUG__.isModelLoaded()),
    null,
    { timeout: 15_000 }
  );
}

test.describe("V1 — Interactive Feature Evolution Acceptance Tests", () => {
  test("V1-01: Color switcher updates ONLY target colorable nodes", async ({ page }) => {
    await page.goto("/");
    await waitForModelReady(page);

    await expect(page.getByTestId("color-switcher")).toBeVisible();

    const initialUntouchedColor = await page.evaluate(
      (node) => window.__SCENE_DEBUG__!.getNodeMaterialColor(node),
      scenario.untouchedNode
    );

    // Uji pergantian ke preset ke-2 dan ke-3
    for (const preset of scenario.colorPresets.slice(1)) {
      await page.getByTestId(`color-preset-${preset.id}`).click();
      await page.waitForTimeout(200);

      for (const targetNode of scenario.colorableNodes) {
        const actualHex = await page.evaluate(
          (node) => window.__SCENE_DEBUG__!.getNodeMaterialColor(node),
          targetNode
        );
        expect(actualHex?.toLowerCase(), `Node ${targetNode} failed to update color`).toBe(
          preset.hex.toLowerCase()
        );
      }

      // Pastikan node non-target tidak ikut berubah warna
      const currentUntouchedColor = await page.evaluate(
        (node) => window.__SCENE_DEBUG__!.getNodeMaterialColor(node),
        scenario.untouchedNode
      );
      expect(
        currentUntouchedColor,
        `Non-target node ${scenario.untouchedNode} should not change color`
      ).toBe(initialUntouchedColor);
    }
  });

  test("V1-02: Toggle annotations button shows and hides 3D annotations state", async ({ page }) => {
    await page.goto("/");
    await waitForModelReady(page);

    const toggleBtn = page.getByTestId("toggle-annotations-btn");
    await expect(toggleBtn).toBeVisible();

    const beforeToggle = await page.evaluate(() => window.__SCENE_DEBUG__!.getActiveAnnotations());
    const initialVisibleCount = beforeToggle.filter((a) => a.visible).length;

    // Klik pertama: ubah state visibilitas
    await toggleBtn.click();
    await page.waitForTimeout(250);

    const afterFirstClick = await page.evaluate(() => window.__SCENE_DEBUG__!.getActiveAnnotations());
    const expectedNodes = scenario.annotations.map((a) => a.targetNode);

    // Pastikan jika awalnya tersembunyi, sekarang semua targetNode terlihat
    if (initialVisibleCount === 0) {
      const visibleNodes = afterFirstClick.filter((a) => a.visible).map((a) => a.targetNode);
      for (const node of expectedNodes) {
        expect(visibleNodes).toContain(node);
      }
    }

    // Klik kedua: kembali ke state awal
    await toggleBtn.click();
    await page.waitForTimeout(250);
    const afterSecondClick = await page.evaluate(() => window.__SCENE_DEBUG__!.getActiveAnnotations());
    expect(afterSecondClick.filter((a) => a.visible).length).toBe(initialVisibleCount);
  });

  test("V1-03: Clicking a 3D annotation hotspot displays annotation detail card", async ({ page }) => {
    await page.goto("/");
    await waitForModelReady(page);

    // Pastikan anotasi aktif
    const initiallyVisible = await page.evaluate(() =>
      window.__SCENE_DEBUG__!.getActiveAnnotations().some((a) => a.visible)
    );
    if (!initiallyVisible) {
      await page.getByTestId("toggle-annotations-btn").click();
      await page.waitForTimeout(300);
    }

    const firstAnn = scenario.annotations[0];
    // Cari hotspot via data-testid atau tombol berlabel teks anotasi
    const hotspotById = page.getByTestId(`hotspot-${firstAnn.id}`);
    const hotspotByText = page.getByRole("button", { name: firstAnn.label }).first();

    if ((await hotspotById.count()) > 0) {
      await hotspotById.click();
    } else {
      await hotspotByText.click();
    }

    const detailCard = page.getByTestId("annotation-detail");
    await expect(detailCard).toBeVisible();
    expect((await detailCard.innerText()).trim().length).toBeGreaterThan(5);
  });

  test("V1-04: Camera view presets (Front, Side, Top) move camera to distinct positions", async ({ page }) => {
    await page.goto("/");
    await waitForModelReady(page);

    const positions: Record<string, [number, number, number]> = {};
    for (const preset of ["front", "side", "top"] as const) {
      await page.getByTestId(`cam-preset-${preset}`).click();
      await page.waitForTimeout(500);
      positions[preset] = await page.evaluate(() => window.__SCENE_DEBUG__!.getCameraPosition());
    }

    expect(dist3D(positions.front, positions.side)).toBeGreaterThan(0.15);
    expect(dist3D(positions.front, positions.top)).toBeGreaterThan(0.15);
    expect(dist3D(positions.side, positions.top)).toBeGreaterThan(0.15);
  });
});