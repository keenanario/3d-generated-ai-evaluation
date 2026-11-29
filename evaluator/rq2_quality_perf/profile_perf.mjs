import { chromium } from "playwright";
import fs from "node:fs";
import path from "node:path";
import { parseArgs } from "node:util";

const { values: args } = parseArgs({
  options: {
    url: { type: "string", default: "http://localhost:4173" },
    output: { type: "string", default: "perf_report.json" },
    duration: { type: "string", default: "15" }, // detik interaksi scripted
    "override-glb": { type: "string" }, // isi path ref.glb untuk Standard Asset Mode
    "require-glb": { type: "string" }, // Generated mode must load the expected asset, not the reference.
  },
});

function percentile(sortedArr, p) {
  if (sortedArr.length === 0) return null;
  const idx = (p / 100) * (sortedArr.length - 1);
  const lo = Math.floor(idx);
  const hi = Math.ceil(idx);
  if (lo === hi) return sortedArr[lo];
  return sortedArr[lo] + (sortedArr[hi] - sortedArr[lo]) * (idx - lo);
}

async function runProfiler() {
  const durationSec = Number(args.duration);
  const mode = args["override-glb"] ? "standard_asset" : "generated_asset";
  const overrideBytes = args["override-glb"]
    ? fs.readFileSync(path.resolve(args["override-glb"]))
    : null;

  const browser = await chromium.launch({
    headless: true,
    args: [
      "--use-gl=angle",
      "--use-angle=metal",
      "--enable-webgl",
      "--ignore-gpu-blocklist",
      "--enable-precise-memory-info",
    ],
  });

  const context = await browser.newContext({
    viewport: { width: 1280, height: 720 },
  });
  const page = await context.newPage();
  const cdp = await context.newCDPSession(page);
  await cdp.send("Performance.enable");

  // Standard Asset Mode: intercept request .glb dan sajikan ref.glb tanpa modifikasi file repo
  if (overrideBytes) {
    await page.route("**/*.glb", async (route) => {
      await route.fulfill({
        status: 200,
        contentType: "model/gltf-binary",
        body: overrideBytes,
      });
    });
  }

  // 1. Ukur Loading Time (dari goto hingga isModelLoaded() === true)
  let loadedExpectedGlb = false;
  if (args["require-glb"]) {
    page.on("response", (response) => {
      if (response.ok() && new URL(response.url()).pathname.endsWith(`/${args["require-glb"]}`)) {
        loadedExpectedGlb = true;
      }
    });
  }
  const loadStart = performance.now();
  await page.goto(args.url, { waitUntil: "domcontentloaded" });
  await page.waitForFunction(
    () => Boolean(window.__SCENE_DEBUG__ && window.__SCENE_DEBUG__.isModelLoaded()),
    null,
    { timeout: 20_000 }
  );
  if (args["require-glb"] && !loadedExpectedGlb) {
    throw new Error(`Viewer loaded without requesting ${args["require-glb"]}`);
  }
  const loadingTimeMs = performance.now() - loadStart;

  // Warmup 2 detik agar shader WebGL selesai compile & GC stabil
  await page.waitForTimeout(2000);

  const canvas = page.locator("canvas").first();
  const box = await canvas.boundingBox();
  if (!box) throw new Error("WebGL canvas not found.");
  const cx = box.x + box.width / 2;
  const cy = box.y + box.height / 2;

  // 2. Mulai perekaman frame timestamps (requestAnimationFrame) di dalam browser
  await page.evaluate(() => {
    window.__PERF_DELTAS__ = [];
    window.__PERF_RUNNING__ = true;
    let lastTs = performance.now();
    function tick(now) {
      if (!window.__PERF_RUNNING__) return;
      const dt = now - lastTs;
      lastTs = now;
      if (dt > 0 && dt < 2000) {
        window.__PERF_DELTAS__.push(dt);
      }
      requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
  });

  // Polling Peak Memory via Chrome DevTools Protocol setiap 500ms
  let peakJsHeapBytes = 0;
  const memTimer = setInterval(async () => {
    try {
      const { metrics } = await cdp.send("Performance.getMetrics");
      const heap = metrics.find((m) => m.name === "JSHeapUsedSize")?.value ?? 0;
      if (heap > peakJsHeapBytes) peakJsHeapBytes = heap;
    } catch {
      // Abaikan jika sesi sudah ditutup
    }
  }, 500);

  // 3. Scripted Interaction: orbit kontinu + zoom in/out selama durationSec
  const endTime = performance.now() + durationSec * 1000;
  let cycle = 0;
  while (performance.now() < endTime) {
    const dir = cycle % 2 === 0 ? 1 : -1;
    await page.mouse.move(cx, cy);
    await page.mouse.down();
    await page.mouse.move(cx + dir * 220, cy + (cycle % 3 - 1) * 40, { steps: 20 });
    await page.mouse.up();

    // Zoom in lalu zoom out
    await page.mouse.wheel(0, dir * -240);
    await page.waitForTimeout(150);
    cycle++;
  }

  // Hentikan perekaman
  clearInterval(memTimer);
  const frameDeltas = await page.evaluate(() => {
    window.__PERF_RUNNING__ = false;
    return window.__PERF_DELTAS__;
  });

  await browser.close();

  // 4. Hitung metrik statistik frame
  const sorted = [...frameDeltas].sort((a, b) => a - b);
  const p50FrameTime = percentile(sorted, 50);
  const p95FrameTime = percentile(sorted, 95);
  const p99FrameTime = percentile(sorted, 99);
  const meanFrameTime =
    sorted.length > 0 ? sorted.reduce((acc, v) => acc + v, 0) / sorted.length : null;

  const result = {
    mode,
    url: args.url,
    override_glb: args["override-glb"] ?? null,
    duration_sec: durationSec,
    total_frames: sorted.length,
    loading_time_ms: Number(loadingTimeMs.toFixed(2)),
    p95_frame_time_ms: p95FrameTime ? Number(p95FrameTime.toFixed(3)) : null,
    median_frame_time_ms: p50FrameTime ? Number(p50FrameTime.toFixed(3)) : null,
    p99_frame_time_ms: p99FrameTime ? Number(p99FrameTime.toFixed(3)) : null,
    median_fps: p50FrameTime ? Number((1000 / p50FrameTime).toFixed(2)) : null,
    mean_fps: meanFrameTime ? Number((1000 / meanFrameTime).toFixed(2)) : null,
    peak_memory_mb: Number((peakJsHeapBytes / (1024 * 1024)).toFixed(2)),
  };

  fs.mkdirSync(path.dirname(path.resolve(args.output)), { recursive: true });
  fs.writeFileSync(args.output, JSON.stringify(result, null, 2));
  console.log("[OK] RQ2 Performance Report:", result);
}

runProfiler().catch((err) => {
  console.error("[ERROR] Profiler failed:", err);
  process.exit(1);
});