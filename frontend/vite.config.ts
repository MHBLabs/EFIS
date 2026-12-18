import { defineConfig } from "vite";

export default defineConfig({
  server: {
    proxy: { "/api": { target: process.env.EFIS_API_TARGET || "http://127.0.0.1:3000" } },
    watch: { usePolling: !!process.env.EFIS_API_TARGET, interval: 500 },
  },
});
