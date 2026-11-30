import { format } from './format.mjs';
import { companyMatchesSearch, formAShare, formatTickers, intensity, missingTickerNote, penaltyBands, percentile, pounds, revenue, samePlantChange, samePlantWindows } from './company-format.mjs';

type Card = (typeof import('../data/cards_2025.json'))['records'][number];
const labels:Record<string,string> = {
  fill_used:'Fill used', ambiguous_held_out:'Ambiguous match held out', derived_operating_income:'Operating income derived',
  shares_fallback:'Share-count fallback', revenue_filing_date:'Revenue filing date', very_small_reported_total:'Very small reported total',
  missing_metric:'A required financial metric is missing', insufficient_scored_peers:'Too few peers have a score',
};

function node<K extends keyof HTMLElementTagNameMap>(tag:K,text?:string,className?:string) {
  const element=document.createElement(tag);
  if (text!==undefined) element.textContent=text;
  if (className) element.className=className;
  return element;
}

function position(row:Card) {
  const band=node('div',undefined,'band');
  const rail=node('span',undefined,'band-rail');
  rail.setAttribute('aria-hidden','true');
  const halves=row.position_band.endsWith('half');
  const active=['middle third','upper half'].includes(row.position_band) ? 1 : row.position_band==='highest third' ? 2 : 0;
  for (let i=0;i<(halves?2:3);i++) rail.append(node('span',i===active?'●':undefined,'band-cell'));
  band.append(rail,node('span',row.position_band));
  return band;
}
function link(label:string,href:string) {
  const anchor=node('a',label);
  anchor.href=href;
  const item=node('li');item.append(anchor);return item;
}
const available = (value: unknown, style?: string) => value == null ? 'not available' : format(value,style);

function cell(label:string, text:string, numeric=false) {
  const td = node('td',text,numeric?'numeric':undefined);
  td.dataset.label=label;
  td.setAttribute('role','cell');
  return td;
}

type Fact = [string, string | HTMLElement];
function detailGroup(title:string, facts:Fact[]) {
  const section=node('section',undefined,'detail-group');
  const list=node('dl');
  for (const [key,value] of facts) {
    const detail=node('dd');
    detail.append(value);
    list.append(node('dt',key),detail);
  }
  section.append(node('h4',title),list);
  return section;
}
function casesByPenalty(row:Card) {
  const table=node('table',undefined,'penalty-table');
  const body=node('tbody');
  const head=node('thead');
  const header=node('tr');
  for (const text of ['Penalty amount','Cases']) {
    const th=node('th',text);
    th.scope='col';
    header.append(th);
  }
  head.append(header);
  for (const key of Object.keys(penaltyBands) as (keyof typeof penaltyBands)[]) {
    const record=node('tr');
    const name=node('th',penaltyBands[key]);
    name.scope='row';
    record.append(name,node('td',format(row.cases_prior_3y[key],'count'),'numeric'));
    body.append(record);
  }
  table.append(node('caption','Cases by penalty amount'),head,body);
  return table;
}

