/// <reference types="vitest/config" />
import http from 'node:http'
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  // `/api/...` goes to the backend with `/api` taken off, so the browser sees one address and needs no CORS.
  // TWEN_API_TARGET points it elsewhere (default: uvicorn on port 8000).
  server: {
    proxy: {
      '/api': {
        target: process.env.TWEN_API_TARGET ?? 'http://localhost:8000',
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api/, ''),
        // Experiment harness only (TWEN_API_TARGET is set by frontend/e2e): a new connection per request.
        // Node keeps proxy sockets alive by default, and a socket Toxiproxy dropped silently left a request
        // with no answer, holding the board's buttons for good (#13, 11 Dec). The board build is unchanged.
        ...(process.env.TWEN_API_TARGET ? { agent: new http.Agent({ keepAlive: false }) } : {}),
      },
    },
  },
  test: {
    environment: 'jsdom',
    globals: true,
    setupFiles: ['./src/test-setup.ts'],
    css: false,
  },
})
