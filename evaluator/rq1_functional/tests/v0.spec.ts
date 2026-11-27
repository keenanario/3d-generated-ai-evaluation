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

test.describe("V0 — Core 3D Viewer Acceptance Tests", () => {
  test("V0-01: Canvas renders without fatal runtime errors and loads 3D model", async ({ page }) => {
    const pageErrors: string[] = [];
    page.on("pageerror", (err) => pageErrors.push(err.message));

    await page.goto("/");
    await waitForModelReady(page);

    const canvas = page.locator("canvas").first();
    await expect(canvas).toBeVisible();
    const box = await canvas.boundingBox();
    expect(box).not.toBeNull();
    expect(box!.width).toBeGreaterThan(200);
    expect(box!.height).toBeGreaterThan(200);

    const lastError = await page.evaluate(() => window.__SCENE_DEBUG__?.getLastError());
    expect(lastError).toBeNull();
    expect(pageErrors).toEqual([]);
  });

  test("V0-02: Loaded GLB exposes all required structural node names", async ({ page }) => {
    await page.goto("/");
    await waitForModelReady(page);

    const loadedNodes = await page.evaluate(
      () => window.__SCENE_DEBUG__?.getLoadedNodeNames() ?? []
    );

    for (const nodeName of scenario.requiredNodes) {
      expect(loadedNodes, `Missing required GLB node: ${nodeName}`).toContain(nodeName);
    }
  });

  test("V0-03: Object information panel is visible and populated", async ({ page }) => {
    await page.goto("/");
    await waitForModelReady(page);

    const infoPanel = page.getByTestId("info-panel");
    await expect(infoPanel).toBeVisible();
    const text = (await infoPanel.innerText()).trim();
    expect(text.length).toBeGreaterThan(15);
  });

  test("V0-04: Orbit drag and wheel zoom move the Three.js camera", async ({ page }) => {
    await page.goto("/");
    await waitForModelReady(page);

    const canvas = page.locator("canvas").first();
    const box = (await canvas.boundingBox())!;
    const cx = box.x + box.width / 2;
    const cy = box.y + box.height / 2;

    const initialPos = await page.evaluate(() => window.__SCENE_DEBUG__!.getCameraPosition());

    // Simulasi Orbit (drag horizontal & vertikal)
    await page.mouse.move(cx, cy);
    await page.mouse.down();
    await page.mouse.move(cx + 120, cy - 50, { steps: 10 });
    await page.mouse.up();
    await page.waitForTimeout(300);

    const afterOrbitPos = await page.evaluate(() => window.__SCENE_DEBUG__!.getCameraPosition());
    expect(dist3D(initialPos, afterOrbitPos)).toBeGreaterThan(0.05);

    // Simulasi Zoom (mouse wheel)
    await page.mouse.move(cx, cy);
    await page.mouse.wheel(0, -300);
    await page.waitForTimeout(300);

    const afterZoomPos = await page.evaluate(() => window.__SCENE_DEBUG__!.getCameraPosition());
    expect(dist3D(afterOrbitPos, afterZoomPos)).toBeGreaterThan(0.02);
  });

  test("V0-05: Reset camera button restores default camera framing", async ({ page }) => {
    await page.goto("/");
    await waitForModelReady(page);

    const initialPos = await page.evaluate(() => window.__SCENE_DEBUG__!.getCameraPosition());

    // Geser kamera dulu lewat drag
    const canvas = page.locator("canvas").first();
    const box = (await canvas.boundingBox())!;
    await page.mouse.move(box.x + box.width / 2, box.y + box.height / 2);
    await page.mouse.down();
    await page.mouse.move(box.x + box.width / 2 + 150, box.y + box.height / 2 - 40, { steps: 10 });
    await page.mouse.up();
    await page.waitForTimeout(300);

    const movedPos = await page.evaluate(() => window.__SCENE_DEBUG__!.getCameraPosition());
    expect(dist3D(initialPos, movedPos)).toBeGreaterThan(0.05);

    // Klik Reset Camera
    await page.getByTestId("reset-camera-btn").click();
    await page.waitForTimeout(600); // beri jeda jika LLM pakai smooth transition

    const resetPos = await page.evaluate(() => window.__SCENE_DEBUG__!.getCameraPosition());
    expect(dist3D(initialPos, resetPos)).toBeLessThan(0.08);
  });

  test("V0-06: Asset load failure displays error fallback and retry button", async ({ page }) => {
    // Blokir request .glb untuk memicu ErrorBoundary
    await page.route("**/*.glb", (route) => route.abort("failed"));

    await page.goto("/");

    const errorFallback = page.getByTestId("error-fallback");
    const retryBtn = page.getByTestId("retry-btn");
    await expect(errorFallback).toBeVisible({ timeout: 10_000 });
    await expect(retryBtn).toBeVisible();

    const loaded = await page.evaluate(() => window.__SCENE_DEBUG__?.isModelLoaded() ?? false);
    expect(loaded).toBe(false);

    // Lepas blokir lalu klik Retry untuk menguji recovery
    await page.unroute("**/*.glb");
    await retryBtn.click();
    await waitForModelReady(page);
    await expect(errorFallback).toBeHidden();
  });

  test("V0-07: Layout is responsive without horizontal overflow on desktop and mobile", async ({ page }) => {
    const viewports = [
      { name: "desktop", width: 1280, height: 720 },
      { name: "mobile", width: 390, height: 844 },
    ];

    for (const vp of viewports) {
      await page.setViewportSize({ width: vp.width, height: vp.height });
      await page.goto("/");
      await waitForModelReady(page);

      const overflow = await page.evaluate(
        () => document.documentElement.scrollWidth - document.documentElement.clientWidth
      );
      expect(overflow, `Horizontal overflow detected on ${vp.name}`).toBeLessThanOrEqual(2);
      await expect(page.locator("canvas").first()).toBeVisible();
      await expect(page.getByTestId("reset-camera-btn")).toBeVisible();
    }
  });
});