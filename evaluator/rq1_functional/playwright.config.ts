import { defineConfig, devices } from "@playwright/test";

const APP_URL = process.env.APP_URL || "http://localhost:4173";

export default defineConfig({
  testDir: "./tests",
  timeout: 30_000,
  expect: { timeout: 10_000 },
  fullyParallel: false,
  workers: 1,
  retries: 0, // Wajib 0 agar Functional Pass Rate tidak bias
  reporter: [
    ["list"],
    ["json", { outputFile: process.env.REPORT_PATH || "test-results/rq1-report.json" }],
  ],
  use: {
    baseURL: APP_URL,
    viewport: { width: 1280, height: 720 },
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
    launchOptions: {
      args: [
        "--use-gl=angle",
        "--use-angle=metal",
        "--enable-webgl",
        "--ignore-gpu-blocklist",
      ],
    },
  },
  projects: [
    {
      name: "chromium-metal",
      use: { ...devices["Desktop Chrome"] },
    },
  ],
});