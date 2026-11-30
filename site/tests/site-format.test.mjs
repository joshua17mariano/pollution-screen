import assert from 'node:assert/strict';
import test from 'node:test';
import glossary from '../src/data/glossary.json' with { type:'json' };
import { companyMatchesSearch, formAShare, formatTickers, intensity, penaltyBands, percentile, pounds, revenue, samePlantChange, samePlantWindows } from '../src/lib/company-format.mjs';
import { robustnessCaption } from '../src/lib/robustness.mjs';

test('on-site pounds round to a grouped whole number', () => {
  assert.equal(pounds(12345.67),'12,346');
  assert.equal(pounds(0),'0');
});

test('revenue uses one decimal and the appropriate unit', () => {
  assert.equal(revenue(24.4e9),'$24.4 billion');
  assert.equal(revenue(24.4e6),'$24.4 million');
});

test('percentiles are integers with a dash for missing values', () => {
  assert.equal(percentile(83.56),'84');
  assert.equal(percentile(0),'0');
  assert.equal(percentile(null),'–');
});

test('intensity and Form A share keep the requested precision', () => {
  assert.equal(intensity(0.00999),'under 0.01');
  assert.equal(intensity(12.345),'12.3');
  assert.equal(formAShare(0.08423),'8.4%');
});

test('the glossary determines whether same-plant log ratios convert to percent change', () => {
  const windows = samePlantWindows(glossary.records.find(row=>row.term==='same-plant change').definition);
  assert.deepEqual(windows,{later:'2022 to 2024',earlier:'2019 to 2021'});
  assert.equal(samePlantChange(Math.log(1.24),windows),'+24.0%');
  assert.equal(samePlantChange(Math.log(0.8),windows),'−20.0%');
  assert.equal(samePlantChange(null,windows),'not available');
  assert.equal(samePlantChange(0.42,samePlantWindows('A different definition.')),'0.42 (log ratio)');
});

test('same-plant caps use inclusive thresholds before rounding', () => {
  const windows = { later:'2022 to 2024', earlier:'2019 to 2021' };
  const examples = [
    [Math.log(10),'10 times or more','10 times or more (+900.0%)'],
    [Math.log(9.999),'+899.9%','+899.9%'],
    [Math.log(0.1),'90 percent or more lower','90 percent or more lower (−90.0%)'],
    [Math.log(0.101),'−89.9%','−89.9%'],
    [Math.log(1.24),'+24.0%','+24.0%'],
  ];
  for (const [value, cell, detail] of examples) {
    assert.equal(samePlantChange(value, windows), cell);
    assert.equal(samePlantChange(value, windows, true), detail);
  }
});

test('penalty bands use plain labels and ascending thresholds', () => {
  assert.deepEqual(Object.values(penaltyBands),[
    'No penalty assessed','Under $10,000','$10,000 to under $100,000',
    '$100,000 to $1,000,000','Over $1,000,000',
  ]);
});

test('robustness caption reports the current rows and fill setting', () => {
  assert.equal(robustnessCaption([{passes:true},{passes:false},{passes:null}],true),
    'With blank-parent fill on, 1 of 3 matching variants passed the preset tolerance.');
  assert.equal(robustnessCaption([{passes:true}],false),
    'With blank-parent fill off, 1 of 1 matching variant passed the preset tolerance.');
  assert.equal(robustnessCaption([],false),
    'With blank-parent fill off, 0 of 0 matching variants passed the preset tolerance.');
});


test('ticker formatting agrees for zero, one, and several symbols', () => {
  assert.equal(formatTickers([]), 'Not shown');
  assert.equal(formatTickers(['AX']), 'AX');
  assert.equal(formatTickers(['AX', 'AX.B']), 'AX, AX.B');
});

test('company search looks at every symbol and both names', () => {
  const row = { display_name:'Example Co', name:'EXAMPLE CORPORATION', tickers:['AX', 'BX.B'] };
  assert.equal(companyMatchesSearch(row, ' ax '), true);
  assert.equal(companyMatchesSearch(row, 'bx.b'), true);
  assert.equal(companyMatchesSearch(row, 'corporation'), true);
  assert.equal(companyMatchesSearch(row, 'example co'), true);
  assert.equal(companyMatchesSearch(row, 'not shown'), false);
  assert.equal(companyMatchesSearch({ ...row, tickers:[] }, 'bx.b'), false);
});
