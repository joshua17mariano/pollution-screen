import { readFileSync } from 'node:fs';

const css=readFileSync('src/styles/site.css','utf8');
const pairs=[['ink','paper'],['ink-2','paper'],['accent','paper'],['focus','paper'],['ink','panel'],['paper','ink'],['rule','paper']];
const roots=[...css.matchAll(/:root\s*\{([^}]+)\}/g)].slice(0,2);
function luminance(hex) {
  const rgb=hex.match(/../g).map(part=>parseInt(part,16)/255).map(s=>s<=.04045?s/12.92:((s+.055)/1.055)**2.4);
  return rgb[0]*.2126+rgb[1]*.7152+rgb[2]*.0722;
}
for (const [index,root] of roots.entries()) {
  const colors=Object.fromEntries([...root[1].matchAll(/--([\w-]+)\s*:\s*#([0-9a-f]{6})\b/gi)].map(([,key,value])=>[key,value]));
  const ratios=pairs.map(([a,b])=>{
    const first=luminance(colors[a]),second=luminance(colors[b]);
    const ratio=(Math.max(first,second)+.05)/(Math.min(first,second)+.05);
    if (a!=='rule'&&ratio<(a==='focus'?3:4.5)) throw new Error(`Insufficient contrast for ${a} / ${b}`);
    return `${a}/${b} ${ratio.toFixed(2)}:1`;
  });
  console.log(`${index?'Dark':'Light'}: ${ratios.join(', ')}`);
}
