(function(){
'use strict';
const D=window.SS_DATA,E=window.SS_ENGINE,$=id=>document.getElementById(id);
const COLORS={Sun:'#f1cc76',Moon:'#9bd9f5',Mercury:'#76d5c0',Venus:'#f5a9c7',Mars:'#fa886f',Jupiter:'#e4b576',Saturn:'#c5a7ee',Rahu:'#a5bacb',Ketu:'#8097ad'};
const SHORT={Sun:'Su',Moon:'Mo',Mercury:'Me',Venus:'Ve',Mars:'Ma',Jupiter:'Ju',Saturn:'Sa',Rahu:'Ra',Ketu:'Ke'};
const NAK=['Aśv','Bha','Kṛt','Roh','Mṛg','Ārd','Pun','Puṣ','Āśl','Mag','PPh','UPh','Has','Cit','Svā','Viś','Anu','Jye','Mūl','PAṣ','UAṣ','Śra','Dha','Śat','Pbh','Ubh','Rev'];
const RASI=['Ar','Ta','Ge','Ca','Le','Vi','Li','Sc','Sg','Cp','Aq','Pi'];
const START=E.yearStart(1500),END=E.yearStart(2031)-1/86400;
let t=D.sampleDay,selection='Sun',playing=0,chart=null,lastSearch=null,busy=false,cancel=false,scheduled=false;
const fmt=(x,n=6)=>x===null||x===undefined?'—':Number(x).toFixed(n);
const name=x=>x.toLowerCase().split('_').map(w=>w[0].toUpperCase()+w.slice(1)).join(' ');
const el=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text!==undefined)n.textContent=text;return n;};
function svg(tag,attr={},content){
  const e=document.createElementNS('http://www.w3.org/2000/svg',tag);
  for(const [k,v] of Object.entries(attr))e.setAttribute(k,v);
  if(content!==undefined)e.textContent=content;
  return e;
}
function nval(id,lo,hi){if($(id).value.trim()==='')throw Error('Enter '+id+'.');const x=Number($(id).value);if(!Number.isFinite(x)||x<lo||x>hi)throw Error(id+' outside '+lo+'…'+hi+'.');return x;}
function options(){
  const witness=$('witness').value,sign=Number($('sign').value),frame=$('frame').value,mode=$('obmode').value;
  const eps=mode==='CALLER_SUPPLIED'?nval('epsilon',.001,89.999):mode==='SS_TABULAR'?D.obliquity.ss_tabular_deg:D.obliquity.ss_continuous_deg;
  return {witness,sign,frame,mode,eps,latitude:nval('lat',-90,90),longitude:nval('lon',-180,180)};
}
function dateFields(){
  $('native').value=t.toFixed(10);
  const s=E.timestamp(t);
  $('utc').value=/^\d{4}-/.test(s)?s.slice(0,19):'';
  $('timeline').value=Math.round(10000*Math.min(1,Math.max(0,(t-START)/(END-START))));
}
function setDay(v){if(!Number.isFinite(v)||Math.abs(v)>5e6)throw Error('Native day outside supported range.');t=v;dateFields();render();}
function control(fn){try{fn();$('controlError').hidden=true;}catch(e){$('controlError').textContent=e.message;$('controlError').hidden=false;}}
function point(a,r){const k=a*Math.PI/180;return [320+r*Math.cos(k),320-r*Math.sin(k)];}
function line(parent,a,r1,r2,attrs){const [x1,y1]=point(a,r1),[x2,y2]=point(a,r2);parent.append(svg('line',{x1,y1,x2,y2,...attrs}));}
function textAt(parent,a,r,content,attrs){const[x,y]=point(a,r);parent.append(svg('text',{x,y,'text-anchor':'middle','dominant-baseline':'middle',...attrs},content));}
function dot(parent,a,r,size,color,label){
  const[cx,cy]=point(a,r),node=svg('circle',{cx,cy,r:size,fill:color,stroke:'#0b1b2c','stroke-width':.9});
  node.append(svg('title',{},label));parent.append(node);return [cx,cy];
}
function drawClock(rows,stars,o,aya){
  const s=$('clock');s.replaceChildren(svg('title',{id:'clockTitle'},'Geocentric three-shell sector clock'),svg('desc',{id:'clockDesc'},'Planets shown as native longitude needles with source star directions. Ring radii are normalized.'));
  const layer=svg('g');s.append(layer);
  for(const [r,fill,stroke,w] of [[287,'#0b2334','#51728a',1],[248,'#0b1d2c','#426176',1],[204,'#112b3b','#456376',1],[170,'#102335','#527288',1],[62,'#173e52','#6a8794',1.5]]) layer.append(svg('circle',{cx:320,cy:320,r,fill,stroke,'stroke-width':w}));
  // 27 fixed source sectors, shifted together in the tropical display.
  const shift=o.frame==='tropical'?aya:0;
  for(let i=0;i<27;i++){
    const a=i*360/27+shift;
    line(layer,a,248,287,{stroke:'#496478','stroke-width':.7});
    textAt(layer,a+180/27,268,NAK[i],{fill:'#b9cbd8','font-size':10.5,'font-weight':550});
  }
  // 12 sectors in the chosen longitude frame; fine ten-degree tick marks.
  for(let i=0;i<36;i++){const a=i*10;line(layer,a,198,i%3===0?249:204,{stroke:i%3===0?'#557387':'#577488','stroke-width':i%3===0?.75:.6,'stroke-opacity':i%3===0?.65:.85});}
  for(let i=0;i<12;i++)textAt(layer,i*30+15,219,RASI[i],{fill:'#91aabd','font-size':11});
  for(let a=0;a<360;a+=90){line(layer,a,65,169,{stroke:'#537688','stroke-dasharray':'3 5','stroke-width':.7,'stroke-opacity':.65});textAt(layer,a,301,a+'°',{fill:'#9cb7c9','font-size':10});}
  const starGroup=svg('g');layer.append(starGroup);
  for(const star of stars){dot(starGroup,star[o.frame],242,2.8,'#b6c9d8',name(star.name)+' · '+fmt(star[o.frame],3)+'°');}
  const rays=svg('g');layer.append(rays);
  for(const p of rows){
    const selected=p.body===selection,sun=p.body==='Sun',moon=p.body==='Moon',node=['Rahu','Ketu'].includes(p.body),a=p[o.frame];
    line(rays,a,64,sun||moon?242:170,{stroke:COLORS[p.body],'stroke-width':selected?2.8:sun||moon?1.8:1.2,'stroke-opacity':selected||sun||moon?.95:.75,...(node?{'stroke-dasharray':'4 4'}:{})});
    dot(rays,a,170,sun?7:moon?6:selected?6:4.8,COLORS[p.body],p.body+' · '+fmt(a,6)+'°');
  }
  // Keep labels on their proper angular ray and move only radially when clustered.
  const positions=[];
  const ordered=[...rows].sort((a,b)=>Number(b.body===selection)-Number(a.body===selection));
  for(const p of ordered){
    const a=p[o.frame],selected=p.body===selection;let place;
    for(const r of [185,154,204,138,117,218]){
      const xy=point(a,r);
      if(!positions.some(q=>Math.hypot(q[0]-xy[0],q[1]-xy[1])<24)){place={r,xy};break;}
    }
    if(!place)place={r:185,xy:point(a,185)};
    positions.push(place.xy);
    textAt(layer,a,place.r,SHORT[p.body],{fill:COLORS[p.body],'font-size':selected?14:11.5,'font-weight':selected?800:700,stroke:'#0e2031','stroke-width':3,'paint-order':'stroke'});
  }
  layer.append(svg('circle',{cx:320,cy:320,r:37,fill:'#2c5c72',stroke:'#8eacba','stroke-width':1.2}));
  layer.append(svg('path',{d:'M283 320H357 M320 283V357 M291 298Q320 313 349 298 M291 342Q320 327 349 342',fill:'none',stroke:'#b2c8d0','stroke-opacity':.35,'stroke-width':1}));
  layer.append(svg('text',{x:320,y:324,'text-anchor':'middle',fill:'#edf7f8','font-weight':700,'font-size':13},'Earth'));
}
function dataLine(parent,label,value,cls=''){
  const row=el('div','data-line');row.append(el('span',cls,label),el('b','',value));parent.append(row);
}
function render(){
  const o=options(),m=E.model(o.witness,o.sign),aya=m.ayana(t),theta=m.theta(t,o.longitude);
  const rows=D.bodies.map(b=>{const p=m.planet(t,b);return {...p,...(!['Rahu','Ketu'].includes(b)?E.spherical(p,o.eps,m,theta,o.latitude):{ra:null,dec:null,sourceDec:null,altitude:null}),nakshatra:D.nakshatras[Math.floor(p.nirayana/(360/27))%27]};});
  const stars=E.stars(aya,o.eps);
  chart={profile:D.version,source_commit:D.source_commit,native_day:t,utc:E.timestamp(t),witness:o.witness,ayana_sign:o.sign,zodiac:o.frame,coordinate_origin:'GEOCENTRIC',obliquity_mode:o.mode,obliquity_deg:o.eps,ayana_deg:aya,location:{latitude_deg:o.latitude,longitude_deg:o.longitude},grahas:rows,qualification:'SS model positions; not observed sky or certified birth date.'};
  $('clockDate').textContent=chart.utc.replace('T',' ').replace('Z',' UTC');
  $('frameTag').textContent=name(o.frame);
  $('obValue').textContent=fmt(o.eps,6)+'°';$('obBasis').textContent=o.mode==='SS_TABULAR'?'SS II.28 · tabular inverse jyā':o.mode==='SS_CONTINUOUS'?'Continuous inverse sine · fixed':'Caller angle · not an epoch';
  $('ayValue').textContent=(aya>=0?'+':'')+fmt(aya,6)+'°';
  drawClock(rows,stars,o,aya);
  const sm=$('sunMoon');sm.replaceChildren();
  const sun=rows[0],moon=rows[1],elong=E.mod(moon.nirayana-sun.nirayana);
  dataLine(sm,'Sun',fmt(sun[o.frame],3)+'°','sun-text');dataLine(sm,'Moon',fmt(moon[o.frame],3)+'°','moon-text');
  dataLine(sm,'Moon − Sun',fmt(elong,3)+'°');dataLine(sm,'Tithi',String(Math.floor(elong/12)+1));
  const near=$('nearestStars');near.replaceChildren();
  for(const p of [sun,moon]){
    const u=E.unit(p.tropical,p.latitude),nearest=stars.map(s=>({s,d:E.separation(u,s.vec)})).sort((a,b)=>a.d-b.d)[0];
    if(nearest){dataLine(near,p.body,name(nearest.s.name));dataLine(near,'Separation',fmt(nearest.d,2)+'°');}
  }
  const trace=$('selectedTrace');trace.replaceChildren();const p=rows.find(x=>x.body===selection);
  dataLine(trace,'Graha',p.body);dataLine(trace,'Mean',fmt(p.mean,3)+'°');dataLine(trace,'True',fmt(p[o.frame],3)+'°');
  if(p.apsis!=null)dataLine(trace,'Mandocca',fmt(p.apsis,3)+'°');
  if(p.sighrocca!=null)dataLine(trace,'Śīghrocca',fmt(p.sighrocca,3)+'°');
  if(p.finalSighra)dataLine(trace,'Final karṇa',fmt(p.finalSighra.hypotenuse,3)+' jyā');
  if(p.sourceDec!=null){dataLine(trace,'SS declination',fmt(p.sourceDec,3)+'°');dataLine(trace,'Spherical decl.',fmt(p.dec,3)+'°');}
  const body=$('planetTable').tBodies[0];body.replaceChildren();
  for(const p of rows){
    const tr=el('tr',p.body===selection?'selected':'');
    const td=el('td');const bt=el('button','planet-link');bt.style.setProperty('--graha',COLORS[p.body]);bt.setAttribute('aria-pressed',String(p.body===selection));bt.append(el('i'),document.createTextNode(p.body));bt.onclick=()=>{selection=p.body;render();const selectedButton=[...$('planetTable').querySelectorAll('button')].find(x=>x.textContent===selection);selectedButton?.focus({preventScroll:true});};td.append(bt);tr.append(td);
    const values=[['Mean °',p.mean],['Nirayana °',p.nirayana],['Tropical °',p.tropical],['Vikṣepa °',p.ra===null?null:p.latitude],['RA °',p.ra],['Decl. °',p.dec],['Altitude °',p.altitude],['Nakṣatra',name(p.nakshatra)]];
    for(const [label,val] of values){const cell=el('td','',typeof val==='string'?val:fmt(val,4));cell.dataset.label=label;tr.append(cell);}body.append(tr);
  }
}
function setOptionRender(){if(!scheduled){scheduled=true;requestAnimationFrame(()=>{scheduled=false;control(render);});}}
function stop(){if(playing)clearInterval(playing);playing=0;$('play').textContent='▶ Play';$('play').setAttribute('aria-label','Play forward');}
function useCurrent(){
  if(!chart)return;
  const o=options(), req={mode:'birth_workflow',profile:'SS_BIRTH_WORKFLOW_V1',witness:o.witness,coordinate_origin:'GEOCENTRIC',zodiac:o.frame,ayana_sign:o.sign,search_window:{start_year:1500,end_year:2030,calendar:'GREGORIAN'},location:{latitude_deg:o.latitude,longitude_deg:o.longitude,timezone:'UTC'},obliquity_mode:o.mode,stars:[],constraints:chart.grahas.filter(p=>['Sun','Moon','Jupiter','Saturn'].includes(p.body)).map(p=>({id:p.body.toLowerCase(),kind:'longitude',body:p.body,longitude_deg:Number(p[o.frame].toFixed(6)),tolerance_deg:['Sun','Moon'].includes(p.body)?.035:.05})),solver:{strategy:'INTERVAL_SCREEN',resolution_seconds:1,initial_cell_days:32,max_nodes:300000,max_results:20}};
  if(o.mode==='CALLER_SUPPLIED')req.obliquity_deg=o.eps;
  $('request').value=JSON.stringify(req,null,2);
}
function download(data,filename){
  const blob=new Blob([typeof data==='string'?data:JSON.stringify(data,null,2)+'\n'],{type:'application/json'});
  const a=el('a');a.href=URL.createObjectURL(blob);a.download=filename;document.body.append(a);a.click();setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove();},1000);
}
function status(title,message,cls=''){$('searchStatus').className='search-state '+cls;$('searchStatus').replaceChildren(el('strong','',title),el('p','',message));}
function fillResults(out,req){
  lastSearch=out;$('exportSearch').disabled=false;
  $('resultMetrics').hidden=false;$('resultMetrics').replaceChildren();
  for(const [label,val] of [['Candidates',out.candidate_windows],['Confirmed windows',out.confirmed_windows],['Evaluated cells',out.evaluated_intervals]]){
    const m=el('div','metric');m.append(el('strong','',val.toLocaleString()),el('span','',label));$('resultMetrics').append(m);
  }
  const messages={NO_MATCH_WITHIN_BROWSER_MODEL:['No match','Search completed; no compatible time window under the browser model.','warn'],FEASIBLE_UNIQUE_WINDOW:['One feasible window','A conditional model alignment, not a certified birth date.','ok'],MULTIPLE_CANDIDATE_WINDOWS:['Multiple candidate windows','The input does not identify a unique time.','warn'],BOUNDARY_UNRESOLVED:['Boundary unresolved','At least one candidate interval could not be confirmed at the requested resolution.','warn'],SEARCH_BUDGET_EXHAUSTED:['Search budget exhausted','Some intervals remain unscreened. This is not a no-match conclusion.','warn'],CANCELLED:['Search cancelled','Results are partial.','warn']};
  status(...messages[out.status]);
  const list=$('resultList');list.replaceChildren();
  for(const r of out.results){
    const item=el('article','candidate'),head=el('div','candidate-head'),txt=el('div');txt.append(el('strong','',r.representative_utc.replace('T',' ')),el('p','',r.confirmed?'Confirmed interval':'Unresolved boundary'));
    const btn=el('button','ghost small','View clock');btn.onclick=()=>{
      control(()=>{stop();const cfg=E.parseRequest(req);$('witness').value=cfg.witness;$('sign').value=String(cfg.sign);$('frame').value=cfg.frame;$('obmode').value=cfg.obMode;$('epsilon').value=String(cfg.eps);$('customOb').hidden=cfg.obMode!=='CALLER_SUPPLIED';$('lat').value=cfg.latitude;$('lon').value=cfg.longitude;setDay(r.representative_native_day);$('observatory').scrollIntoView({behavior:'smooth'});});
    };
    head.append(txt,btn);item.append(head,el('p','',r.start_utc+' – '+r.end_utc));
    const checks=el('ul');for(const c of r.checks)checks.append(el('li','',c.id+': '+fmt(c.predicted,6)+'°, residual '+fmt(c.error,6)+'° '+(c.match?'✓':'✕')));item.append(checks);list.append(item);
  }
  if(out.candidate_windows>out.results.length)list.append(el('p','hint','Showing '+out.results.length+' of '+out.candidate_windows+' windows.'));
  $('diagnosticDetails').hidden=false;const re=$('rejectionList');re.replaceChildren();
  for(const [id,count] of Object.entries(out.first_exclusions)){const x=out.closest_rejections[id];const p=el('p','hint',id+': '+count.toLocaleString()+' first exclusions'+(x?' · smallest certified excess '+fmt(x.excess,6)+'°':''));re.append(p);}
}
async function run(){
  if(busy)return;let req,cfg;
  try{req=JSON.parse($('request').value);cfg=E.parseRequest(req);}catch(e){status('Invalid input',e.message,'error');$('resultMetrics').hidden=true;$('resultList').replaceChildren();$('diagnosticDetails').hidden=true;lastSearch=null;$('exportSearch').disabled=true;return;}
  busy=true;cancel=false;stop();$('runSearch').disabled=true;$('cancelSearch').disabled=false;$('exportSearch').disabled=true;
  $('resultMetrics').hidden=true;$('resultList').replaceChildren();$('diagnosticDetails').hidden=true;$('progress').hidden=false;
  $('searchProgress').max=cfg.budget;$('searchProgress').value=0;$('progressText').textContent='Preparing intervals…';
  status('Screening native time','Browser interval bounds · effective budget '+cfg.budget.toLocaleString()+' cells.','');
  try{await new Promise(r=>setTimeout(r,0));const out=await E.search(req,p=>{$('searchProgress').value=p.nodes;$('progressText').textContent=p.nodes.toLocaleString()+' cells evaluated · '+p.rejected.toLocaleString()+' rejected · '+p.pending.toLocaleString()+' pending';},()=>cancel);fillResults(out,req);}
  catch(e){status('Calculation failed',e.message,'error');lastSearch=null;}
  finally{busy=false;$('runSearch').disabled=false;$('cancelSearch').disabled=true;$('progress').hidden=true;}
}
$('utc').addEventListener('change',()=>control(()=>{stop();setDay(E.parseUTC($('utc').value));}));
$('native').addEventListener('change',()=>control(()=>{stop();setDay(nval('native',-5e6,5e6));}));
$('timeline').addEventListener('input',()=>{stop();t=START+(END-START)*Number($('timeline').value)/10000;dateFields();setOptionRender();});
$('back').onclick=()=>control(()=>{stop();setDay(t-Number($('step').value));});$('forward').onclick=()=>control(()=>{stop();setDay(t+Number($('step').value));});
$('play').onclick=()=>{if(playing){stop();return;}playing=setInterval(()=>control(()=>setDay(t+Number($('step').value))),250);$('play').textContent='Ⅱ Pause';$('play').setAttribute('aria-label','Pause animation');};
for(const id of ['frame','sign','witness','epsilon','lat','lon'])$(id).addEventListener('change',()=>control(render));
$('obmode').onchange=()=>control(()=>{$('customOb').hidden=$('obmode').value!=='CALLER_SUPPLIED';render();});
$('reset').onclick=()=>control(()=>{stop();selection='Sun';$('witness').value='GRETIL_NUMBER_WORDS';$('frame').value='tropical';$('sign').value='-1';$('obmode').value='SS_TABULAR';$('customOb').hidden=true;$('lat').value='0';$('lon').value='75.78';setDay(D.sampleDay);});
$('useCurrent').onclick=()=>control(useCurrent);$('runSearch').onclick=run;$('cancelSearch').onclick=()=>{cancel=true;};
$('downloadInput').onclick=()=>{try{const obj=JSON.parse($('request').value);download(obj,'ss-birth-input.json');}catch(e){status('Invalid JSON',e.message,'error');}};
$('exportChart').onclick=()=>{if(chart)download(chart,'ss-sector-chart.json');};$('exportSearch').onclick=()=>{if(lastSearch)download(lastSearch,'ss-browser-search.json');};
const kb=$('kaksaTable').tBodies[0];
for(const row of D.kaksa.rows){
 const tr=el('tr'),vals=[['Source rotor',name(row.rotor)],['Role',name(row.role)],['Derived',row.circumference_yojana.toLocaleString('en-US',{maximumFractionDigits:3})],['Printed',row.printed_circumference_yojana.toLocaleString('en-US')],['Difference',fmt(row.derived_minus_printed_yojana,3)]];
 for(const [label,val] of vals){const td=el('td','',val);td.dataset.label=label;tr.append(td);}if(!row.printed_agrees_nearest_integer){tr.style.color='var(--danger)';tr.title='Printed value differs from the source revolution-count quotient.';}kb.append(tr);
}
control(()=>{dateFields();render();useCurrent();});
})();
