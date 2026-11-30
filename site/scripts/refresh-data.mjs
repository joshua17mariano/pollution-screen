import { cpSync, mkdirSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { createHash } from 'node:crypto';

const from = resolve(process.argv[2] || '../energy-screener/exports/site_data');
const to = resolve('src/data');
const names = readdirSync(resolve(from, 'schemas')).filter(name => name.endsWith('.schema.json'));
const paths = names.flatMap(schema => [`schemas/${schema}`, schema.replace('.schema.json', '.json')]).sort();
mkdirSync(resolve(to, 'schemas'), { recursive: true });
const manifest = Object.fromEntries(paths.map(path => {
  cpSync(resolve(from, path), resolve(to, path));
  const hash = createHash('sha256').update(readFileSync(resolve(to, path))).digest('hex');
  return [path, hash];
}));
writeFileSync(resolve(to, 'MANIFEST.json'), JSON.stringify(manifest, null, 2) + '\n');
console.log(`Copied and hashed ${paths.length} research export files.`);
