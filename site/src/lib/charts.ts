import * as Plot from '@observablehq/plot';
import { format } from './format.mjs';
import { robustnessCaption } from './robustness.mjs';

type Interval = { label: string; estimate: number; low: number; high: number; family?: string; fill?: boolean; holm?: number | null; passes?: boolean | null };
type Bar = { label: string; value: number; detail?: string };
type Payload = {
  intervals?: Interval[]; tolerance?: number; reference?: number; values?: number[]; low?: number; high?: number;
  observed?: number; points?: {year:number; share:number}[]; bars?: Bar[];
};
const ink = 'var(--ink)', accent = 'var(--accent)', rule = 'var(--rule)';
const mono = 'var(--mono)';

function intervalChart(data: Payload, opts: Plot.PlotOptions, single: boolean) {
  const rows = (data.intervals || []).filter(r => [r.estimate,r.low,r.high].every(Number.isFinite));
  if (!rows.length) return;
  const width = opts.width ?? 360;
  const guides = [
    { value: data.tolerance, label:'Tolerance', color:ink, dash:'5 4' },
    { value: data.reference, label:'Reference', color:accent, dash:undefined },
  ].filter(d => Number.isFinite(d.value)) as {value:number;label:string;color:string;dash?:string}[];
  const guideLines = guides.map(guide => Plot.ruleX([guide.value],{stroke:guide.color,strokeDasharray:guide.dash,strokeWidth:1.5}));
  const estimates = rows.flatMap(r => [r.low,r.high]);
  const extent = [...estimates,...guides.map(g=>g.value),0];
  const min = Math.min(...extent), max = Math.max(...extent);
  const domain: [number, number] = [min-(max-min)*.12,max+(max-min)*.12];
  const step = width < 530 ? 1 : 0.5;
  const ticks = Array.from({length:Math.floor(domain[1]/step)-Math.ceil(domain[0]/step)+1},
    (_,i)=>(Math.ceil(domain[0]/step)+i)*step);
  return Plot.plot({
    ...opts, height: single ? 184 : Math.max(196, rows.length*(width<530?40:30)+88), marginBottom:55,
    marginLeft: single ? 18 : width < 530 ? 125 : 238, marginRight: 18, marginTop: single ? 42 : 18,
    x: {label:'Annual alpha (%)', labelAnchor:'center', labelOffset:39, grid:true, domain, ticks, tickFormat: x=>`${x}%`},
    y: { label:null, axis:null, domain:rows.map(r=>r.label) },
    marks: [
      ...(single ? [] : [Plot.axisY({label:null, tickSize:0, lineWidth:width<530?9.5:19})]),
      Plot.ruleX([0],{stroke:ink}), ...guideLines,
      Plot.ruleY(rows,{ x1:'low',x2:'high',y:'label',stroke:ink,strokeWidth:3 }),
      Plot.dot(rows,{x:'estimate',y:'label',fill:accent,stroke:'var(--paper)',r:5,
        title:r=>`${r.label}: ${format(r.estimate,'signed')} (${format(r.low,'pct')} to ${format(r.high,'pct')})${r.holm==null ? '' : ', Holm p '+format(r.holm,'decimal')}`}),
      ...(single ? [
        Plot.text(rows,{x:'estimate',y:'label',dy:19,text:r=>format(r.estimate,'signed'),fill:accent,fontWeight:600}),
        Plot.text(guides,{x:'value', frameAnchor:'top',dy:-23,text:'label',fill:'color',fontWeight:600}),
      ] : []),
    ],
  });
}

function histogram(data: Payload, opts: Plot.PlotOptions) {
  const values = data.values?.filter(Number.isFinite);
  if (!values?.length || ![data.low,data.high,data.observed].every(Number.isFinite)) return;
  const min = Math.min(...values), max = Math.max(...values);
  if (min === max) return;
  const bins = Array.from({length:24},(_,i)=>({a:min+i*(max-min)/24,b:min+(i+1)*(max-min)/24,n:0}));
  for (const value of values) bins[Math.min(23,Math.floor((value-min)/(max-min)*24))].n++;
  const ceiling = Math.ceil(Math.max(...bins.map(bin=>bin.n)) * 1.12);
  return Plot.plot({...opts,height:240,marginLeft:46,marginTop:22,
    x:{label:'Annual placebo alpha (%)',tickFormat:x=>`${x}%`},y:{label:'Draws',grid:true,domain:[0,ceiling]},
    marks:[
      Plot.rect([{a:data.low,b:data.high,n:ceiling}],{x1:'a',x2:'b',y1:0,y2:'n',fill:rule,fillOpacity:.35}),
      Plot.rectY(bins,{x1:'a',x2:'b',y:'n',fill:'var(--chart-bar)',insetLeft:1,insetRight:1,title:b=>`${b.n} draws`}),
      Plot.ruleX([data.observed!],{stroke:accent,strokeWidth:2}),
      Plot.text([data.observed!],{x:d=>d,frameAnchor:'top',dy:-11,text:d=>`Observed ${format(d,'signed')}`,fill:accent,fontWeight:600}),
    ]});
}

