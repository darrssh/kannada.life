import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Dev: proxy API + studio actions to Django on :8000 (session auth, same-origin cookies).
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      "/api": "http://127.0.0.1:8000",
      "/studio": "http://127.0.0.1:8000",
    },
  },
});
