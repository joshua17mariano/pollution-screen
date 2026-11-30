import { robustnessCaption } from '../src/lib/robustness.mjs';
import { readFileSync, existsSync } from 'node:fs';
import { load } from 'cheerio';
import { format } from '../src/lib/format.mjs';

const catalog = new Map();
const get = file => {
  if (!catalog.has(file)) catalog.set(file, JSON.parse(readFileSync(new URL(`../src/${file.startsWith('context/') ? '' : 'data/'}${file}.json`, import.meta.url))));
  return catalog.get(file);
};
let count = 0;
for (const page of ['index', 'results/index', 'companies/index', 'method/index']) {
  const path = `dist/${page}.html`;
  if (!existsSync(path)) continue;
  const $ = load(readFileSync(path, 'utf8'));
  $('[data-number]').each((_, el) => {
    const [file, key, style] = JSON.parse($(el).attr('data-number'));
    const [field, denominator] = key.split('|');
    const valueAt = path => path.split('.').reduce((obj, part) => obj?.[part], get(file));
    const value = key === 'countFill' || key === 'countFillPass'
      ? get(file).records.filter(row=>row.series==='T1'&&row.fill_enabled&&(key==='countFill'||row.passes_locked_margin)).length
      : denominator ? valueAt(field) / valueAt(field.replace(/[^.]+$/, denominator)) : valueAt(field);
    if (value === undefined || $(el).text() !== format(value, style)) throw new Error(`Numeric text disagrees with ${file}.${key}`);
    count++;
  });
}
if (!count) throw new Error('No traced numbers in built HTML.');
console.log(`Checked ${count} displayed values against copied exports.`);
const rows = file => get(file).records;
const primary = row => row.scenario === 'primary' && row.fill_enabled === true;
const t1 = rows('results_headline').find(row=>primary(row)&&row.series==='T1');
const secondary = rows('results_secondary').filter(row=>primary(row)&&['T2','T3','T4'].includes(row.series));
const variants = rows('results_robustness').filter(row=>row.series==='T1');
const placebo = rows('placebo_summary').find(primary);
const draws = rows('placebo_draws').filter(row=>row.fill_enabled);
const coverage = rows('coverage_by_formation').filter(primary);
const exits = rows('t5_summary').filter(row=>row.fill_enabled&&row.filing_table==='b6_exit_coverage');
const equal = (actual,expected) => {
  if (JSON.stringify(actual)!==JSON.stringify(expected)) throw new Error('Chart or directory payload does not match its frozen input.');
};
const interval = row => [row.annual_alpha_pct,row.ci_lower_pct,row.ci_upper_pct];
const values = plotted => [plotted.estimate,plotted.low,plotted.high];

let plots=0;
for (const path of ['dist/index.html','dist/results/index.html','dist/companies/index.html']) {
  if (!existsSync(path)) continue;
  const $ = load(readFileSync(path,'utf8'));
  $('[data-chart]').each((_,el)=>{
    const payload=JSON.parse($(el).find('script').text());
    switch ($(el).attr('data-chart')) {
      case 'interval':
        equal(payload.intervals.map(values),[interval(t1)]);
        equal([payload.tolerance,payload.reference],[t1.margin_annual_pct,t1.reference_annual_pct]);
        break;
      case 'forest':
        if ($(el).attr('id')==='variants-chart') {
          equal(payload.intervals.map(row=>[...values(row),row.family,row.fill,row.passes]),
            variants.map(row=>[...interval(row),row.scenario_family,row.fill_enabled,row.passes_locked_margin]));
          equal([payload.tolerance,payload.reference],[t1.margin_annual_pct,t1.reference_annual_pct]);
          equal($('#variant-caption').text(),robustnessCaption(variants.filter(row=>row.fill_enabled).map(row=>({passes:row.passes_locked_margin})),true));
        } else {
          equal(payload.intervals.map(row=>[...values(row),row.holm]),secondary.map(row=>[...interval(row),row.holm_p_value]));
        }
        break;
      case 'histogram':
        equal(draws.map(row=>row.draw),draws.map((_,i)=>i+1));
        equal(payload.values,draws.map(row=>row.annual_alpha_pct));
        equal([payload.low,payload.high,payload.observed],[placebo.percentile_2_5_pct,placebo.percentile_97_5_pct,t1.annual_alpha_pct]);
        break;
      case 'coverage':
        equal(payload.points.map(row=>[row.year,row.share]),
          coverage.map(row=>[Number(row.formation.slice(0,4)),row.U_priced_at_formation/row.comparison_set*100]));
        break;
      case 'exits':
        equal(payload.bars.map(row=>row.value),exits.map(row=>row.issuers));
        break;
      default: throw new Error('Unknown chart payload.');
    }
    plots++;
  });
  if ($('#company-data').length) equal(JSON.parse($('#company-data').text()),rows('cards_2025'));
}
console.log(`Checked ${plots} figure payloads and the Companies data against frozen exports.`);
