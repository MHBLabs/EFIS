import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./tests",
  workers: 1,
  timeout: 35000,
  use: {
    baseURL: process.env.EFIS_BASE_URL || "http://127.0.0.1:3000",
    launchOptions: { executablePath: process.env.CHROMIUM_PATH },
    viewport: { width: 1440, height: 980 },
  },
});
