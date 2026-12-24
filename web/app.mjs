import {el,txt,dom,fill,save,pretty,fmt,signed,init,shortcut} from './common.mjs';
import {pair,rank,revision,bounds,fraction,pct,qtr} from './model.mjs';
const svg=(tag,attrs)=>{
 const e=document.createElementNS('http://www.w3.org/2000/svg',tag);
 for(const [n,v] of Object.entries(attrs))e.setAttribute(n,v);
 return e;
};
function trend(id,values,dates,a,b){
 const root=el(id),s=svg('svg',{viewBox:'0 0 400 108','aria-hidden':'true'});
 const pts=bounds(values),coords=pts.map(pt=>pt.join(',')).join(' ');
 const col='var(--plot)';
 for(const y of [13,53,93])s.append(svg('line',{x1:8,x2:392,y1:y,y2:y,stroke:'white',opacity:.17}));
 s.append(svg('polygon',{points:'8,100 '+coords+' 392,100',fill:col,opacity:.08}));
 s.append(svg('polyline',{points:coords,stroke:col,'stroke-width':3,'stroke-linejoin':'round',fill:'none'}));
 pts.forEach(([cx,cy],i)=>{
  const picked=dates[i]===a||dates[i]===b;
  const dot=svg('circle',{cx,cy,r:picked?6:3,fill:picked?'#321f3b':col,stroke:col,'stroke-width':picked?3:0});
  const title=svg('title',{});title.textContent=pretty(dates[i])+' · '+fmt(values[i]);dot.append(title);s.append(dot);
 });
 const labels=dom('div',null,'row');
 labels.append(dom('span',pretty(dates[0])),dom('span',pretty(dates.at(-1))));
 root.replaceChildren(s,labels);
}
const metrics=(id,items)=>el(id).replaceChildren(...items.map(([label,v])=>{
 const p=dom('p',label);p.prepend(dom('b',fmt(v)));return p;
}));
const tableRow=(where,vals,heading=false,cls='')=>{
 const row=dom('tr',null,cls);row.append(...vals.map((v,i)=>dom(heading||!i?'th':'td',v)));el(where).append(row);
};
init((d,prior,q,link,previous)=>{
 const dates=d.dates,choices=days=>days.map(t=>[t,pretty(t)]);
 fill('subject',d.regions.map(k=>[k,k]),q.get('region'));
 fill('end',choices(dates.slice(1).reverse()),q.get('to'));
 if(Array.from(el('sort').options).some(o=>o.value===q.get('sort')))el('sort').value=q.get('sort');
 function resetDates(start){
  const end=dates.indexOf(el('end').value);
  fill('start',choices(dates.slice(0,end).reverse()),start);
  el('annual').disabled=end<4;
 }
 resetDates(q.get('from'));
 function updateFlow(preferred,region){
  const options=Object.keys(d.flows[region]).reverse().map(t=>[t,qtrLabel(t)]);
  fill('flow',options,preferred);
 }
 const qtrLabel=t=>qtr(t)+' · '+pretty(t).split(' ')[0];
 updateFlow(q.get('quarter')||dates[dates.indexOf(el('end').value)-1],el('subject').value);
 function render(){
  const k=el('subject').value,a=el('start').value,b=el('end').value,sort=el('sort').value;
  const c=pair(d,k,a,b);
  shortcut(d.shortcuts,k,name=>{el('subject').value=name;changeRegion()});
  txt('name',k);txt('span',pretty(a)+' → '+pretty(b));
  txt('popDelta',signed(c.pop));txt('nprDelta',signed(c.npr));
  txt('popCount',fmt(c.x)+' → '+fmt(c.y));
  txt('nprCount',fmt(c.m)+' → '+fmt(c.n));
  trend('popLine',dates.map(t=>d.population[k][t][0]),dates,a,b);
  trend('nprLine',dates.map(t=>d.types[k][t][0]),dates,a,b);
  txt('story','Non-permanent residents accounted for '+pct(c.start)+' of the population at the start and '+pct(c.share)+' at the end.');
  txt('chartHint','Each line shows all quarters on its own scale. Rings mark your two dates. Exact counts are in the table below.');
  txt('math','Everyone else combined changed by '+signed(c.other)+' people. Add the change in non-permanent residents ('+signed(c.npr)+') for a total population change of '+signed(c.pop)+'. These groups can change when people move or switch status.');
  el('history').replaceChildren();
  for(const t of dates.slice().reverse()){
   const x=d.population[k][t][0],n=d.types[k][t][0];
   tableRow('history',[pretty(t),fmt(x),fmt(n),pct(fraction(n,x),2)]);
  }
  txt('rankscope',pretty(a)+' to '+pretty(b)+' · select a region to inspect it. The last column is the share at the end.');
  const header=dom('div',null,'place');
  for(const h of ['Region','Population change','Non-permanent change','Non-permanent share'])header.append(dom('span',h));
  el('ranking').replaceChildren(header);
  for(const r of rank(d,a,b,sort)){
   const row=dom('button',null,'place');
   row.setAttribute('aria-pressed',String(k===r.k));
   row.append(dom('span',r.k),dom('span',(r.change>0?'+':'')+pct(r.change,2),r.change>=0?'positive':'negative'),
     dom('span',signed(r.npr),r.npr>=0?'positive':'negative'),dom('span',pct(r.share)));
   row.onclick=()=>{el('subject').value=r.k;changeRegion();el('reading').scrollIntoView()};
   el('ranking').append(row);
  }
  txt('mixCaption',k+' · non-permanent residents · people on each date');
  el('typesHeader').replaceChildren();el('types').replaceChildren();
  tableRow('typesHeader',['Group',pretty(a),pretty(b),'Change'],true);
  const groups=['All non-permanent residents','Asylum claimants, protected persons and related groups','Work permit only','Study permit only','Both permits','Neither permit','Permit holders and family members','Work permit only','Study permit only','Both permits','Other'];
  groups.forEach((g,i)=>{
   const m=d.types[k][a][i],n=d.types[k][b][i];
   tableRow('types',[g,fmt(m),fmt(n),signed(n-m)],false,[0,1,6].includes(i)?'':'sub');
  });
  const quarter=el('flow').value,vals=d.flows[k][quarter];
  txt('flowScope',k+' · '+qtr(quarter)+' · people during the quarter. Choose this period independently. A dash means unavailable.');
  metrics('flows',[['Non-permanent inflows',vals[6]],['Non-permanent outflows',vals[7]],['Net non-permanent residents',vals[4]],['Immigrants',vals[0]],['Net emigration',vals[5]],['Returning emigrants',vals[2]]]);
  txt('planTitle','Canada’s '+d.plan.year+' immigration plan');
  metrics('plan',[['New temporary workers',d.plan.workers],['New student arrivals',d.plan.students],['New permanent residents',d.plan.permanent]]);
  const rev=revision(d,prior,k,b);
  txt('revision',rev?'Revisions for '+k+' on '+pretty(rev.at)+' since the edition saved '+pretty(previous.checked_at.slice(0,10))+'. Population '+signed(rev.pop)+', non-permanent residents '+signed(rev.npr)+'.':'This is the first saved edition covering the selected dates. Future releases can be compared here.');
  el('csv').onclick=()=>save('population-'+k+'-'+d.asof,[
    ['Edition date','Region','Reference date','Population',...d.labels.types],
    ...Object.entries(d.population[k]).map(([date,x])=>[d.asof,k,date,x[0],...(d.types[k][date]||Array(d.labels.types.length).fill(null))])
  ]);
  el('flowCsv').onclick=()=>save('migration-'+k+'-'+d.asof,[
    ['Edition date','Region','Quarter starting',...d.labels.flows],
    ...Object.entries(d.flows[k]).map(([date,x])=>[d.asof,k,date,...x])
  ]);
  link({region:k,from:a,to:b,quarter,sort});
 }
 function changeRegion(){
  updateFlow(el('flow').value,el('subject').value);render();
 }
 el('end').onchange=()=>{
  resetDates(el('start').value);
  el('flow').value=dates[dates.indexOf(el('end').value)-1];render();
 };
 el('annual').onclick=()=>{resetDates(dates[dates.indexOf(el('end').value)-4]);render()};
 el('subject').onchange=changeRegion;
 el('start').onchange=el('sort').onchange=el('flow').onchange=render;
 render();
});
