/**
 * @param {{passes: boolean | null}[]} rows
 * @param {boolean} fill
 */
export function robustnessCaption(rows, fill) {
  const passing = rows.filter(row => row.passes === true).length;
  const count = rows.length;
  return `With blank-parent fill ${fill ? 'on' : 'off'}, ${passing} of ${count} matching ${count === 1 ? 'variant' : 'variants'} passed the preset tolerance.`;
}
