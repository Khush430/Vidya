import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// `npm run build` writes the finished site into ../web, which `python3 server.py` serves.
// `npm run dev` runs a live-reloading dev server that forwards /api to the Python backend.
export default defineConfig({
  plugins: [react()],
  base: './',
  build: { outDir: '../web', emptyOutDir: true },
  server: { proxy: { '/api': 'http://127.0.0.1:8000' } },
});
