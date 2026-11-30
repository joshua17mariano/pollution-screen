const decimal = (digits, value) => new Intl.NumberFormat('en-US', {
  minimumFractionDigits: digits, maximumFractionDigits: digits
}).format(value).replace(/^-/, '−');

export function format(value, style = 'number') {
  if (value === null || value === undefined || value === 'NOT VERIFIED') return 'not verified';
  switch (style) {
    case 'pct': return decimal(2, value) + '%';
    case 'share': return decimal(1, value * 100) + '%';
    case 'signed': return (value > 0 ? '+' : '') + decimal(2, value) + '%';
    case 'decimal': return decimal(2, value);
    case 'pvalue': return decimal(3, value);
    case 'count': return new Intl.NumberFormat('en-US').format(value);
    case 'pp': return decimal(1, value) + ' percentage points';
    case 'short': return String(value).slice(0, 8);
    case 'tagDate': return String(value).match(/\d{4}-\d{2}-\d{2}$/)?.[0] || 'not verified';
    case 'month': return new Intl.DateTimeFormat('en-US', { year:'numeric', month:'short', timeZone:'UTC' }).format(new Date(value));
    case 'year': return String(value).slice(0, 4);
    case 'status': return value ? 'Yes' : 'No';
    default: return String(value);
  }
}
