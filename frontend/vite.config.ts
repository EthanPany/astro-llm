import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Dev proxies /api to the FastAPI backend; production serves the built dist from
// FastAPI directly, so the same relative /api paths work in both modes.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      "/api": {
        target: process.env.VITE_API_BASE || "http://localhost:8000",
        changeOrigin: true,
      },
    },
  },
  build: {
    outDir: "dist",
    sourcemap: false,
  },
});
