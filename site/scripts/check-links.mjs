import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { resolve } from 'node:path';
import { load } from 'cheerio';
import config from '../src/site-config.json' with { type: 'json' };

const base = (process.env.SITE_BASE || config.basePath).replace(/\/?$/, '/');
const host = new URL(process.env.SITE_URL || config.siteUrl);
const cssUrls = /url\(\s*(['"]?)([^)'"]+)\1\s*\)/g;
const jsImports = /(?:\bfrom\s*|\bimport\s*(?:\(\s*)?)["'](\.[^"']+\.js)["']/g;

function verify(root, prefix, standalone) {
  const documents = new Map();
  for (const file of readdirSync(root, { recursive: true }).filter(file => file.endsWith('.html'))) {
    const path = standalone ? file : file.replace(/(^|\/)index\.html$/, '$1');
    documents.set(prefix + path, load(readFileSync(resolve(root, file), 'utf8')));
  }
  if (documents.size !== 5) throw new Error(`Expected five pages in ${root}.`);

  const assets = new Set();
  let links = 0;
  let references = 0;
  function checkAsset(resource, path) {
    references++;
    if (resource.startsWith('data:')) {
      if (!standalone) throw new Error(`Unexpected embedded asset in ${path}.`);
      return;
    }
    const target = new URL(resource, new URL(path, host));
    if (standalone || target.origin !== host.origin || !target.pathname.startsWith(prefix)) {
      throw new Error(`Unexpected asset path from ${path}.`);
    }
    const file = resolve(root, decodeURIComponent(target.pathname.slice(prefix.length)));
    if (!existsSync(file)) throw new Error(`Missing asset: ${target.pathname}`);
    if (assets.has(target.pathname)) return;
    assets.add(target.pathname);
    if (file.endsWith('.css') || file.endsWith('.js')) {
      const isCss = file.endsWith('.css');
      for (const match of readFileSync(file, 'utf8').matchAll(isCss ? cssUrls : jsImports)) {
        checkAsset(match[isCss ? 2 : 1], target.pathname);
      }
    }
  }

  for (const [path, $] of documents) {
    for (const el of $('a[href]').toArray()) {
      const href = $(el).attr('href');
      const target = new URL(href, new URL(path, host));
      if (target.origin !== host.origin) continue;
      const destination = documents.get(target.pathname);
      if (!destination || (target.hash && !destination('[id]').toArray().some(node =>
        destination(node).attr('id') === decodeURIComponent(target.hash.slice(1))))) {
        throw new Error(`Broken internal link: ${path} to ${href}`);
      }
      links++;
    }
    for (const el of $('link[href], [src]').toArray()) {
      checkAsset($(el).attr('href') || $(el).attr('src'), path);
    }
    for (const el of $('style').toArray()) {
      for (const match of $(el).text().matchAll(cssUrls)) checkAsset(match[2], path);
    }
  }
  console.log(`${root}: ${links} internal links, ${references} asset references (${assets.size} distinct files) across ${documents.size} pages.`);
}

verify('dist', base, false);
verify('preview', '/', true);
