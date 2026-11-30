import { Buffer } from 'node:buffer';
import process from 'node:process';
import { spawn } from 'node:child_process';
import { mkdir, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { extname, resolve } from 'node:path';
import siteConfig from '../src/site-config.json' with { type: 'json' };
import { setTimeout as delay } from 'node:timers/promises';
import { pathToFileURL } from 'node:url';

const production = process.argv.includes('--production');
const loopback = production || process.argv.includes('--loopback');
const fiveF = process.argv.includes('--5f');
const fiveG = process.argv.includes('--5g');
const fiveH = process.argv.includes('--5h');
const fiveJ = process.argv.includes('--5j');
const fiveK = process.argv.includes('--5k');
const base = siteConfig.basePath;
const routes = { index: '', results: 'results/', companies: 'companies/', method: 'method/', '404': '404.html' };
const mimeTypes = {
  '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript',
  '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.woff': 'font/woff', '.txt': 'text/plain',
};
const server = loopback ? createServer(async (request, response) => {
  if (request.method !== 'GET') {
    response.writeHead(405).end();
    return;
  }
  let file, status = 200;
  if (production && request.url.startsWith(base)) {
    const path = request.url.slice(base.length);
    if (Object.values(routes).includes(path)) file = path.endsWith('.html') ? path : path + 'index.html';
    else if (/^(?:_astro\/[\w.-]+\.(?:css|js|woff2?)|favicon\.svg|robots\.txt)$/.test(path)) file = path;
    else {
      file = '404.html';
      status = 404;
    }
  } else if (!production && /^\/(?:index|results|companies|method|404)\.html$/.test(request.url)) {
    file = request.url.slice(1);
  }
  try {
    if (!file) throw new Error('Unexpected capture path.');
    const bytes = await readFile(resolve(production ? 'dist' : 'preview', file));
    response.writeHead(status, { 'Content-Type': mimeTypes[extname(file)] }).end(bytes);
  } catch {
    response.writeHead(404).end();
  }
}) : null;
if (server) {
  await new Promise((resolve, reject) => server.once('error', reject).listen(0, 'localhost', resolve));
}
const origin = server && `http://localhost:${server.address().port}`;

const profile = await mkdtemp(resolve(tmpdir(), 'pollution-preview-chromium-'));
const browser = spawn('chromium', [
  '--headless', '--no-sandbox', '--no-first-run', '--disable-background-networking',
  '--disable-component-update', '--disable-sync', '--no-proxy-server',
  '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE localhost', '--remote-debugging-pipe',
  `--user-data-dir=${profile}`, 'about:blank',
], { stdio: ['ignore', 'ignore', 'pipe', 'pipe', 'pipe'] });
const exited = new Promise(resolve => browser.once('close', resolve));
const pending = new Map();
const exceptions = [];
let serial = 0, buffer = '', errors = '', session;
browser.stderr.setEncoding('utf8').on('data', text => { errors = (errors + text).slice(-12000); });
browser.stdio[3].on('error', () => {});
function stop(error) {
  for (const request of pending.values()) {
    clearTimeout(request.timer);
    request.reject(error);
  }
  pending.clear();
}
browser.on('error', stop);
browser.on('close', (code, signal) => stop(new Error(`Chromium closed (${code ?? signal})\n${errors.trim()}`)));
browser.stdio[4].setEncoding('utf8').on('data', chunk => {
  buffer += chunk;
  for (let end = buffer.indexOf('\0'); end >= 0; end = buffer.indexOf('\0')) {
    const message = JSON.parse(buffer.slice(0, end));
    buffer = buffer.slice(end + 1);
    if (message.method === 'Fetch.requestPaused') {
      const { requestId, request } = message.params;
      const permitted = request.url.startsWith(origin + (production ? base : '/'));
      const action = permitted ? command('Fetch.continueRequest', { requestId })
        : command('Fetch.failRequest', { requestId, errorReason: 'BlockedByClient' });
      action.catch(error => stop(error));
    }
    if (message.method === 'Runtime.exceptionThrown') exceptions.push(message.params.exceptionDetails);
    if (!message.id || !pending.has(message.id)) continue;
    const request = pending.get(message.id);
    pending.delete(message.id);
    clearTimeout(request.timer);
    if (message.error) request.reject(new Error(message.error.message));
    else request.resolve(message.result);
  }
});
function command(method, params = {}, sessionId = session) {
  const id = ++serial;
  return new Promise((resolve, reject) => {
    const timer = setTimeout(() => {
      pending.delete(id);
      reject(new Error(`Timed out waiting for ${method}.\n${errors.trim()}`));
    }, 15000);
    pending.set(id, { resolve, reject, timer });
    browser.stdio[3].write(JSON.stringify({ id, method, params, sessionId }) + '\0');
  });
}
async function evaluate(expression) {
  const result = await command('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });
  if (result.exceptionDetails) throw new Error(result.exceptionDetails.exception?.description || result.exceptionDetails.text);
  return result.result.value;
}
async function waitFor(expression, label) {
  for (let attempt = 0; attempt < 80; attempt++) {
    if (exceptions.length) throw new Error(exceptions[0].exception?.description || exceptions[0].text);
    if (await evaluate(expression)) return;
    await delay(75);
  }
  throw new Error(`Preview did not reach the expected state: ${label}.`);
}
async function open(page, width, color, hash = '', route = routes[page]) {
  exceptions.length = 0;
  await command('Emulation.setDeviceMetricsOverride', { width, height: 900, deviceScaleFactor: 1, mobile: false });
  await command('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: color }] });
  const path = production ? base + route : '/' + page + '.html';
  const url = (loopback ? origin + path : pathToFileURL(resolve('preview', page + '.html')).href) + hash;
  const navigation = await command('Page.navigate', { url });
  if (navigation.errorText) throw new Error(navigation.errorText);
  await waitFor(`location.href === ${JSON.stringify(url)} && document.readyState === 'complete'`, page);
  const charts = { index: 1, results: 6 }[page];
  if (charts) await waitFor(`document.querySelectorAll('.chart-output svg').length === ${charts}`, 'rendered figures');
  if (page === 'companies') await waitFor("document.querySelectorAll('#company-rows .company-button').length > 0", 'company table');
  await evaluate('document.fonts.ready.then(() => true)');
  await waitFor(`matchMedia('(prefers-color-scheme: ${color})').matches`, 'color scheme');
  if (!await evaluate("document.fonts.check('500 32px Newsreader') && document.fonts.check('400 16px Public Sans')")) {
    throw new Error('Embedded preview fonts did not load.');
  }
  if (page === 'index') {
    const heading = await evaluate(`(() => {
      const style = getComputedStyle(document.querySelector('h1'));
      return { face: style.fontFamily, size: parseFloat(style.fontSize), line: parseFloat(style.lineHeight) };
    })()`);
    const size = width === 390 ? 32 : 44;
    if (!heading.face.includes('Newsreader') || heading.size !== size || Math.abs(heading.line / size - 1.12) > 0.001) {
      throw new Error('Overview heading does not match the specified Newsreader scale.');
    }
  }
}
async function capture(filename, width, full = true) {
  const { cssContentSize } = await command('Page.getLayoutMetrics');
  const options = { format: 'png', captureBeyondViewport: Boolean(full) };
  if (full) options.clip = typeof full === 'object' ? full : { x: 0, y: 0, width, height: Math.ceil(cssContentSize.height), scale: 1 };
  const { data } = await command('Page.captureScreenshot', options);
  const screenshot = Buffer.from(data, 'base64');
  await writeFile(resolve('docs/screens', filename + '.png'), screenshot);
  console.log(`${filename}.png: ${screenshot.length} bytes`);
}
async function press(key, code, windowsVirtualKeyCode) {
  const params = { key, code, windowsVirtualKeyCode };
  await command('Input.dispatchKeyEvent', { type: 'keyDown', ...params, text: key === 'Enter' ? '\r' : key === ' ' ? ' ' : undefined });
  await command('Input.dispatchKeyEvent', { type: 'keyUp', ...params });
}

const groupTitles = ['Identity', 'Pollution', 'Same plants', 'Enforcement', 'Financial', 'Data flags'];
async function verifyPanel() {
  await waitFor(`(() => {
    const panel = document.querySelector('#company-detail');
    const headings = [...panel.querySelectorAll('h4')].map(heading => heading.textContent);
    const style = getComputedStyle(panel);
    return !panel.hidden && JSON.stringify(headings) === ${JSON.stringify(JSON.stringify(groupTitles))}
      && style.position === 'static' && style.overflowY === 'visible' && style.maxHeight === 'none';
  })()`, 'all six detail groups in normal page flow');
}
async function openSelectedCompany() {
  await evaluate("document.querySelector('#company-rows .company-button').focus()");
  await press('Enter', 'Enter', 13);
  await verifyPanel();
}
async function findCompany(predicate) {
  await evaluate(`(() => {
    const rows = JSON.parse(document.querySelector('#company-data').textContent);
    const row = rows.find(row => ${predicate});
    if (!row) throw new Error('No matching record in the frozen export.');
    const search = document.querySelector('#company-search');
    search.value = row.display_name;
    search.dispatchEvent(new Event('input', { bubbles:true }));
  })()`);
  await openSelectedCompany();
}
async function captureDetail(filename, width) {
  const clip = await evaluate(`(() => {
    const panel = document.querySelector('#company-detail');
    const start = document.querySelector('${width===390 ? '.selected-company' : '.company-controls'}');
    start.scrollIntoView({ block:'start' });
    const y = Math.floor(start.getBoundingClientRect().top + scrollY - 12);
    const bottom = panel.getBoundingClientRect().bottom + scrollY;
    const height = Math.ceil(bottom - y + 16);
    return {x:0, y, width:${width}, height, scale:1};
  })()`);
  await capture(filename, width, clip);
}

async function captureFiveF() {
  await open('companies', 1280, 'light');
  await waitFor(`(() => {
    const controls = [...document.querySelectorAll('.company-controls > label')];
    return controls.length === 4 && new Set(controls.map(control => control.offsetTop)).size === 1;
  })()`, 'all four controls on one row');
  await evaluate(`(() => {
    const select = document.querySelector('#company-industry');
    const longest = [...select.options].reduce((a,b) => a.text.length > b.text.length ? a : b);
    select.value = longest.value;
    select.dispatchEvent(new Event('change', {bubbles:true}));
  })()`);
  await waitFor(`(() => {
    const value = document.querySelector('#company-industry-value');
    const range = document.createRange();
    range.selectNodeContents(value);
    const availableRight = value.getBoundingClientRect().right - 25;
    return value.textContent === document.querySelector('#company-industry').selectedOptions[0].text
      && [...range.getClientRects()].every(rect => rect.right <= availableRight);
  })()`, 'longest industry label fits without truncation');
  await evaluate(`(() => {
    const select = document.querySelector('#company-industry');
    select.selectedIndex = 0;
    select.dispatchEvent(new Event('change', {bubbles:true}));
    select.focus();
  })()`);
  await press('ArrowDown', 'ArrowDown', 40);
  await waitFor("document.querySelector('#company-industry').selectedIndex === 1", 'first industry selected');
  await openSelectedCompany();
  await waitFor(`(() => {
    const table = document.querySelector('.company-list .table-scroll');
    const heading = table.querySelectorAll('thead th');
    const ticker = document.querySelector('#company-rows [data-label="Ticker"]');
    return table.scrollWidth === table.clientWidth && heading[0].offsetWidth >= 120
      && getComputedStyle(heading[3]).whiteSpace === 'nowrap'
      && getComputedStyle(heading[6]).overflowWrap === 'normal'
      && getComputedStyle(ticker).whiteSpace === 'normal';
  })()`, 'readable company, ticker, and percentile columns');
  await captureDetail('companies-1280-industry-full-detail', 1280);

  await open('companies', 1280, 'light');
  await findCompany('row.cases_total > 0');
  await waitFor(`[...document.querySelectorAll('#company-facts table tbody td')].some(cell => Number(cell.textContent.replaceAll(',', '')) > 0)`, 'positive enforcement case count');
  await captureDetail('companies-1280-enforcement-detail', 1280);

  await open('companies', 1280, 'light');
  await findCompany('row.same_plant_change.log_ratio >= Math.log(10)');
  await waitFor(`document.querySelector('.selected-company [data-label="Same-plant change"]').textContent === '10 times or more'
    && document.querySelector('#company-facts').textContent.includes('10 times or more (+')`, 'capped table value and uncapped detail percentage');
  await captureDetail('companies-1280-capped-change-detail', 1280);

  await open('companies', 390, 'light');
  await findCompany('row.same_plant_change.log_ratio === null && row.tickers.length === 0');
  await waitFor(`!!document.querySelector('.selected-company + .mobile-company-detail #company-detail')
    && document.querySelector('.selected-company [data-label="Ticker"]').textContent === 'Not shown'
    && document.querySelector('.selected-company [data-label="Same-plant change"]').textContent === 'n/a'`, 'all detail groups below the selected mobile row with missing data');
  await captureDetail('companies-390-inline-detail', 390);

  await open('results', 1280, 'light');
  await waitFor(`(() => {
    const notes = document.querySelector('#secondary .fig-source').textContent;
    const caption = document.querySelector('#secondary figcaption').textContent;
    return notes.includes('Holm-adjusted p: dirtiest minus cleanest third 0.40; improvers 0.73; enforcement 0.73')
      && caption.includes('Holm-adjusted p of 0.40.')
      && document.querySelector('#robustness table').textContent.includes('No date-based price hold-out');
  })()`, 'Holm wording, decimal precision and robustness label');
  await capture('results-1280-light', 1280);
  console.log('5f browser checks passed.');
}

async function captureFiveG() {
  await open('companies', 1280, 'light');
  await evaluate(`(() => {
    const select = document.querySelector('#company-industry');
    const food = [...select.options].find(option => option.text.includes('Food and Kindred Products'));
    select.value = food.value;
    select.dispatchEvent(new Event('change', { bubbles:true }));
  })()`);
  await waitFor(`(() => {
    const selected = document.querySelector('#company-industry');
    const food = JSON.parse(document.querySelector('#company-data').textContent).filter(row => row.group_key === selected.value);
    const visible = [...document.querySelectorAll('#company-rows > tr')];
    return visible.length === food.length
      && visible.some(row => row.querySelector('[data-label="Ticker"]').textContent.includes(', '))
      && visible.every(row => {
        const card = food.find(card => card.display_name === row.querySelector('button').textContent);
        return card && row.querySelector('[data-label="Ticker"]').textContent === (card.tickers.join(', ') || 'Not shown');
      });
  })()`, 'Food industry listing and comma-separated symbols');
  await capture('companies-1280-food-tickers', 1280);
  await evaluate(`(() => {
    const group = document.querySelector('#company-industry').value;
    const rows = JSON.parse(document.querySelector('#company-data').textContent);
    const card = rows.find(row => row.group_key === group && row.tickers.length > 1);
    const search = document.querySelector('#company-search');
    search.value = card.tickers[1].toLowerCase();
    search.dispatchEvent(new Event('input', { bubbles:true }));
  })()`);
  await openSelectedCompany();
  await waitFor(`(() => {
    const ticker = [...document.querySelectorAll('#company-facts dt')].find(term => term.textContent === 'Ticker');
    const symbols = ticker.nextElementSibling.textContent;
    return symbols.includes(', ') && symbols === document.querySelector('.selected-company [data-label="Ticker"]').textContent
      && symbols.toLowerCase().split(', ').includes(document.querySelector('#company-search').value);
  })()`, 'alternate-symbol search and detail list');

  await open('companies', 390, 'light');
  await findCompany('row.tickers.length === 0');
  await waitFor(`(() => {
    const ticker = [...document.querySelectorAll('#company-facts dt')].find(term => term.textContent === 'Ticker');
    return !!document.querySelector('.selected-company + .mobile-company-detail #company-detail')
      && ticker?.nextElementSibling.firstElementChild.firstChild.textContent === 'Not shown'
      && document.querySelector('.selected-company [data-label="Ticker"]').textContent === 'Not shown';
  })()`, 'matching mobile ticker text with no symbol');
  await captureDetail('companies-390-symbol-not-shown', 390);
  console.log('5g browser ticker checks passed.');
}

async function selectIndustry(label) {
  await evaluate(`(() => {
    const control = document.querySelector('#company-industry');
    const option = [...control.options].find(item => item.text.includes(${JSON.stringify(label)}));
    control.value = option.value;
    control.dispatchEvent(new Event('change', {bubbles:true}));
  })()`);
  await waitFor(`document.querySelector('#company-industry-value').textContent.includes(${JSON.stringify(label)})`, 'industry selection');
}

async function captureFiveH() {
  for (const [label, filename, detail] of [
    ['Food and Kindred Products', 'companies-1280-food-5h', false],
    ['Petroleum Refining and Related Industries', 'companies-1280-petroleum-detail-5h', true],
  ]) {
    await open('companies', 1280, 'light');
    await selectIndustry(label);
    if (detail) await openSelectedCompany();
    await waitFor(`(() => {
      const heading = document.querySelector('.same-plant-heading').parentNode;
      const range = document.createRange();
      range.selectNodeContents(heading);
      return new Set([...range.getClientRects()].filter(rect => rect.width > 0).map(rect => Math.round(rect.top))).size <= 2;
    })()`, 'same-plant header spans at most two lines');
    if (detail) await captureDetail(filename, 1280);
    else await capture(filename, 1280);
  }
  await open('companies', 1280, 'light');
  await findCompany('row.same_plant_change.log_ratio === null');
  await waitFor(`(() => {
    const cell = document.querySelector('.selected-company [data-label="Same-plant change"]');
    return cell.textContent === 'n/a' && cell.title === 'Same-plant change is not available'
      && [...document.querySelectorAll('#company-facts dd')].some(item => item.textContent === 'not available');
  })()`, 'short table value, tooltip and unchanged detail');
  console.log('5h browser checks passed.');
}

async function captureFiveJ() {
  await open('method', 1280, 'light');
  await waitFor(`(() => {
    const link = document.querySelector('a[href="https://www.sec.gov/files/company_tickers_exchange.json"]');
    const row = link?.closest('tr');
    return row?.textContent.includes('SEC company ticker and exchange list') && row.textContent.includes('not verified');
  })()`, 'new SEC fallback source row');
  await open('companies', 1280, 'light');
  await selectIndustry('Petroleum Refining and Related Industries');
  await openSelectedCompany();
  await captureDetail('companies-1280-petroleum-detail-5j', 1280);
  console.log('5j browser checks passed.');
}

async function captureFiveK() {
  await open('index', 1280, 'light');
  await open('results', 1280, 'light');
  const initial = await evaluate("document.querySelector('#variant-status').textContent");
  await evaluate("document.querySelector('#blank-parent-fill').click()");
  await waitFor(`document.querySelector('#variant-status').textContent !== ${JSON.stringify(initial)}`, 'robustness toggle');
  await open('companies', 1280, 'light');
  await selectIndustry('Petroleum Refining and Related Industries');
  await evaluate(`[...document.querySelectorAll('#company-rows > tr')].find(row =>
    row.querySelector('[data-label="Ticker"]')?.textContent === 'Not shown').querySelector('button').focus()`);
  await press('Enter', 'Enter', 13);
  await verifyPanel();
  await waitFor(`(() => {
    const expected = 'Not found in SEC ticker data. The company may still be listed.';
    const ticker = document.querySelector('.selected-company [data-label="Ticker"]');
    const identity = document.querySelector('#company-facts section:first-child');
    const reports = ['#report-data-link', '#company-links li:last-child a', 'footer a:last-child']
      .map(selector => document.querySelector(selector)?.href);
    return ticker.title === expected && identity.textContent.includes(expected)
      && reports.every(href => href === ${JSON.stringify(siteConfig.contactOrReportUrl)});
  })()`, 'missing-symbol wording and report links');
  if (production) await captureDetail('companies-1280-petroleum-no-symbol-5k', 1280);

  await open('method', 1280, 'light', '#data-vintages');
  await waitFor("document.querySelectorAll('#data-vintages tbody tr').length === 12", 'rendered data vintages');
  if (production) await capture('method-1280-data-vintages-5k', 1280, false);

  await open('404', 390, 'light', '', 'missing-preview-page/');
  await waitFor("document.querySelector('h1').textContent === 'Page not found'", '404 heading');
  if (production) await capture('404-390-5k', 390);
  await evaluate("document.querySelector('main a').click()");
  await waitFor("document.querySelectorAll('.chart-output svg').length === 1", '404 return link and Overview chart');
  console.log(`5k ${production ? 'production subpath' : 'offline preview'} browser checks passed.`);
}

try {
  const { targetId } = await command('Target.createTarget', { url: 'about:blank' });
  ({ sessionId: session } = await command('Target.attachToTarget', { targetId, flatten: true }));
  await command('Page.enable');
  await command('Runtime.enable');
  await command('Network.enable');
  if (loopback) await command('Fetch.enable', { patterns: [{ urlPattern: 'http*://*' }] });
  else await command('Network.setBlockedURLs', { urls: ['http://*', 'https://*'] });
  await mkdir('docs/screens', { recursive: true });
  if (fiveK) await captureFiveK();
  else if (fiveJ) await captureFiveJ();
  else if (fiveH) await captureFiveH();
  else if (fiveG) await captureFiveG();
  else if (fiveF) await captureFiveF();
  else {
    for (const [page, name] of [['index', 'overview'], ['results', 'results'], ['companies', 'companies'], ['method', 'method']]) {
      for (const width of [390, 1280]) {
        await open(page, width, 'light');
        await capture(`${name}-${width}-light`, width);
      }
      if (page === 'index' || page === 'results') {
        await open(page, 1280, 'dark');
        await capture(`${name}-1280-dark`, 1280);
      }
    }

    await open('companies', 1280, 'light');
    const companiesBefore = await evaluate("document.querySelector('#company-status').textContent");
    await evaluate("document.querySelector('#company-industry').focus()");
    await press('ArrowDown', 'ArrowDown', 40);
    await waitFor(`document.querySelector('#company-industry').selectedIndex > 0 && document.querySelector('#company-status').textContent !== ${JSON.stringify(companiesBefore)}`, 'company industry filter');
    await evaluate("document.querySelector('#company-rows .company-button').focus()");
    await press('Enter', 'Enter', 13);
    await waitFor("!document.querySelector('#company-detail').hidden && !!document.querySelector('#company-facts dd')", 'company detail');
    await waitFor("getComputedStyle(document.querySelector('#company-detail')).position === 'static' && !!document.querySelector('#company-rows .selected-company')", 'page-flow detail and selected row');
    await waitFor(`(() => {
      const table = document.querySelector('.company-list .table-scroll');
      return table.scrollWidth === table.clientWidth && table.scrollHeight === table.clientHeight;
    })()`, 'unclipped wide company table');
    await capture('companies-1280-industry-detail', 1280);

    await open('companies', 1280, 'light');
    await waitFor("document.querySelectorAll('#company-rows > tr').length === 25", 'first company page length');
    await evaluate("document.querySelector('#company-next').click()");
    await waitFor("document.querySelector('#company-status').textContent.startsWith('Showing 26 to 50')", 'company pagination');
    await evaluate("document.querySelector('#company-prev').click()");
    const firstCompany = await evaluate("document.querySelector('#company-rows .company-button').textContent");
    await evaluate("document.querySelector('#company-sort-direction').focus()");
    await press('Enter', 'Enter', 13);
    await waitFor(`document.querySelector('#company-sort-direction').textContent === 'Descending' && document.querySelector('#company-rows .company-button').textContent !== ${JSON.stringify(firstCompany)}`, 'company sort direction');
    await evaluate(`(() => {
      const row = JSON.parse(document.querySelector('#company-data').textContent).find(row => row.same_plant_change.log_ratio === null);
      const search = document.querySelector('#company-search');
      search.value = row.display_name;
      search.dispatchEvent(new Event('input', { bubbles:true }));
      document.querySelector('#company-rows .company-button').focus();
    })()`);
    await press('Enter', 'Enter', 13);
    await waitFor(`!document.querySelector('#company-detail').hidden && document.querySelector('#company-facts').textContent.includes('not available') && document.querySelector('.selected-company [data-label="Same-plant change"]').textContent === 'n/a'`, 'unavailable same-plant change');
    await capture('companies-1280-same-plant-unavailable', 1280);

    await open('companies', 390, 'light');
    await evaluate("document.querySelector('#company-rows .company-button').focus()");
    await press('Enter', 'Enter', 13);
    await waitFor("!!document.querySelector('.selected-company + .mobile-company-detail #company-detail:not([hidden])') && getComputedStyle(document.querySelector('.selected-company')).display === 'grid'", 'inline mobile company detail');


    await open('results', 1280, 'light', '#robustness');
    const before = await evaluate("document.querySelector('#variant-status').textContent");
    await evaluate("document.querySelector('#blank-parent-fill').focus()");
    await press(' ', 'Space', 32);
    await waitFor(`!document.querySelector('#blank-parent-fill').checked && document.querySelector('#variant-status').textContent !== ${JSON.stringify(before)}`, 'robustness fill toggle');
    await evaluate("document.querySelector('#scenario-family').focus()");
    await press('ArrowDown', 'ArrowDown', 40);
    await waitFor("document.querySelector('#scenario-family').selectedIndex > 0 && document.querySelectorAll('#robustness tr[data-variant-family]:not([hidden])').length > 0", 'robustness scenario filter');
    await waitFor(`(() => {
      const status = document.querySelector('#variant-caption').textContent;
      const rows = Array.from(document.querySelectorAll('#robustness tr[data-variant-family]:not([hidden])'));
      const passed = rows.filter(row => row.cells[7].textContent === 'Yes').length;
      return status.includes('With blank-parent fill off, ' + passed + ' of ' + rows.length + ' matching');
    })()`, 'filtered passing count');
    await evaluate("document.querySelector('#robustness').scrollIntoView()");
    await capture('results-1280-robustness', 1280, false);
    console.log('Offline charts, company detail, and robustness controls verified in Chromium.');
  }
} finally {
  server?.close();
  browser.kill();
  await exited;
  await rm(profile, { recursive: true, force: true });
}
