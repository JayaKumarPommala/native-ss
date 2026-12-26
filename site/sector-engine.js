/* SS table-driven browser kernel. Source constants are emitted by
   generate_sector_data.py from the existing native SS Python engine. */
(function (root) {
  'use strict';
  const D = root.SS_DATA, DAY = 86400000, GUARD = 1e-7;
  const mod = (x, n = 360) => ((x % n) + n) % n;
  const wrap = x => mod(x + 180) - 180;
  const rad = x => x * Math.PI / 180, deg = x => x * 180 / Math.PI;
  const inner = b => b === 'Mercury' || b === 'Venus';
  function phase(t, rev, den, origin = 0) {
    if (!Number.isFinite(t) || Math.abs(t) > 5e6) throw Error('Native day outside ±5,000,000.');
    const i = Math.floor(t), n = i * rev;
    if (!Number.isSafeInteger(n)) throw Error('Unsafe integer phase product.');
    return mod(origin + 360 * mod(n, den) / den + (t-i) * (360*rev/den));
  }
  function model(witness, sign) {
    const data = D.witnesses[witness];
    if (!data || ![-1,1].includes(sign)) throw Error('Choose a named witness and ayana sign −1 or +1.');
    const table = data.table;
    function sine(a) {
      const s = wrap(a), x = Math.min(Math.abs(s),180-Math.abs(s))/3.75;
      const i = Math.min(23, Math.floor(x));
      return Math.sign(s)*(table[i]+(x-i)*(table[i+1]-table[i]))/3438;
    }
    function inv(x) {
      if (!Number.isFinite(x) || Math.abs(x)>1+1e-11) throw Error('Inverse jyā outside radius.');
      const a = Math.min(1,Math.abs(x))*3438;
      let lo=0,hi=24;
      while(hi-lo>1){const i=(lo+hi)>>1;if(table[i]<=a)lo=i;else hi=i;}
      return Math.sign(x)*(lo+(a-table[lo])/(table[hi]-table[lo]))*3.75;
    }
    const mean = (t,b) => phase(t,D.rev[b],D.civilDays,D.mean0[b]);
    const apsis = (t,b) => b==='Moon'?mean(t,'MoonA'):phase(t,D.apsisRev[b],1000*D.civilDays,D.apsis0[b]);
    const node = (t,b) => b==='Moon'?mean(t,'Rahu'):phase(t,-D.nodeRev[b],1000*D.civilDays,D.node0[b]);
    const ayana = t => {const p=phase(t,600,D.civilDays);return sign*.3*(p<=90?p:p<=270?180-p:p-360);};
    function manda(x,b) {const s=sine(x),[p,q]=D.manda[b];return inv(s*(p+(q-p)*Math.abs(s))/360);}
    function sighra(x,b) {
      const s=sine(x),[p,q]=D.sighra[b],r=(p+(q-p)*Math.abs(s))/360;
      const tangential=r*s,radial=1+r*sine(x+90),h=Math.hypot(tangential,radial);
      if(radial<=0 || h<=0)throw Error('Invalid śīghra triangle.');
      return {equation:inv(tangential/h),radial:radial*3438,tangential:tangential*3438,hypotenuse:h*3438};
    }
    function planet(t,b,details=true) {
      if(b==='Rahu'||b==='Ketu'){
        const n=mod(mean(t,'Rahu')+(b==='Ketu'?180:0));
        return {body:b,mean:n,nirayana:n,tropical:mod(n+ayana(t)),latitude:0,node:null,apsis:null,sighrocca:null};
      }
      if(!D.manda[b])throw Error('Unsupported graha: '+b);
      const x=mean(t,b),a=apsis(t,b);
      let n,lat,correctedNode=null,ref=null,m2,s2=null,halfS=null,halfM=null,base=x;
      if(b==='Sun'||b==='Moon'){
        m2=manda(a-x,b);n=mod(x+m2);
        if(b==='Moon'){correctedNode=node(t,b);lat=D.betaArcminutes[b]/60*sine(n-correctedNode);}
        else lat=0;
      }else{
        ref=mean(t,inner(b)?b+'S':'Sun');
        halfS=sighra(ref-x,b).equation/2;
        halfM=manda(a-x-halfS,b)/2;
        m2=manda(a-x-halfS-halfM,b);
        base=mod(x+m2);s2=sighra(ref-base,b);n=mod(base+s2.equation);
        correctedNode=mod(node(t,b)+(inner(b)?-m2:s2.equation));
        lat=D.betaArcminutes[b]/60*sine((inner(b)?ref:n)-correctedNode)/(s2.hypotenuse/3438);
      }
      if(!details)return {nirayana:n,tropical:mod(n+ayana(t)),latitude:lat};
      return {body:b,mean:x,apsis:a,node:correctedNode,sighrocca:ref,
              halfSighra:halfS,halfManda:halfM,fullManda:m2,baseLongitude:base,finalSighra:s2,
              nirayana:n,tropical:mod(n+ayana(t)),latitude:lat};
    }
    function theta(t,lon) {return mod(mean(t,'Sun')+ayana(t)+180+360*mod(t,1)+lon-D.referenceLongitude);}
    return {planet,mean,ayana,theta,sine,inv,lonBounds:data.lonBounds,latBounds:data.latBounds};
  }
  function unit(l,b) {const L=rad(l),B=rad(b);return [Math.cos(B)*Math.cos(L),Math.cos(B)*Math.sin(L),Math.sin(B)];}
  function coords([x,y,z]) {return [mod(deg(Math.atan2(y,x))),deg(Math.atan2(z,Math.hypot(x,y)))];}
  function rotate([x,y,z],eps){const e=rad(eps);return [x,y*Math.cos(e)-z*Math.sin(e),y*Math.sin(e)+z*Math.cos(e)];}
  function separation(a,b){const [x,y,z]=a,[u,v,w]=b;return deg(Math.atan2(Math.hypot(y*w-z*v,z*u-x*w,x*v-y*u),x*u+y*v+z*w));}
  function spherical(p,eps,m,theta,siteLat){
    const eq=rotate(unit(p.tropical,p.latitude),eps),[ra,dec]=coords(eq);
    const sourceDec=m.inv(m.sine(p.tropical)*1397/3438)+p.latitude;
    return {ra,dec,sourceDec,altitude:90-separation(eq,unit(theta,siteLat))};
  }
  function stars(ayana,eps) {
    return D.stars.flatMap(s=>{
      const [ra,d]=coords(rotate(unit(s.polar_longitude_deg+ayana,0),eps)),dec=d+s.polar_latitude_deg;
      if(Math.abs(dec)>90+1e-8)return [];
      const v=rotate(unit(ra,Math.max(-90,Math.min(90,dec))),-eps),[lon,lat]=coords(v);
      return [{name:s.name,tropical:lon,nirayana:mod(lon-ayana),latitude:lat,vec:v}];
    });
  }
  function utcDay(t){return (t-D.nativeDayAtUnixEpoch)*DAY;}
  function nativeDay(ms){return D.nativeDayAtUnixEpoch+ms/DAY;}
  function yearStart(y){const d=new Date(0);d.setUTCFullYear(y,0,1);d.setUTCHours(0,0,0,0);return nativeDay(d.getTime());}
  function timestamp(t){return new Date(Math.round(utcDay(t)/1000)*1000).toISOString().replace('.000Z','Z');}
  function parseUTC(value){
    // ISO calendar in UTC, never implicitly use the browser's local zone.
    if(typeof value!=='string'||!/^\d{4}-\d\d-\d\dT\d\d:\d\d(?::\d\d)?Z?$/.test(value))throw Error('Enter a valid CE UTC ISO date/time.');
    const s=value.endsWith('Z')?value:value+'Z';const ms=Date.parse(s);
    if(!Number.isFinite(ms)||new Date(ms).toISOString().slice(0,16)!==value.slice(0,16))throw Error('Invalid date/time.');
    return nativeDay(ms);
  }
  function finite(n,label,lo,hi){if(typeof n!=='number'||!Number.isFinite(n)||n<lo||n>hi)throw Error(label+' must be '+lo+'…'+hi+'.');return n;}
  const KEYS = (o,allowed,label) => {if(!o||typeof o!=='object'||Array.isArray(o))throw Error(label+' must be an object.');const extra=Object.keys(o).filter(k=>!allowed.includes(k));if(extra.length)throw Error(label+' has unsupported fields: '+extra.join(', '));};
  function parseRequest(req){
    KEYS(req,['mode','profile','coordinate_origin','witness','ayana_sign','zodiac','search_window','location','obliquity_mode','obliquity_deg','stars','constraints','solver','output'],'Request');
    if(req.mode!=='birth_workflow'||(req.profile&&req.profile!=='SS_BIRTH_WORKFLOW_V1'))throw Error('Use birth_workflow / SS_BIRTH_WORKFLOW_V1.');
    if(req.coordinate_origin!==undefined&&req.coordinate_origin!=='GEOCENTRIC')throw Error('Only declared geocentric ecliptic measurements are supported.');
    if(req.stars!==undefined&&(!Array.isArray(req.stars)||req.stars.length))throw Error('Explicit star constraints require the complete Python engine.');
    if(req.output!==undefined)throw Error('Custom calendar/time-zone output requires the complete Python engine.');
    const witness=req.witness??'GRETIL_NUMBER_WORDS',sign=req.ayana_sign??-1,m=model(witness,sign);
    const frame=req.zodiac??'nirayana';if(!['nirayana','tropical'].includes(frame))throw Error('Choose nirayana or tropical.');
    const sw=req.search_window;KEYS(sw,['start_year','end_year','calendar','start_native_day','end_native_day'],'Search window');
    let start,end;
    if(Number.isInteger(sw.start_year)&&Number.isInteger(sw.end_year)&&sw.start_native_day===undefined&&sw.end_native_day===undefined){
      if((sw.calendar??'GREGORIAN')!=='GREGORIAN')throw Error('Browser year ranges use proleptic Gregorian UTC.');
      const a=finite(sw.start_year,'Start year',-10000,10000),b=finite(sw.end_year,'End year',a,10000);
      if(b-a>10000)throw Error('Search range exceeds 10,001 years.');
      start=yearStart(a);end=yearStart(b+1)-1e-9;
    }else if(sw.start_year===undefined&&sw.end_year===undefined&&sw.calendar===undefined){
      start=finite(sw.start_native_day,'Start native day',-5e6,5e6);end=finite(sw.end_native_day,'End native day',start,5e6);
    }else throw Error('Provide one complete year or native-day range.');
    if(Math.abs(start)>5e6||Math.abs(end)>5e6)throw Error('Search range outside the browser native-day bound.');
    if(end<=start||end-start>3660000)throw Error('Search window must be nonempty and ≤10,000 years.');
    const loc=req.location??{latitude_deg:0,longitude_deg:D.referenceLongitude,timezone:'UTC'};
    KEYS(loc,['latitude_deg','longitude_deg','timezone','utc_offset_minutes'],'Location');
    const latitude=finite(loc.latitude_deg,'Site latitude',-90,90),longitude=finite(loc.longitude_deg,'Site longitude',-180,180);
    if((loc.timezone??'UTC')!=='UTC'||(loc.utc_offset_minutes??0)!==0)throw Error('Browser search reports UTC only; other time-zone semantics require the Python engine.');
    const obMode=req.obliquity_mode??(req.obliquity_deg===undefined?'SS_TABULAR':'CALLER_SUPPLIED');
    let eps;
    if(obMode==='CALLER_SUPPLIED')eps=finite(req.obliquity_deg,'Caller obliquity',.001,89.999);
    else{
      if(req.obliquity_deg!==undefined||!['SS_TABULAR','SS_CONTINUOUS'].includes(obMode))throw Error('Derived obliquity modes must omit obliquity_deg.');
      eps=obMode==='SS_TABULAR'?D.obliquity.ss_tabular_deg:D.obliquity.ss_continuous_deg;
    }
    const s=req.solver??{};KEYS(s,['strategy','resolution_seconds','initial_cell_days','max_nodes','max_results','result_offset'],'Solver');
    if(s.strategy!==undefined&&!['INTERVAL_SCREEN','SECTOR_CLOCK'].includes(s.strategy))throw Error('Unsupported solver strategy.');
    if((s.result_offset??0)!==0)throw Error('Browser search does not support result paging.');
    // Clearly reported browser-specific interval screening, with hard work cap.
    const requestedBudget=finite(s.max_nodes??300000,'Node budget',1,5000000);
    if(!Number.isInteger(requestedBudget))throw Error('Node budget must be integer.');
    const budget=Math.min(300000,requestedBudget),res=finite(s.resolution_seconds??1,'Resolution seconds',.1,86400)/86400;
    const cell=finite(s.initial_cell_days??32,'Initial cell days',.125,365),limit=finite(s.max_results??20,'Results limit',1,1000);
    if(!Number.isInteger(limit))throw Error('Results limit must be integer.');
    if(!Array.isArray(req.constraints)||!req.constraints.length||req.constraints.length>64)throw Error('Supply 1–64 explicit constraints.');
    const used=new Set(),ayaRate=.3*600*360/D.civilDays;
    const body=b=>{if(!D.bodies.includes(b))throw Error('Unsupported body: '+b);return b;};
    const constraints=req.constraints.map((c,i)=>{
      if(!c||typeof c!=='object')throw Error('Invalid constraint.');
      const id=c.id??'C'+(i+1),kind=c.kind;
      if(typeof id!=='string'||!id.trim()||used.has(id))throw Error('Constraint IDs must be unique.');
      used.add(id);
      const f=c.frame??frame;if(!['nirayana','tropical'].includes(f))throw Error('Unsupported longitude frame.');
      const rate=b=>m.lonBounds[b]+(f==='tropical'?ayaRate:0);
      if(kind==='longitude'){
        KEYS(c,['id','kind','body','longitude_deg','tolerance_deg','frame'],id);
        const b=body(c.body);return {id,kind,b,f,target:mod(finite(c.longitude_deg,id+' longitude',0,360)),radius:finite(c.tolerance_deg,id+' tolerance',1e-7,180),speed:rate(b),circular:true};
      }
      if(kind==='relative_longitude'){
        KEYS(c,['id','kind','first','second','difference_deg','tolerance_deg','frame'],id);
        const b=body(c.first),other=body(c.second);if(b===other)throw Error('Distinct relative bodies required.');
        return {id,kind,b,other,f,target:mod(finite(c.difference_deg,id+' difference',-360,360)),radius:finite(c.tolerance_deg,id+' tolerance',1e-7,180),speed:rate(b)+rate(other),circular:true};
      }
      if(kind==='ecliptic_latitude'){
        KEYS(c,['id','kind','body','latitude_deg','tolerance_deg'],id);
        const b=body(c.body);if(['Rahu','Ketu'].includes(b))throw Error('Nodes have no physical latitude observation.');
        return {id,kind,b,f,target:finite(c.latitude_deg,id+' latitude',-90,90),radius:finite(c.tolerance_deg,id+' tolerance',1e-7,180),speed:m.latBounds[b],circular:false};
      }
      if(kind==='obliquity'){
        KEYS(c,['id','kind','obliquity_deg','tolerance_deg','basis'],id);
        const basis=c.basis??'SS_TABULAR';
        if(!['SS_TABULAR','SS_CONTINUOUS'].includes(basis))throw Error('Invalid obliquity observation basis.');
        return {id,kind,target:finite(c.obliquity_deg,id+' angle',0,90),radius:finite(c.tolerance_deg,id+' tolerance',1e-7,90),
          speed:0,circular:false,fixed:basis==='SS_TABULAR'?D.obliquity.ss_tabular_deg:D.obliquity.ss_continuous_deg};
      }
      throw Error('Constraint '+id+' ('+kind+') requires the full Python solver. It has not been ignored.');
    }).sort((a,b)=>a.speed/a.radius-b.speed/b.radius);
    return {m,witness,sign,frame,start,end,latitude,longitude,eps,budget,requestedBudget,res,cell,limit,constraints,obMode};
  }
  function constraintValue(c,at) {
    if(c.kind==='obliquity')return c.fixed;
    const p=at(c.b);
    if(c.kind==='ecliptic_latitude')return p.latitude;
    if(c.kind==='relative_longitude')return mod(p[c.f]-at(c.other)[c.f]);
    return p[c.f];
  }
  const residual=(c,x)=>c.circular?wrap(x-c.target):x-c.target;
  async function search(req,onProgress=()=>{},cancel=()=>false){
    const cfg=parseRequest(req),{m,start,end,cell,res,budget,constraints}=cfg;
    const n=Math.min(150000,Math.max(1,Math.ceil((end-start)/cell)));
    const stack=[];for(let i=n-1;i>=0;i--)stack.push([start+(end-start)*i/n,start+(end-start)*(i+1)/n]);
    const accepted=[],boundary=[],excluded=Object.fromEntries(constraints.map(c=>[c.id,0]));
    const rejection=Object.fromEntries(constraints.map(c=>[c.id,null]));
    let nodes=0,rejected=0,stopped=false;
    while(stack.length&&nodes<budget){
      if(cancel()){stopped=true;break;}
      const [lo,hi]=stack.pop(),mid=lo+(hi-lo)/2,half=Math.max(mid-lo,hi-mid);
      const cache={},at=b=>cache[b]??(cache[b]=m.planet(mid,b,false));
      let bad=null,inside=true;
      for(const c of constraints){
        const v=constraintValue(c,at),d=Math.abs(residual(c,v)),exc=c.kind==='obliquity'?0:c.speed*half+GUARD;
        if(!Number.isFinite(v)||!Number.isFinite(d))throw Error('Nonfinite search value: '+c.id);
        if(d-exc>c.radius){bad=c;const excess=d-exc-c.radius;if(rejection[c.id]===null||excess<rejection[c.id].excess)rejection[c.id]={excess,mid,predicted:v,lowerResidual:d-exc};break;}
        if(!(c.kind==='obliquity'?d<=c.radius:(c.circular&&c.radius===180)||d+exc<c.radius))inside=false;
      }
      nodes++;
      if(bad){excluded[bad.id]++;rejected++;}
      else if(inside)accepted.push([lo,hi,true]);
      else if(hi-lo<=res||mid<=lo||mid>=hi)boundary.push([lo,hi,false]);
      else stack.push([mid,hi],[lo,mid]);
      if(nodes%1024===0){onProgress({nodes,rejected,pending:stack.length,confirmed:accepted.length,boundary:boundary.length});await new Promise(r=>setTimeout(r,0));}
    }
    const merged=[];
    for(const [lo,hi,confirmed] of accepted.concat(boundary).sort((a,b)=>a[0]-b[0])){
      let g=merged[merged.length-1];
      if(!g||lo>g.end){g={start:lo,end:hi,confirmed:false,best:null};merged.push(g);}
      else g.end=Math.max(g.end,hi);
      if(confirmed){g.confirmed=true;if(!g.best||hi-lo>g.best[1]-g.best[0])g.best=[lo,hi];}
    }
    const complete=!stack.length&&!stopped;
    const result=merged.slice(0,cfg.limit).map(g=>{
      const p=g.best??[g.start,g.end],t=p[0]+(p[1]-p[0])/2,cache={},at=b=>cache[b]??(cache[b]=m.planet(t,b,false));
      const checks=constraints.map(c=>{const value=constraintValue(c,at),error=residual(c,value);return {id:c.id,predicted:value,target:c.target,error,tolerance:c.radius,match:Math.abs(error)<=c.radius};});
      if(g.confirmed&&!checks.every(c=>c.match))throw Error('Confirmed interval failed representative replay.');
      return {start_native_day:g.start,end_native_day:g.end,start_utc:timestamp(g.start),end_utc:timestamp(g.end),
        representative_native_day:t,representative_utc:timestamp(t),confirmed:g.confirmed,checks};
    });
    const confirmed=merged.filter(g=>g.confirmed).length;
    const status=stopped?'CANCELLED':!complete?'SEARCH_BUDGET_EXHAUSTED':!merged.length?'NO_MATCH_WITHIN_BROWSER_MODEL':merged.length===1&&confirmed?'FEASIBLE_UNIQUE_WINDOW':merged.length>1?'MULTIPLE_CANDIDATE_WINDOWS':'BOUNDARY_UNRESOLVED';
    onProgress({nodes,rejected,pending:stack.length,confirmed:accepted.length,boundary:boundary.length});
    return {status,search_complete:complete,algorithm:'BROWSER_INTERVAL_SCREEN',candidate_windows:merged.length,confirmed_windows:confirmed,
      evaluated_intervals:nodes,rejected_intervals:rejected,pending_intervals:stack.length,requested_node_budget:cfg.requestedBudget,effective_node_budget:budget,
      input_origin_basis:req.coordinate_origin?'EXPLICIT':'LEGACY_ASSUMED_GEOCENTRIC',witness:cfg.witness,ayana_sign:cfg.sign,zodiac:cfg.frame,
      first_exclusions:excluded,closest_rejections:rejection,results:result,
      qualification:'Browser source-model screening only; confirmed intervals are conditional, not independently observed birth dates. Full rational replay and the other constraint types require the Python engine.'};
  }
  root.SS_ENGINE={model,mod,wrap,spherical,unit,coords,rotate,separation,stars,nativeDay,utcDay,yearStart,timestamp,parseUTC,parseRequest,search};
})(window);
