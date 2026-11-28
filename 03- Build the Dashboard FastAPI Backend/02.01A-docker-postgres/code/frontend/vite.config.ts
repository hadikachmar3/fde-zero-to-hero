// Configure the frontend development server, React/Tailwind plugins, and API proxy.
// Vite runs as development tooling; it does not run inside the finished browser page.
// Vite package: defineConfig provides typed development-server and build configuration.
import { defineConfig } from "vite";
// Vite React plugin: transform JSX/TSX and enable React Fast Refresh while editing.
import react from "@vitejs/plugin-react";
// Tailwind Vite plugin: generate CSS utilities from the class names used in the frontend.
import tailwindcss from "@tailwindcss/vite";

export default defineConfig({
  // Tailwind generates the CSS for utility classes used in our components.
  plugins: [react(), tailwindcss()],
  server: {
    host: "127.0.0.1",
    port: 5173,
    // Fail visibly if 5173 is occupied instead of silently changing the lecture URL.
    strictPort: true,
    // During development, forward browser /api requests to the Python backend.
    // This is HTTP proxying; database credentials never enter the frontend.
    proxy: {
      "/api": "http://127.0.0.1:8000",
    },
  },
});
