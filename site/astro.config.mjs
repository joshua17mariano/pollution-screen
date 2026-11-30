import { defineConfig } from 'astro/config';
import config from './src/site-config.json' with { type: 'json' };
export default defineConfig({
  output: 'static',
  site: process.env.SITE_URL || config.siteUrl,
  base: process.env.SITE_BASE || config.basePath,
  build: { inlineStylesheets: 'never' },
  vite: { dev: { allowedHosts: true }, build: { assetsInlineLimit: 0 } }
});
