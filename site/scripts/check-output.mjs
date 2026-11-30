import { readFileSync, readdirSync } from 'node:fs';
import { extname, resolve } from 'node:path';
import { gzipSync } from 'node:zlib';
import { load } from 'cheerio';

const root = resolve('dist');
const files = readdirSync(root, {recursive:true}).filter(path=>/\.(html|css|js)$/.test(path));
const text = path => readFileSync(resolve(root,path),'utf8');
const pages = ['index.html','results/index.html','companies/index.html','method/index.html','404.html'];
const externalDomains = ['sec.gov','epa.gov','mba.tuck.dartmouth.edu','doi.org','onlinelibrary.wiley.com','github.com'];
const url = /https?:\/\/[^\s"'\x60<>()\\]+/g;
const namespace = /^http:\/\/www\.w3\.org\/(?:1999\/(?:xhtml|xlink)|2000\/svg|XML\/1998\/namespace|2000\/xmlns\/)$/;
function allowedAnchor(value) {
  const u = new URL(value);
  return externalDomains.some(domain=>u.hostname===domain||u.hostname.endsWith('.'+domain));
}
function checkUrl(value, where, anchor=false) {
  if (anchor?allowedAnchor(value):namespace.test(value)) return;
  throw new Error(`Unexpected external URL in ${where}`);
}

for (const file of files) {
  if (!file.endsWith('.html')) {
    for (const match of text(file).matchAll(url)) checkUrl(match[0],file);
    continue;
  }
  const $=load(text(file));
  $('a[href]').each((_,el)=>{
    const href=$(el).attr('href');
    if (/^https?:/i.test(href)) checkUrl(href,file,true);
    else if (href.startsWith('//')) throw new Error(`Protocol-relative link in ${file}`);
    $(el).removeAttr('href');
  });
  $('#company-data').each((_,el)=>{
    const cards=JSON.parse($(el).text());
    for (const card of cards) {
      checkUrl(card.sec_filings_url,file,true);
      checkUrl(card.epa_tri_program_url,file,true);
    }
    $(el).remove();
  });
  for (const match of $.html().matchAll(url)) checkUrl(match[0],file);
}
console.log('External URL scan passed. Link targets and standard XML namespaces are the only external identifiers.');

const blocked = /\b(?:polluter|offender|dirty|clean|good|bad|best|worst)\b/i;
const extremes = /\b(?:dirtiest third|cleanest third|dirtiest-minus-cleanest)\b/gi;
const weights = [];
const titles = new Set();
const descriptions = new Set();
for (const file of pages) {
  const $ = load(text(file));
  if ($('html').attr('lang')!=='en'||$('h1').length!==1||!$('a.skip[href="#main"]').length||!$('footer').length) {
    throw new Error(`Landmarks or heading count differ in ${file}`);
  }
  const title = $('title').text();
  const description = $('meta[name="description"]').attr('content');
  if (!title || !description || titles.has(title) || descriptions.has(description)
      || $('meta[property="og:title"]').attr('content') !== title
      || $('meta[property="og:description"]').attr('content') !== description
      || !$('link[rel="icon"]').length || $('meta[property="og:image"]').length) {
    throw new Error(`Missing or duplicate page metadata in ${file}`);
  }
  titles.add(title);
  descriptions.add(description);
  if (!$('footer').text().includes('Not investment advice. Educational and analytical only. Results are historical simulation, not predictions.')) {
    throw new Error(`Required footer copy missing in ${file}`);
  }
  $('select, input').each((_,el)=>{
    const id=$(el).attr('id');
    if (!id||!$(`label[for="${id}"]`).length&&!$(el).closest('label').length) {
      throw new Error(`Unlabelled native control in ${file}`);
    }
  });
  let level=0;
  $('main h1, main h2, main h3, main h4, main h5, main h6').each((_,el)=>{
    const next=Number(el.tagName[1]);
    if (next>level+1) throw new Error(`Heading order skips a level in ${file}`);
    level=next;
  });
  const shown=$('body').clone();
  shown.find('script,style,[data-company-name]').remove();
  const content=shown.text();
  if (content.includes('\u2014')||blocked.test(content)) throw new Error(`Wording check failed in ${file}`);
  if (file.startsWith('companies') && [...content.matchAll(extremes)].length) throw new Error('Research wording on Companies.');

  const assets=new Set();
  function include(reference) {
    const id=reference.match(/(?:^|\/)(_astro\/[^?#]+)$/)?.[1];
    if (!id||assets.has(id)) return;
    assets.add(id);
    if (/\.(js|css)$/.test(id)) {
      for (const match of text(id).matchAll(/(?:["'`(])([^"'`()]+\.(?:woff2?|css|js))(?:["'`)])/gi)) {
        const asset = match[1].includes('_astro/') ? match[1] : `_astro/${match[1].replace(/^\.\//,'')}`;
        include(asset);
      }
    }
  }
  $('script[src],link[href]').each((_,el)=>include($(el).attr('src')||$(el).attr('href')));
  const bytes = suffix => [...assets].filter(asset=>suffix.includes(extname(asset))).reduce((n,asset)=>n+gzipSync(readFileSync(resolve(root,asset))).length,0);
  const data = $('script[type="application/json"]').toArray().reduce((n,element)=>n+Buffer.byteLength($(element).text()),0);
  const weight={page:file,js:bytes(['.js']),css:bytes(['.css']),fonts:bytes(['.woff2']),data};
  if (weight.js+weight.css+weight.fonts>=350000) throw new Error(`Code asset budget exceeded on ${file}`);
  if (!weight.fonts) throw new Error(`Self-hosted font assets were not found on ${file}`);
  if (!file.startsWith('companies')&&data>=150000) throw new Error(`Embedded results budget exceeded on ${file}`);
  if (file.startsWith('companies')!==Boolean($('#company-data').length)) throw new Error(`Company data loaded on wrong page: ${file}`);
  weights.push(weight);
}
console.log('Built wording, heading order, skip links, metadata and data isolation passed.');
for (const {page,js,css,fonts,data} of weights) console.log(`${page}: JS ${js}, CSS ${css}, fonts ${fonts} gzip; inline data ${data} raw`);
