/* Hash-based documentation navigation with filterable static records. */
(() => {
  'use strict';
  const $ = x => document.getElementById(x);
  const pages = [...document.querySelectorAll('.atlas-page')];
  const topics = [...document.querySelectorAll('.atlas-nav a[data-topic]')];
  const groups = [...document.querySelectorAll('.nav-group')];
  const mobile = matchMedia('(max-width: 840px)');
  let active = null, drawer = false, desktopCollapsed = false;
  document.documentElement.classList.add('atlas-ready');
  function updateMenu() {
    document.body.classList.toggle('drawer-open', mobile.matches && drawer);
    document.body.classList.toggle('sidebar-collapsed', !mobile.matches && desktopCollapsed);
    const open = mobile.matches ? drawer : !desktopCollapsed;
    $('nav-toggle').setAttribute('aria-expanded', String(open));
    $('nav-toggle').setAttribute('aria-label',open?'Hide navigation':'Show navigation');
    $('atlas-sidebar').inert=!open;
    document.querySelector('.sidebar-overlay').hidden=!(mobile.matches&&drawer);
  }
  $('nav-toggle').addEventListener('click', () => {
    if(mobile.matches) drawer=!drawer; else desktopCollapsed=!desktopCollapsed;
    updateMenu();if(mobile.matches&&drawer)$('nav-search').focus();
  });
  document.querySelector('.sidebar-overlay').addEventListener('click',()=>{drawer=false;updateMenu();$('nav-toggle').focus()});
  document.addEventListener('keydown', ev=>{if(ev.key==='Escape'&&drawer){drawer=false;updateMenu();$('nav-toggle').focus();}});
  mobile.addEventListener('change',()=>{drawer=false;updateMenu();});
  updateMenu();
  function route({focus=false}={}) {
    let hash;
    try { hash=decodeURIComponent(location.hash.slice(1)); } catch (_) {hash='overview';}
    if(hash==='atlas-main')return;
    const target=$(hash||'overview')||$('overview');
    const next=target.closest('.atlas-page')||$('overview');
    for(const p of pages) p.hidden=p!==next;
    active=next;
    const label=next.dataset.title||'Overview',group=next.dataset.group||'Start here';
    $('crumb-title').textContent=label;
    $('crumb-group').textContent=group;
    document.title=label+' | Native Sūrya Siddhānta';
    for(const a of topics){
      const on=a.getAttribute('href')==='#'+next.id;
      if(on){a.setAttribute('aria-current','page');a.closest('details').open=true;}
      else a.removeAttribute('aria-current');
    }
    for(const frame of next.querySelectorAll('iframe[data-src]')) {
      if(!frame.getAttribute('src')) frame.setAttribute('src',frame.dataset.src);
    }
    drawer=false;updateMenu();
    if(target!==next&&next.contains(target)){
      if(target.hidden){const parent=target.closest('[id]');if(parent)parent.hidden=false;}
      for(let el=target;el&&el!==next;el=el.parentElement)if(el.tagName==='DETAILS')el.open=true;
      requestAnimationFrame(()=>target.scrollIntoView({block:'start'}));
    } else {
      window.scrollTo(0,0);
      if(focus)$('atlas-main').focus({preventScroll:true});
    }
  }
  window.addEventListener('hashchange',()=>route({focus:true}));
  document.addEventListener('click',ev=>{
    const link=ev.target.closest('a[href^="#"]');
    if(!link)return;
    if(link.hash===location.hash){route({focus:link.closest('.atlas-nav')!==null});}
  });
  route();
  const norm=s=>s.normalize('NFKD').replace(/\p{M}/gu,'').toLowerCase();
  $('nav-search').addEventListener('input', ()=>{
    const q=norm($('nav-search').value.trim());
    let matches=0;
    for(const group of groups){
      let groupMatches=0;
      for(const a of group.querySelectorAll('a')){
        const show=!q||norm(a.textContent+' '+a.dataset.topic).includes(q);
        a.hidden=!show;if(show){matches++;groupMatches++;}
      }
      group.hidden=!groupMatches;
      if(q&&groupMatches)group.open=true;
    }
    $('nav-empty').hidden=matches>0;
  });
  $('nav-search').addEventListener('keydown',ev=>{
    if(ev.key==='Enter'){const a=topics.find(a=>!a.hidden&&!a.closest('.nav-group').hidden);if(a){ev.preventDefault();a.click();}}
  });
  const filterCache=new Map();
  function applyFilter(id){
    const query=document.querySelector('[data-filter-for="'+id+'"]');
    const select=document.querySelector('[data-chapter-for="'+id+'"]');
    const count=document.querySelector('[data-count-for="'+id+'"]');
    const parent=$(id);if(!parent||!query||!count)return;
    let records=filterCache.get(id);
    if(!records){
      records=[...parent.querySelectorAll('[data-record]')].map(node=>({node,text:norm(node.textContent),chapters:(node.dataset.chapters||'').match(/\d+/g)||[]}));
      filterCache.set(id,records);
    }
    const terms=norm(query.value.trim()).split(/\s+/).filter(Boolean);let visible=0;
    for(const r of records){
      const show=terms.every(q=>r.text.includes(q))&&(!select?.value||r.chapters.includes(select.value));
      r.node.hidden=!show;if(show)visible++;
    }
    count.textContent=visible.toLocaleString()+' / '+records.length.toLocaleString()+' records';
  }
  document.querySelectorAll('[data-filter-for]').forEach(input=>input.addEventListener('input',()=>applyFilter(input.dataset.filterFor)));
  document.querySelectorAll('[data-chapter-for]').forEach(input=>input.addEventListener('change',()=>applyFilter(input.dataset.chapterFor)));
  for(const button of document.querySelectorAll('[data-copy]')){
    button.addEventListener('click',async ()=>{
      const src=$(button.dataset.copy);
      try {await navigator.clipboard.writeText(src.textContent);button.textContent='Copied';}
      catch(_){button.textContent='Copy unavailable — select JSON';}
      setTimeout(()=>{button.textContent='Copy JSON';},3500);
    });
  }
})();
