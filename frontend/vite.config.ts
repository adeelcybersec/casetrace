import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

const DJANGO = "http://127.0.0.1:8000";

export default defineConfig({
  plugins: [react(), tailwindcss()],
  // In development Django answers these addresses. In production it serves the screens too.
  server: { proxy: { "/api": DJANGO, "/_allauth": DJANGO, "/accounts": DJANGO } },
  test: { environment: "jsdom", globals: true },
});
