import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// `npm run dev` serves the editor on 5173 and forwards /api to the Python server (`ymirland-cli serve`, 127.0.0.1:8800).
export default defineConfig({
  plugins: [react()],
  server: { host: "127.0.0.1", port: 5173, proxy: { "/api": "http://127.0.0.1:8800" } },
  build: { outDir: "dist", emptyOutDir: true, chunkSizeWarningLimit: 1500 },
});
