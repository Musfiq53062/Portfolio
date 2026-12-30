(function () {
  const q = (s, p = document) => p.querySelector(s);
  const all = (s, p = document) => [...p.querySelectorAll(s)];
  const root = document.documentElement;
  const theme = q('[data-theme-toggle]');
  function renderTheme() {
    if (!theme) return;
    const dark = root.dataset.theme === 'dark';
    theme.setAttribute('aria-pressed', String(dark));
    theme.setAttribute('aria-label', dark ? 'Switch to light theme' : 'Switch to dark theme');
    theme.title = dark ? 'Light theme' : 'Dark theme';
    q('[data-theme-label]', theme).textContent = dark ? '☀' : '☾';
  }
  theme?.addEventListener('click', () => {
    root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
    try { localStorage.setItem('portfolio-theme', root.dataset.theme); } catch {}
    renderTheme();
  });
  renderTheme();
  const toggle = q('[data-menu-toggle]'), menu = q('[data-menu]');
  function closeMenu() { if (menu && toggle) { menu.classList.remove('open'); toggle.setAttribute('aria-expanded','false'); } }
  toggle?.addEventListener('click', () => {
    const expanded = menu.classList.toggle('open');
    toggle.setAttribute('aria-expanded', String(expanded));
  });
  all('a', menu || document.createElement('div')).forEach(a=>a.addEventListener('click', closeMenu));
  document.addEventListener('keydown',e=>{ if(e.key==='Escape') closeMenu(); });
  const header=q('.site-header');
  const refreshHeader=()=>header?.classList.toggle('scrolled',window.scrollY>24);
  if(header){refreshHeader();addEventListener('scroll',refreshHeader,{passive:true});}
  if(menu && window.IntersectionObserver && document.querySelector('#top')){
    const navLinks=all('a',menu);
    const activeObserver=new IntersectionObserver(entries=>{
      const match=entries.find(entry=>entry.isIntersecting);
      if(match)navLinks.forEach(link=>{
        if(link.hash==='#'+match.target.id)link.setAttribute('aria-current','true');
        else link.removeAttribute('aria-current');
      });
    },{rootMargin:'-45% 0px -50% 0px'});
    all('main section[id]').forEach(section=>activeObserver.observe(section));
  }
  const command=q('#command-dialog'),commandInput=q('#command-search');
  if(command && commandInput && typeof command.showModal==='function'){
    const items=all('[data-command-item]',command),commandEmpty=q('[data-command-empty]',command);
    let trigger=null;
    function applyCommand(){
      const term=commandInput.value.trim().toLocaleLowerCase();let count=0;
      items.forEach(item=>{
        item.hidden=!item.dataset.search.toLocaleLowerCase().includes(term);
        if(!item.hidden)count++;
      });
      commandEmpty.hidden=count!==0;
    }
    function openCommand(){
      if(command.open)return;
      trigger=document.activeElement;commandInput.value='';applyCommand();command.showModal();commandInput.focus();
    }
    q('[data-command-open]')?.addEventListener('click',openCommand);
    q('[data-command-close]',command)?.addEventListener('click',()=>command.close());
    commandInput.addEventListener('input',applyCommand);
    commandInput.addEventListener('keydown',event=>{
      if(event.key==='ArrowDown'){const first=items.find(item=>!item.hidden);if(first){event.preventDefault();q('a',first).focus();}}
      if(event.key==='Enter'){const first=items.find(item=>!item.hidden);if(first){event.preventDefault();q('a',first).click();}}
    });
    command.addEventListener('close',()=>trigger?.focus());
    command.addEventListener('click',event=>{if(event.target===command)command.close();else if(event.target.closest('a'))command.close();});
    addEventListener('keydown',event=>{if((event.ctrlKey||event.metaKey)&&event.key.toLowerCase()==='k'){event.preventDefault();openCommand();}});
  }
  const filters=all('[data-filter]'), cards=all('[data-project]'), search=q('#project-search'), more=q('[data-more]'), count=q('[data-project-count]'), empty=q('[data-no-results]');
  let category='all', limit=6;
  function applyFilters() {
    const term=(search?.value||'').trim().toLocaleLowerCase();
    let n=0, matched=0;
    for(const c of cards) {
      const hit=(category==='all'||c.dataset.category===category) && (!term||c.dataset.project.toLocaleLowerCase().includes(term));
      if(hit) matched++;
      c.hidden = !hit || n>=limit;
      if(hit) n++;
    }
    filters.forEach(f=>{f.setAttribute('aria-pressed',String(f.dataset.filter===category));});
    if(count) count.textContent = matched ? `Showing ${Math.min(limit,matched)} of ${matched} projects` : 'No matching projects';
    if(more) more.hidden = matched<=limit;
    if(empty) empty.hidden = matched>0;
  }
  if(cards.length){
    filters.forEach(f=>f.addEventListener('click',()=>{category=f.dataset.filter;limit=6;applyFilters();}));
    search?.addEventListener('input',()=>{limit=6;applyFilters();});
    more?.addEventListener('click',()=>{limit+=6;applyFilters();});
    applyFilters();
  }
  const gallery=all('[data-gallery-item]');
  const dialog=q('#gallery-dialog');
  if (gallery.length && dialog && typeof dialog.showModal==='function') {
    let at=0, last=null;
    const img=q('img',dialog), caption=q('figcaption',dialog), previous=q('[data-gallery-prev]',dialog), next=q('[data-gallery-next]',dialog);
    function show(i){at=(i+gallery.length)%gallery.length;const a=gallery[at];img.src=a.href; img.alt=a.dataset.alt; caption.textContent=a.dataset.caption||a.dataset.alt; previous.hidden=next.hidden=gallery.length<2;}
    gallery.forEach((a,i)=>a.addEventListener('click',e=>{ e.preventDefault();last=a;show(i);dialog.showModal();q('[data-gallery-close]',dialog).focus();}));
    previous.addEventListener('click',()=>show(at-1));next.addEventListener('click',()=>show(at+1));
    q('[data-gallery-close]',dialog).addEventListener('click',()=>dialog.close());
    dialog.addEventListener('close',()=>last?.focus());
    dialog.addEventListener('keydown',e=>{if(e.key==='ArrowRight')show(at+1);if(e.key==='ArrowLeft')show(at-1);});
    dialog.addEventListener('click',e=>{if(e.target===dialog)dialog.close();});
  }
  const stats=q('[data-github-summary]');
  if(stats){
    const status=q('[data-github-status]', stats);
    let requested=false, observer;
    function requestMetrics(){
      if(requested)return;
      requested=true;observer?.disconnect();
      if(status)status.textContent='Loading GitHub public metrics…';
      fetch('https://api.github.com/users/Musfiq53062',{headers:{Accept:'application/vnd.github+json'}}).then(r=>{if(!r.ok) throw Error('GitHub unavailable'); return r.json();}).then(d=>{
        for(const key of ['public_repos','followers','following']){
          const field=q(`[data-stat="${key}"]`,stats);
          if(field && Number.isFinite(d[key])) field.textContent=String(d[key]);
        }
        if(status) status.textContent='Source: GitHub public API · fetched just now';
      }).catch(()=>{ if(status) status.textContent='GitHub metrics currently unavailable. Visit the live profile for current numbers.'; });
    }
    if('IntersectionObserver' in window){
      observer=new IntersectionObserver(entries=>{if(entries.some(e=>e.isIntersecting))requestMetrics();},{rootMargin:'320px'});
      observer.observe(stats);
      q('#github')?.addEventListener('focusin',requestMetrics,{once:true});
    }else requestMetrics();
  }
})();
