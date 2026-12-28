/* Hash-based documentation navigation with filterable static records. */
(() => {
  'use strict';
  const $ = x => document.getElementById(x);
  const pages = [...document.querySelectorAll('.atlas-page')];
  const topics = [...document.querySelectorAll('.atlas-nav a[data-topic]')];
  const groups = [...document.querySelectorAll('.nav-group')];
  const formulaChapters = [...document.querySelectorAll('[data-formula-chapter]')];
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
  // Native details[name] supplies the accordion semantics. Explicitly close
  // siblings as well for browsers without the named-details implementation.
  function openMenu(group) {
    if(!group)return;
    for(const other of groups)if(other!==group)other.open=false;
    group.open=true;
  }
  for(const group of groups)group.addEventListener('toggle',()=>{
    if(group.open)for(const other of groups)if(other!==group&&other.open)other.open=false;
  });
  function route({focus=false}={}) {
    let hash;
    try { hash=decodeURIComponent(location.hash.slice(1)); } catch (_) {hash='overview';}
    if(hash==='atlas-main')return;
    const target=$(hash||'overview')||$('overview');
    const next=target.closest('.atlas-page')||$('overview');
    for(const p of pages) p.hidden=p!==next;
    active=next;
    const formulaChapter=target.closest('[data-formula-chapter]');
    const topicId=formulaChapter?.id||next.id;
    const selectedTopic=topics.find(a=>a.getAttribute('href')==='#'+topicId);
    const label=formulaChapter?'Formulas · '+selectedTopic.dataset.label:next.dataset.title||'Overview',group=next.dataset.group||'Start here';
    $('crumb-title').textContent=label;
    $('crumb-group').textContent=group;
    document.title=label+' | Native Sūrya Siddhānta';
    for(const a of topics){
      const on=a===selectedTopic;
      if(on)a.setAttribute('aria-current','page');
      else a.removeAttribute('aria-current');
    }
    // Selecting a topic finishes the menu search and reveals its siblings.
    if($('nav-search').value){
      $('nav-search').value='';
      for(const a of topics)a.hidden=false;
      for(const g of groups)g.hidden=false;
      $('nav-empty').hidden=true;
    }
    openMenu(selectedTopic?.closest('.nav-group'));
    // A direct chapter or formula link must not disappear behind a stale filter.
    if(formulaChapter){
      const q=$('formula-records-query'), select=$('formula-records-select');
      if(q.value||select.value){q.value='';select.value='';applyFilter('formula-records');}
      for(const chapter of formulaChapters)chapter.open=chapter===formulaChapter;
    }
    if(target.matches('.issue-card') && target.hidden)clearIssueFilters();
    // Following a verse, reference or formula cross-link restores filtered records.
    const container=target.closest('[data-record]')?.closest('[id^="chapter-records-"], #reference-records');
    if(container){
      const q=document.querySelector('[data-filter-for="'+container.id+'"]');
      if(q&&q.value){q.value='';applyFilter(container.id);}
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
    }
    const expanded=groups.find(g=>g.open&&!g.hidden);
    const selected=topics.find(a=>a.getAttribute('aria-current')==='page'&&!a.hidden)?.closest('.nav-group');
    if(q)openMenu(expanded||selected||groups.find(g=>!g.hidden));
    else if(!expanded)openMenu(selected||groups[0]);
    $('nav-empty').hidden=matches>0;
  });
  $('nav-search').addEventListener('keydown',ev=>{
    if(ev.key==='Enter'){const a=topics.find(a=>!a.hidden&&!a.closest('.nav-group').hidden&&a.closest('.nav-group').open)||topics.find(a=>!a.hidden&&!a.closest('.nav-group').hidden);if(a){ev.preventDefault();a.click();}}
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
    const status=id==='issue-records'?$('issue-status').value:'';
    const area=id==='issue-records'?$('issue-area').value:'';
    const terms=norm(query.value.trim()).split(/\s+/).filter(Boolean);let visible=0;
    const unique=new Set();
    for(const r of records){
      const show=(!status||r.node.dataset.status===status)&&(!area||r.node.dataset.area===area)&&terms.every(q=>r.text.includes(q))&&(!select?.value||r.chapters.includes(select.value));
      r.node.hidden=!show;if(show){visible++;if(r.node.dataset.formulaId)unique.add(r.node.dataset.formulaId);}
    }
    if(id==='formula-records'){
      const filtered=terms.length>0||!!select?.value;
      for(const chapter of formulaChapters){
        const matches=[...chapter.querySelectorAll('[data-record]')].filter(r=>!r.hidden).length;
        chapter.hidden=matches===0;
        chapter.querySelector('[data-chapter-count]').textContent=matches+' '+(matches===1?'formula':'formulas');
        if(filtered)chapter.open=matches>0;
      }
      count.textContent=unique.size.toLocaleString()+' unique formulas · '+visible.toLocaleString()+' chapter links';
    }else {
      if(id==='reference-records'){
        for(const group of parent.querySelectorAll('.reference-group')){
          group.hidden=![...group.querySelectorAll('[data-record]')].some(node=>!node.hidden);
        }
      }
      count.textContent=visible.toLocaleString()+' / '+records.length.toLocaleString()+' records';
    }
  }
  document.querySelectorAll('[data-filter-for]').forEach(input=>input.addEventListener('input',()=>applyFilter(input.dataset.filterFor)));
  document.querySelectorAll('[data-chapter-for]').forEach(input=>input.addEventListener('change',()=>applyFilter(input.dataset.chapterFor)));
  $('expand-formulas').addEventListener('click',()=>{for(const chapter of formulaChapters)if(!chapter.hidden)chapter.open=true;});
  $('collapse-formulas').addEventListener('click',()=>{for(const chapter of formulaChapters)chapter.open=false;});
  for(const button of document.querySelectorAll('[data-copy]')){
    button.addEventListener('click',async ()=>{
      const src=$(button.dataset.copy);
      try {await navigator.clipboard.writeText(src.textContent);button.textContent='Copied';}
      catch(_){button.textContent='Copy unavailable — select JSON';}
      setTimeout(()=>{button.textContent='Copy JSON';},3500);
    });
  }
  function clearIssueFilters(){
    for(const key of ['issue-query','issue-status','issue-area'])$(key).value='';
    applyFilter('issue-records');
  }
  for(const key of ['issue-status','issue-area'])$(key).addEventListener('change',()=>applyFilter('issue-records'));
  $('issue-reset').addEventListener('click',clearIssueFilters);
  applyFilter('formula-records');
  route();
})();
