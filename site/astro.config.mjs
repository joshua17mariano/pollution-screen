import { defineConfig } from 'astro/config';
export default defineConfig({
  output: 'static',
  base: process.env.SITE_BASE || '/',
  build: { inlineStylesheets: 'never' },
  vite: { dev: { allowedHosts: true }, build: { assetsInlineLimit: 0 } }
});
