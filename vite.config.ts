import { defineConfig } from 'vite';

export default defineConfig({
  publicDir: 'public',
  assetsInclude: ['**/*.glsl'],
  build: {
    outDir: 'dist',
    assetsDir: 'chunks',
    sourcemap: false,
    target: 'es2020',
    rollupOptions: {
      output: {
        manualChunks: {
          three: ['three']
        }
      }
    }
  },
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true
      }
    }
  }
});
