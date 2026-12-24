import {test} from 'node:test';
import assert from 'node:assert/strict';
import {qtr,rank,pair,fraction,bounds,revision,pct} from '../web/model.mjs';
const data={regions:['Canada','A','B'],dates:['2026-07-01','2026-10-01'],
population:{A:{'2026-07-01':[41798407],'2026-10-01':[41859936]},B:{'2026-07-01':[500],'2026-10-01':[550]}},
types:{A:{'2026-07-01':[2779774],'2026-10-01':[2712591]},B:{'2026-07-01':[10],'2026-10-01':[15]}}};
test('quarter-end stock changes and population shares',()=>{
 const r=pair(data,'A',...data.dates);
 assert.equal(r.pop,61529);assert.equal(r.npr,-67183);assert.equal(r.other,128712);
 assert.equal(pct(r.share),'6.5%');assert.equal(pct(r.start),'6.7%');
 assert.equal(fraction(3,0),null);
});
test('order by share or growth',()=>{
 assert.equal(rank(data,...data.dates,'share')[0].k,'A');
 assert.equal(rank(data,...data.dates,'change')[0].k,'B');
});
test('flows use the starting quarter, chart handles constant data',()=>{
 assert.equal(qtr('2026-07-01'),'Q3 2026');
 assert.equal(qtr('2026-10-01'),'Q4 2026');
 assert.ok(bounds([1,1,1]).flat().every(Number.isFinite));
});
test('compare data vintages at the latest shared date',()=>{
 const prior=structuredClone(data);delete prior.types.A['2026-10-01'];
 prior.types.A['2026-07-01'][0]-=20;
 assert.deepEqual(revision(data,prior,'A','2026-10-01'),{at:'2026-07-01',pop:0,npr:20});
});
