import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
const read = n => readFileSync(new URL(n, import.meta.url), 'utf8');
const context=vm.createContext({window:{},setTimeout});
for(const name of ['sector-data.js','sector-engine.js'])vm.runInContext(read(name),context,{filename:name});
const {SS_DATA:D,SS_ENGINE:E}=context.window;
const fixtures=JSON.parse(read('sector-clock-fixtures.json'));
let checks=0,maxError=0;
const near=(a,b,circular=false)=>{
  const e=Math.abs(circular?E.wrap(a-b):a-b);
  maxError=Math.max(maxError,e);checks++;
  assert.ok(e<1e-7,`Parity mismatch: ${a} vs ${b} (error ${e})`);
};
for(const f of fixtures){
  const m=E.model(f.witness,f.sign);
  near(m.ayana(f.nativeDay),f.ayana);
  for(const [body,p] of Object.entries(f.rows)){
    const x=m.planet(f.nativeDay,body);
    near(x.nirayana,p.nirayana,true);
    near(x.tropical,p.tropical,true);
    near(x.latitude,p.latitude);
  }
}
assert.equal(E.timestamp(D.sampleDay),'2000-01-01T12:00:00Z');
assert.equal(E.timestamp(E.yearStart(1500)),'1500-01-01T00:00:00Z');
assert.throws(()=>E.parseUTC('1900-02-29T00:00:00'));
assert.equal(E.timestamp(E.parseUTC('2000-02-29T00:00:00')),'2000-02-29T00:00:00Z');
assert.ok(Math.abs(D.obliquity.ss_tabular_deg-24)<1e-10);
assert.ok(E.stars(0,24).length>20);
const req={mode:'birth_workflow',profile:'SS_BIRTH_WORKFLOW_V1',witness:'GRETIL_NUMBER_WORDS',coordinate_origin:'GEOCENTRIC',zodiac:'tropical',ayana_sign:-1,search_window:{start_year:1500,end_year:2030,calendar:'GREGORIAN'},location:{latitude_deg:0,longitude_deg:75.78,timezone:'UTC'},constraints:D.sampleConstraints,solver:{resolution_seconds:1,max_nodes:300000,initial_cell_days:32,max_results:20}};
const start=Date.now(),out=await E.search(req);
assert.ok(out.search_complete, JSON.stringify(out));
assert.ok(out.results.some(r=>r.confirmed&&r.start_native_day<=D.sampleDay&&r.end_native_day>=D.sampleDay),JSON.stringify(out));
assert.ok(out.results.filter(r=>r.confirmed).every(r=>r.checks.every(c=>c.match)));
console.log('Synthetic 1500–2030 search:',out.status,'windows',out.candidate_windows,'cells',out.evaluated_intervals,'elapsed ms',Date.now()-start);
const small={...req,search_window:{start_native_day:D.sampleDay-.1,end_native_day:D.sampleDay+.1}};
let result=await E.search({...small,constraints:[{id:'tilt',kind:'obliquity',obliquity_deg:24,tolerance_deg:.001}]});
assert.equal(result.status,'FEASIBLE_UNIQUE_WINDOW');
result=await E.search({...small,constraints:[{id:'tilt',kind:'obliquity',obliquity_deg:23,tolerance_deg:.001}]});
assert.equal(result.status,'NO_MATCH_WITHIN_BROWSER_MODEL');
result=await E.search({...req,solver:{max_nodes:1}});
assert.equal(result.status,'SEARCH_BUDGET_EXHAUSTED');assert.equal(result.search_complete,false);
result=await E.search(req,()=>{},()=>true);
assert.equal(result.status,'CANCELLED');assert.equal(result.search_complete,false);
assert.throws(()=>E.parseRequest({...req,coordinate_origin:'TOPOCENTRIC'}),/geocentric/);
assert.throws(()=>E.parseRequest({...req,stars:['Sirius']}),/Python engine/);
assert.throws(()=>E.parseRequest({...req,location:{...req.location,timezone:'Asia/Kolkata'}}),/UTC/);
assert.throws(()=>E.parseRequest({...req,constraints:[{id:'bad',kind:'nakshatra'}]}),/has not been ignored/);
console.log(`${fixtures.length} Python witness/sign/day fixtures; ${checks} numeric assertions, max absolute difference ${maxError} degrees. Search, rejection, cancellation, calendar, validation checks PASS.`);