function render(kind: string, data: Payload, host: HTMLElement) {
  const target = host.querySelector<HTMLElement>('.chart-output');
  if (!target) return;
  const opts: Plot.PlotOptions = {width: Math.floor(host.clientWidth), style:{fontFamily:mono,fontSize:'12px',color:ink},ariaLabel:host.dataset.label};
  let plot;
  if (kind === 'interval' || kind === 'forest') plot=intervalChart(data,opts,kind === 'interval');
  if (kind === 'histogram') plot=histogram(data,opts);
  if (kind === 'coverage' && data.points?.length) {
    plot=Plot.plot({...opts,height:220,marginLeft:49,
      x:{label:'Formation year',tickFormat:'d',ticks:opts.width!<500?5:10},y:{label:'Priced share',domain:[0,100],grid:true,tickFormat:x=>`${x}%`},
      marks:[Plot.lineY(data.points,{x:'year',y:'share',stroke:ink}),Plot.dot(data.points,{x:'year',y:'share',fill:accent,r:3,title:d=>`${d.year}: ${d.share.toFixed(1)}%`})]});
  }
  if (kind === 'exits' && data.bars?.length) {
    plot=Plot.plot({...opts,height:245,marginLeft:opts.width!<530?120:200,
      x:{label:'Issuers',grid:true},y:{label:null,tickSize:0,domain:data.bars.map(r=>r.label)},
      marks:[Plot.barX(data.bars,{x:'value',y:'label',fill:ink,title:r=>`${r.detail || r.label}: ${r.value}`})]});
  }
  if (plot) target.replaceChildren(plot);
  else target.textContent = kind === 'forest' && !data.intervals?.length ? 'No variants match these filters.' : 'Not verified.';
}

export function connectCharts() {
  document.querySelectorAll<HTMLElement>('[data-chart]').forEach(host=>{
    if (host.dataset.connected) return;
    host.dataset.connected='true';
    const data: Payload = JSON.parse(host.querySelector('script')?.textContent ?? '{}');
    const drawTable = document.querySelector<HTMLTableSectionElement>('#placebo-draw-table tbody');
    if (host.dataset.chart === 'histogram' && data.values && drawTable) {
      const disclosure = drawTable.closest('details');
      disclosure?.addEventListener('toggle', () => {
        if (!disclosure.open || drawTable.rows.length) return;
        const body = document.createDocumentFragment();
        data.values?.forEach((value,index) => {
          const row = document.createElement('tr');
          const key = document.createElement('th');
          key.scope='row'; key.textContent=format(index+1,'count');
          const alpha=document.createElement('td');
          alpha.className='numeric'; alpha.textContent=format(value,'signed');
          row.append(key,alpha); body.append(row);
        });
        drawTable.append(body);
      });
    }
    const kind=host.dataset.chart!;
    function update() {
      const family=document.querySelector<HTMLSelectElement>('#scenario-family')?.value;
      const fill=document.querySelector<HTMLInputElement>('#blank-parent-fill')?.checked;
      if (host.id !== 'variants-chart') {render(kind,data,host);return;}
      const matches = (f?:string,on?:boolean) => (family === 'all' || f === family) && on === fill;
      const intervals = data.intervals?.filter(r=>matches(r.family,r.fill)) || [];
      document.querySelectorAll<HTMLElement>('[data-variant-family]').forEach(row=>{
        row.hidden=!matches(row.dataset.variantFamily,row.dataset.variantFill === 'true');
      });
      const status=document.getElementById('variant-status');
      const message=`${intervals.length} matching ${intervals.length===1?'variant':'variants'}`;
      const caption=document.getElementById('variant-caption');
      const summary=robustnessCaption(intervals.map(row=>({passes:row.passes??null})),fill===true);
      if (caption && caption.textContent !== summary) caption.textContent=summary;
      if (status && status.textContent !== message) status.textContent=message;
      render(kind,{...data,intervals},host);
    }
    let lastWidth=0;
    new ResizeObserver(()=>{
      const width=host.clientWidth;
      if (width && width!==lastWidth) {lastWidth=width;update();}
    }).observe(host);
    if (host.id === 'variants-chart') {
      document.getElementById('scenario-family')?.addEventListener('change',update);
      document.getElementById('blank-parent-fill')?.addEventListener('change',update);
    }
  });
}
