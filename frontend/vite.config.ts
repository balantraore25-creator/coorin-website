/// <reference types="vitest/config" />
import react from "@vitejs/plugin-react"
import { defineConfig } from "vite"

export default defineConfig({
  plugins: [react()],
  server: {
    // En développement, /api est transmis au backend : même origine, donc cookies sans CORS
    proxy: {
      "/api": { target: "http://localhost:8000", changeOrigin: true },
    },
  },
  build: {
    sourcemap: false,
    rollupOptions: {
      output: {
        // Bibliothèques lourdes dans des fichiers séparés, mis en cache durablement
        manualChunks: {
          chakra: ["@chakra-ui/react", "@emotion/react"],
          state: ["@reduxjs/toolkit", "react-redux"],
        },
      },
    },
  },
  test: {
    environment: "node",
    include: ["src/**/*.test.ts"],
  },
})
