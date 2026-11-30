import headline from '../data/results_headline.json';
import secondary from '../data/results_secondary.json';
import robustness from '../data/results_robustness.json';
import placebo from '../data/placebo_summary.json';
import draws from '../data/placebo_draws.json';
import coverage from '../data/coverage_by_formation.json';
import exits from '../data/t5_summary.json';
export { headline, secondary, robustness, placebo, draws, coverage, exits };

export type SourceRow = { file: string; index: number };
export type MeasuredCell = { file: string; key: string; value: unknown; style: string };
export type Cell = string | MeasuredCell;
export const measure = (file: string, key: string, value: unknown, style = 'number'): MeasuredCell =>
  ({ file, key, value, style });
export const rowMeasure = ({file,index}: SourceRow, key: string, value: unknown, style?: string) =>
  measure(file, `records.${index}.${key}`, value, style);
export const indexRows = <T>(file: string, rows: T[]) => rows.map((row,index) => ({...row,file,index}));

export const primary = indexRows('results_headline', headline.records).filter(r => r.scenario === 'primary' && r.fill_enabled);
export const t1 = primary.find(r => r.series === 'T1')!;
export const tests = indexRows('results_secondary', secondary.records)
  .filter(r => r.scenario === 'primary' && r.fill_enabled && ['T2','T3','T4'].includes(r.series));
export const t3 = tests.find(r => r.series === 'T3')!;
export const variants = indexRows('results_robustness', robustness.records).filter(r => r.series === 'T1');
export const families = [...new Set(variants.map(r => r.scenario_family))].sort();
export const placeboDefault = indexRows('placebo_summary', placebo.records).find(r => r.scenario === 'primary' && r.fill_enabled)!;
export const coverageRows = indexRows('coverage_by_formation', coverage.records).filter(r => r.scenario === 'primary' && r.fill_enabled);
export const exitRows = indexRows('t5_summary', exits.records).filter(r => r.filing_table === 'b6_exit_coverage');
export const headlineGuides = { tolerance: headline.margin_annual_pct, reference: headline.reference_annual_pct };
export const labels: Record<string,string> = {
  S:'Screened', U:'Baseline', T1:'Screened minus baseline', T2:'Improvers minus worsening group',
  T3:'Dirtiest minus cleanest third', T4:'With cases minus without cases'
};
const scenarios: Record<string,string> = {
  '2012_to_2018':'2012 to 2018 only','2019_to_2026':'2019 to 2026 only', at_least_3_plants:'Require at least three plants',
  division_merge:'Merge industry divisions', enforcement_lag_90:'90-day enforcement lag',
  exclude_gram_records:'Exclude gram records', exclude_moves_over_80:'Exclude stocks with price moves over 80%',
  form_a_at_most_25_pct:'Limit Form A share to 25%', identity_R5:'No date-based price hold-out',
  link_rule_b:'Start parent matching at the first filing', momentum_control:'Add a momentum factor',
  one_pound_floor:'Require at least one pound reported', primary:'Primary rules without the fill', quintiles:'Sort companies into fifths',
  strict_m3:'Require longer same-plant reporting history', survivorship_from_2017:'From the 2017 formation on',
  total_releases_m5:'Use total releases'
};
export const scenarioLabel = (key: string) => {
  const base = key.replace(/_no_fill$/, '');
  return scenarios[base] ?? base.replaceAll('_', ' ');
};
export const interval = (r: { annual_alpha_pct: number; ci_lower_pct: number; ci_upper_pct: number }, label: string) =>
  ({ label, estimate:r.annual_alpha_pct, low:r.ci_lower_pct, high:r.ci_upper_pct });
