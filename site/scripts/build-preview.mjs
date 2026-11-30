import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { load } from 'cheerio';
import { rolldown } from 'rolldown';

const dist = resolve('dist');
const pages = [
  ['index.html', 'index.html', 'Overview'],
  ['results/index.html', 'results.html', 'Results'],
  ['companies/index.html', 'companies.html', 'Companies'],
  ['method/index.html', 'method.html', 'Method and data'],
];
const standalonePages = [...pages, ['404.html', '404.html']];
const read = (path) => readFile(resolve(dist, path), 'utf8');
const urlPattern = /https?:\/\/[^\s"'\x60<>()\\]+/gi;
const namespace = /^http:\/\/www\.w3\.org\/(?:1999\/(?:xhtml|xlink)|2000\/svg|XML\/1998\/namespace|2000\/xmlns\/)$/;
const asset = (url) => {
  const path = url.match(/(?:^|\/)(_astro\/[\w.-]+)$/)?.[1];
  if (!path) throw new Error('Expected a local Astro asset path.');
  return path;
};

async function inlineCss(path) {
  const css = await read(path);
  const urls = [...new Set([...css.matchAll(/url\(\s*(['"]?)([^)'"]+)\1\s*\)/g)].map(match => match[2]))];
  const embedded = new Map(await Promise.all(urls.map(async (url) => {
    const file = asset(url);
    const type = file.match(/\.(woff2?)$/)?.[1];
    if (!type) throw new Error('Unexpected CSS resource in preview.');
    const bytes = await readFile(resolve(dist, file));
    return [url, `data:font/${type};base64,${bytes.toString('base64')}`];
  })));
  return css.replace(/url\(\s*(['"]?)([^)'"]+)\1\s*\)/g, (_, _quote, url) => `url(${embedded.get(url)})`);
}

async function inlineScript(path) {
  const bundle = await rolldown({ input: resolve(dist, path) });
  try {
    const { output } = await bundle.generate({ format: 'iife', minify: true });
    if (output.length !== 1 || output[0].type !== 'chunk' || output[0].imports.length || output[0].dynamicImports.length) {
      throw new Error('Preview script did not bundle into one standalone script.');
    }
    return output[0].code.replace(/<\/script/gi, '<\\/script');
  } finally {
    await bundle.close();
  }
}

function verify($, output) {
  const inspection = load($.html());
  inspection('a[href]').each((_, link) => {
    const href = inspection(link).attr('href');
    if (/^https?:\/\//i.test(href)) inspection(link).removeAttr('href');
    else if (!/^(?:#|\.\/(?:index|results|companies|method|404)\.html(?:#|$)|mailto:)/.test(href)) {
      throw new Error(`Unexpected navigation target in ${output}.`);
    }
  });
  if (inspection('script[src], link[rel="stylesheet"], link[rel="modulepreload"], base').length) {
    throw new Error(`A resource was not embedded in ${output}.`);
  }
  for (const [url] of inspection.html().matchAll(urlPattern)) {
    if (!namespace.test(url)) throw new Error(`Unexpected HTTP URL in ${output}.`);
  }
}

const rendered = [];
for (const [input, output] of standalonePages) {
  const $ = load(await read(input));
  const navigation = $('header nav a');
  if (navigation.length !== pages.length) throw new Error('Unexpected main navigation.');
  const routes = new Map(pages.map(([, target, label], index) => {
    const link = navigation.eq(index);
    if (link.text() !== label) throw new Error('Unexpected main navigation label.');
    return [link.attr('href'), target];
  }));
  for (const link of $('a[href]').toArray()) {
    const href = $(link).attr('href');
    const [route, hash] = href.split('#', 2);
    if (routes.has(route)) $(link).attr('href', `./${routes.get(route)}${hash === undefined ? '' : '#' + hash}`);
  }
  for (const link of $('link[rel="stylesheet"]').toArray()) {
    const css = await inlineCss(asset($(link).attr('href')));
    $(link).replaceWith($('<style>').text(css));
  }
  for (const link of $('link[rel="icon"]').toArray()) {
    const href = $(link).attr('href');
    if (href?.split('/').at(-1) !== 'favicon.svg') throw new Error('Unexpected preview favicon.');
    const svg = await read('favicon.svg');
    $(link).attr('href', `data:image/svg+xml;base64,${Buffer.from(svg).toString('base64')}`);
  }
  $('link[rel="modulepreload"]').remove();
  for (const script of $('script[type="module"][src]').toArray()) {
    const code = await inlineScript(asset($(script).attr('src')));
    $(script).remove();
    $('body').append($('<script>').text(code));
  }
  const companyData = $('#company-data');
  if (companyData.length) {
    // Keep the SEC and EPA targets intact after JSON parsing, but out of HTML URL text.
    companyData.text(companyData.text().replace(/https?:\/\//g, match => match.replace(':', '\\u003a')));
  }
  $('head').prepend($('<meta>').attr({
    'http-equiv': 'Content-Security-Policy',
    content: "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; font-src data:; img-src data:",
  }));
  verify($, output);
  rendered.push([output, $.html()]);
}

await mkdir('preview', { recursive: true });
for (const [filename, html] of rendered) {
  await writeFile(resolve('preview', filename), html);
  console.log(`${filename}: ${Buffer.byteLength(html)} bytes`);
}
console.log(`Total: ${rendered.reduce((sum, [, html]) => sum + Buffer.byteLength(html), 0)} bytes. Standalone URL checks passed.`);
