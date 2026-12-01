import { defineConfig } from 'vite';

// GitHub Pages: https://lbonil3.github.io/casas-mejicanos-visor3d/
// En Vercel o Netlify definir BASE_PATH=/ para servir desde la raíz.
export default defineConfig({
  base: process.env.BASE_PATH || '/casas-mejicanos-visor3d/',
  build: {
    outDir: 'dist',
    assetsDir: 'assets',
    sourcemap: false,
  },
  server: {
    host: '0.0.0.0',
    port: 5173,
  },
  preview: {
    host: '0.0.0.0',
    port: 4173,
  },
});
