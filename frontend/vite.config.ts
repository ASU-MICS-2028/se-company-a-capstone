/// <reference types="vitest/config" />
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
