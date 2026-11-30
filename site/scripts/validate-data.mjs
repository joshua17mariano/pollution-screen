import { createHash } from 'node:crypto';
import { readFileSync, readdirSync } from 'node:fs';
import Ajv2020 from 'ajv/dist/2020.js';

const read = path => readFileSync(new URL(`../src/data/${path}`, import.meta.url));
const manifest = JSON.parse(read('MANIFEST.json'));
const files = readdirSync(new URL('../src/data/', import.meta.url)).filter(name => name.endsWith('.json') && name !== 'MANIFEST.json');
const schemas = readdirSync(new URL('../src/data/schemas/', import.meta.url)).map(name => `schemas/${name}`);
const inventory = [...files, ...schemas].sort();
if (JSON.stringify(inventory) !== JSON.stringify(Object.keys(manifest).sort())) throw new Error('Data manifest inventory differs from copied files.');
for (const path of inventory) {
  if (createHash('sha256').update(read(path)).digest('hex') !== manifest[path]) throw new Error(`SHA-256 mismatch in ${path}`);
}
const ajv = new Ajv2020({ allErrors: true, strict: false });
for (const path of files) {
  const check = ajv.compile(JSON.parse(read(`schemas/${path.replace(/\.json$/, '.schema.json')}`)));
  if (!check(JSON.parse(read(path)))) throw new Error(`${path} failed schema validation: ${ajv.errorsText(check.errors)}`);
}
const headline = JSON.parse(read('results_headline.json'));
const primary = headline.records.filter(row => row.series === 'T1' && row.scenario === 'primary' && row.fill_enabled === true);
if (primary.length !== 1 || primary[0].margin_annual_pct !== headline.margin_annual_pct ||
    primary[0].reference_annual_pct !== headline.reference_annual_pct) throw new Error('Locked headline thresholds differ.');
console.log(`Verified SHA-256 and schemas for ${files.length} data exports. Locked headline thresholds agree.`);

const config = JSON.parse(readFileSync(new URL('../src/site-config.json', import.meta.url)));
for (const key of ['siteName', 'contactOrReportUrl', 'repositoryUrl']) {
  if (typeof config[key] !== 'string' || !config[key].trim()) console.warn(`Site configuration placeholder unset: ${key}`);
}
