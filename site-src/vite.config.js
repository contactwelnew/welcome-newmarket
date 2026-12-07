import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import fs from 'node:fs';
import path from 'node:path';

const MIME_TYPES = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.webp': 'image/webp',
  '.ico': 'image/x-icon',
};

function serveWebsiteStatic() {
  const websiteDir = path.resolve(__dirname, '..', 'website');
  return {
    name: 'serve-website-static',
    configureServer(server) {
      server.middlewares.use((req, res, next) => {
        const cleanUrl = (req.url || '/').split('?')[0].split('#')[0];
        if (!cleanUrl || cleanUrl === '/') return next();
        const relPath = cleanUrl.replace(/^\/+/, '');
        const candidate = path.resolve(websiteDir, relPath);
        if (!candidate.startsWith(websiteDir)) return next();
        let filePath = candidate;
        if (fs.existsSync(filePath) && fs.statSync(filePath).isDirectory()) {
          filePath = path.join(filePath, 'index.html');
        }
        if (fs.existsSync(filePath) && fs.statSync(filePath).isFile()) {
          const ext = path.extname(filePath).toLowerCase();
          res.setHeader('Content-Type', MIME_TYPES[ext] || 'application/octet-stream');
          fs.createReadStream(filePath).pipe(res);
          return;
        }
        next();
      });
    },
  };
}

export default defineConfig({
  plugins: [serveWebsiteStatic(), react()],
  build: {
    rollupOptions: {
      output: {
        manualChunks(id) {
          if (!id.includes('node_modules')) return undefined;
          if (id.includes('@supabase/')) return 'vendor-supabase';
          if (id.includes('lucide-react')) return 'vendor-icons';
          if (id.includes('node_modules/leaflet/') || id.includes('node_modules\\leaflet\\')) return 'vendor-leaflet';
          return undefined;
        },
      },
    },
  },
  test: {
    environment: 'happy-dom',
    globals: true
  },
  server: {
    port: 3000,
    open: false
  }
});