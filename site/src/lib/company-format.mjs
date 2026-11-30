const whole = new Intl.NumberFormat('en-US', { maximumFractionDigits: 0 });
const money = new Intl.NumberFormat('en-US', {
  style:'currency', currency:'USD', minimumFractionDigits:1, maximumFractionDigits:1,
});
const significant = new Intl.NumberFormat('en-US', { minimumSignificantDigits:3, maximumSignificantDigits:3 });
const percent = new Intl.NumberFormat('en-US', { style:'percent', minimumFractionDigits:1, maximumFractionDigits:1 });
const changePercent = new Intl.NumberFormat('en-US', {
  style:'percent', minimumFractionDigits:1, maximumFractionDigits:1, signDisplay:'exceptZero',
});
const decimal = new Intl.NumberFormat('en-US', { minimumFractionDigits:2, maximumFractionDigits:2 });

/** @param {number} value */
export const pounds = value => whole.format(value);
/** @param {number} value */
export const revenue = value => value >= 1e9 ? `${money.format(value / 1e9)} billion` : `${money.format(value / 1e6)} million`;
/** @param {number | null} value */
export const percentile = value => value === null ? '–' : whole.format(value);
/** @param {number} value */
export const intensity = value => value < 0.01 ? 'under 0.01' : significant.format(value);
/** @param {number} value */
export const formAShare = value => percent.format(value);

/** @param {string} definition */
export function samePlantWindows(definition) {
  const window = '(\\d{4} to \\d{4})';
  const match = definition.match(new RegExp(`^Natural log of the ratio of mean on-site pounds in ${window} to mean pounds in ${window} for the same qualifying plants\\.$`, 'i'));
  return match ? { later:match[1], earlier:match[2] } : null;
}

/**
 * @param {number | null} logRatio
 * @param {ReturnType<typeof samePlantWindows>} windows
 * @param {boolean} [includePercentage]
 */
export function samePlantChange(logRatio, windows, includePercentage = false) {
  if (logRatio === null) return 'not available';
  if (!windows) return `${decimal.format(logRatio).replace(/^-/, '−')} (log ratio)`;

  const percentage = changePercent.format(Math.expm1(logRatio)).replace(/^-/, '−');
  // Compare before rounding and in log space so the exact multipliers are inclusive.
  const cap = logRatio >= Math.log(10) ? '10 times or more'
    : logRatio <= Math.log(0.1) ? '90 percent or more lower' : null;
  if (!cap) return percentage;
  return includePercentage ? `${cap} (${percentage})` : cap;
}

export const penaltyBands = Object.freeze({
  'no penalty assessed':'No penalty assessed',
  'under 10000':'Under $10,000',
  '10000 to under 100000':'$10,000 to under $100,000',
  '100000 to 1000000':'$100,000 to $1,000,000',
  'over 1000000':'Over $1,000,000',
});

export const missingTickerNote = 'Not found in SEC ticker data. The company may still be listed.';

/** @param {string[]} symbols */
export function formatTickers(symbols) {
  return symbols.length ? symbols.join(', ') : 'Not shown';
}

/**
 * @param {{display_name: string, name: string, tickers: string[]}} company
 * @param {string} query
 */
export function companyMatchesSearch(company, query) {
  const term = query.trim().toLowerCase();
  return [company.display_name, company.name, ...company.tickers]
    .some(value => value.toLowerCase().includes(term));
}
