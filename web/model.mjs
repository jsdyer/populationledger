export const fraction=(part,whole)=>whole>0?part/whole*100:null;
export const pct=(n,places=1)=>n==null?'—':n.toFixed(places)+'%';
export const qtr=s=>'Q'+Math.ceil(+s.slice(5,7)/3)+' '+s.slice(0,4);
export function pair(d,k,a,b){
 const x=d.population[k][a][0],y=d.population[k][b][0];
 const m=d.types[k][a][0],n=d.types[k][b][0];
 return {k,x,y,m,n,pop:y-x,npr:n-m,other:y-x-(n-m),start:fraction(m,x),share:fraction(n,y),change:fraction(y-x,x)};
}
export function rank(d,a,b,order){
 const rows=d.regions.filter(r=>r!=='Canada').map(k=>pair(d,k,a,b));
 return rows.sort((u,v)=>order==='name'?u.k.localeCompare(v.k):v[order]-u[order]||u.k.localeCompare(v.k));
}
export function bounds(vals){
 const min=Math.min(...vals),max=Math.max(...vals),spread=max-min||1;
 return vals.map((v,i)=>[8+384*i/Math.max(1,vals.length-1),93-(v-min)/spread*80]);
}
export function revision(d,p,k,end){
 if(!p||!p.types[k])return null;
 const at=d.dates.filter(t=>t<=end&&p.types[k][t]).at(-1);
 if(!at)return null;
 return {at,pop:d.population[k][at][0]-p.population[k][at][0],npr:d.types[k][at][0]-p.types[k][at][0]};
}