export function connectCompanies() {
  const input=document.querySelector<HTMLInputElement>('#company-search');
  const industry=document.querySelector<HTMLSelectElement>('#company-industry');
  const industryValue=document.getElementById('company-industry-value');
  const sort=document.querySelector<HTMLSelectElement>('#company-sort');
  const direction=document.querySelector<HTMLButtonElement>('#company-sort-direction');
  const body=document.querySelector<HTMLTableSectionElement>('#company-rows');
  const prev=document.querySelector<HTMLButtonElement>('#company-prev');
  const next=document.querySelector<HTMLButtonElement>('#company-next');
  const status=document.getElementById('company-status');
  const panel=document.getElementById('company-detail');
  const title=document.getElementById('company-detail-title');
  const facts=document.getElementById('company-facts');
  const links=document.getElementById('company-links');
  const reportLink=document.querySelector<HTMLAnchorElement>('#report-data-link');
  const close=document.getElementById('close-company');
  const data=document.getElementById('company-data');
  if (!input||!industry||!industryValue||!sort||!direction||!body||!prev||!next||!status||!panel||!title||!facts||!links||!reportLink||!close||!data) return;

  const source:Card[]=JSON.parse(data.textContent||'[]');
  const size=25;
  const windows=samePlantWindows(data.dataset.samePlantDefinition??'');
  const windowLabel=windows ? `Change in on-site pounds, ${windows.later} vs. ${windows.earlier}` : 'Same-plant log ratio';
  const narrow=matchMedia('(max-width:800px)');
  const panelHome=panel.parentElement!;
  let page=0, descending=false, active:HTMLButtonElement|undefined, detailRow:HTMLTableRowElement|undefined;
  const sortValue:Record<string,(row:Card)=>number|null> = {
    percentile:row=>row.intensity_percentile_in_group,
    cases:row=>row.cases_total,
    financial:row=>row.financial.score_percentile_in_group,
  };
  function placePanel() {
    if (narrow.matches && active) {
      if (!detailRow) {
        detailRow=node('tr',undefined,'mobile-company-detail');
        detailRow.setAttribute('role','row');
        const host=node('td');
        host.setAttribute('role','cell');
        host.colSpan=7;
        detailRow.append(host);
      }
      active.closest('tr')?.after(detailRow);
      detailRow.cells[0].append(panel!);
    } else {
      panelHome.prepend(panel!);
      detailRow?.remove();
      detailRow=undefined;
    }
  }
  function markSelected(button:HTMLButtonElement|undefined, selected:boolean) {
    button?.setAttribute('aria-expanded',String(selected));
    button?.closest('tr')?.classList.toggle('selected-company',selected);
  }
  function hidePanel() {
    panel!.hidden=true;
    markSelected(active,false);
    active=undefined;
    placePanel();
  }
  function openCard(row:Card,button:HTMLButtonElement, viaKeyboard:boolean) {
    markSelected(active,false);
    active=button;
    markSelected(active,true);
    title!.textContent=row.display_name;
    const sourceName=node('span',row.name);
    sourceName.setAttribute('data-company-name','');
    const ticker=node('span',formatTickers(row.tickers));
    if (!row.tickers.length) {
      ticker.title=missingTickerNote;
      ticker.append(node('br'),node('span',missingTickerNote,'note'));
    }
    const identity=detailGroup('Identity',[
      ['SEC name',sourceName], ['Ticker',ticker], ['CIK',row.cik],
      ['Industry',row.industry_label], ['SIC group',row.group_key], ['Group size',format(row.group_size,'count')],
      ['Reporting year',format(row.reporting_year)],
    ]);
    const pollution=detailGroup('Pollution',[
      ['Industry percentile',percentile(row.intensity_percentile_in_group)], ['Position band',row.position_band],
      ['On-site pounds',pounds(row.onsite_lb)], ['Revenue',revenue(row.revenue_usd)],
      ['Pounds per million dollars',intensity(row.lb_per_million_usd)], ['Plants',format(row.plants,'count')],
      ['Form A share',formAShare(row.form_a_share)],
    ]);
    const samePlants=detailGroup('Same plants',[
      [windowLabel,samePlantChange(row.same_plant_change.log_ratio,windows,true)],
      ['Qualifying plants',available(row.same_plant_change.qualifying_plants,'count')],
    ]);
    const enforcement=detailGroup('Enforcement',[['Total cases',format(row.cases_total,'count')]]);
    enforcement.append(casesByPenalty(row));
    const financial=detailGroup('Financial',[
      ['Financial percentile',row.financial.score_percentile_reason ? (labels[row.financial.score_percentile_reason]??'not available') : percentile(row.financial.score_percentile_in_group)],
      ['Operating income derived',available(row.financial.operating_income_derived,'status')],
      ['Share-count fallback',available(row.financial.shares_fallback,'status')],
      ['Financial data staleness (months)',available(row.financial.staleness_months,'count')],
      ['Altman score covered',available(row.financial.altman_covered,'status')],
    ]);
    const flags=node('span',undefined,'flags');
    for (const flag of row.flags) flags.append(node('span',labels[flag]||'not available','flag'));
    const flagGroup=detailGroup('Data flags',[
      ['Flags',row.flags.length?flags:'None recorded'],
      ['Plant-years using the fill',format(row.fill_used_plant_years,'count')],
      ['Ambiguous plant-years held out',format(row.ambiguous_plant_years_held_out,'count')],
    ]);
    facts!.replaceChildren(identity,pollution,samePlants,enforcement,financial,flagGroup);
    links!.replaceChildren(link('SEC filings',row.sec_filings_url),link('EPA TRI program',row.epa_tri_program_url),link(reportLink!.textContent!,reportLink!.href));
    panel!.hidden=false;
    placePanel();
    if (viaKeyboard) title!.focus();
  }

  function render() {
    industryValue!.textContent=industry!.selectedOptions[0]?.textContent ?? '';
    industryValue!.hidden=false;
    const query=input!.value;
    const selected = source.filter(row=>(!industry!.value||row.group_key===industry!.value)
      && companyMatchesSearch(row,query));
    const byMetric=sortValue[sort!.value];
    const sign=descending?-1:1;
    selected.sort((a,b)=>{
      const first=byMetric?.(a), second=byMetric?.(b);
      if (first!=null && second!=null && first!==second) return sign*(first-second);
      if ((first==null)!==(second==null)) return first==null?1:-1;
      return sign*a.display_name.localeCompare(b.display_name,'en');
    });
    const start=page*size;
    const visible=selected.slice(start,start+size);
    const content=document.createDocumentFragment();
    for (const row of visible) {
      const tr=node('tr');
      tr.setAttribute('role','row');
      const name=node('th');name.scope='row';name.setAttribute('role','rowheader');
      const button=node('button',row.display_name,'company-button');
      button.type='button';button.setAttribute('aria-controls','company-detail');
      button.setAttribute('aria-expanded','false');
      button.setAttribute('data-company-name','');
      button.addEventListener('click',event=>openCard(row,button,event.detail===0));
      name.append(button);
      const band=cell('Position band','');band.replaceChildren(position(row));
      const finance=cell('Financial percentile',percentile(row.financial.score_percentile_in_group),true);
      if (row.financial.score_percentile_in_group===null) {
        const reason=labels[row.financial.score_percentile_reason??'']??'Financial percentile is not available';
        finance.title=reason;
        finance.setAttribute('aria-label',reason);
      }
      const ratio = row.same_plant_change.log_ratio;
      const change = cell('Same-plant change',ratio === null ? 'n/a' : samePlantChange(ratio,windows));
      if (ratio === null) change.title='Same-plant change is not available';
      const ticker=cell('Ticker',formatTickers(row.tickers));
      if (!row.tickers.length) ticker.title=missingTickerNote;
      tr.append(name,ticker,band,
        cell('Percentile',percentile(row.intensity_percentile_in_group),true),
        change,
        cell('Cases',format(row.cases_total,'count'),true),finance);
      content.append(tr);
    }
    body!.replaceChildren(content);
    status!.textContent=selected.length?`Showing ${format(start+1,'count')} to ${format(start+visible.length,'count')} of ${format(selected.length,'count')} companies`:'No companies match these filters.';
    prev!.disabled=page===0;
    next!.disabled=start+size>=selected.length;
  }
  function reset() {page=0;hidePanel();render();}
  input.addEventListener('input',reset);
  industry.addEventListener('change',reset);
  sort.addEventListener('change',reset);
  direction.addEventListener('click',()=>{
    descending=!descending;
    direction.setAttribute('aria-pressed',String(descending));
    direction.textContent=descending?'Descending':'Ascending';
    reset();
  });
  prev.addEventListener('click',()=>{page--;hidePanel();render();});
  next.addEventListener('click',()=>{page++;hidePanel();render();});
  narrow.addEventListener('change',placePanel);
  close.addEventListener('click',()=>{
    const button=active;
    hidePanel();
    if (button?.isConnected) button.focus(); else input.focus();
  });
  render();
}
