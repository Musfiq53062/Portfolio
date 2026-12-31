(function () {
  const q = (s, p = document) => p.querySelector(s);
  const all = (s, p = document) => [...p.querySelectorAll(s)];
  const root = document.documentElement;
  const normalize = value => value.normalize('NFKC').toLowerCase().trim();
  const matches = (term, value) => normalize(term).split(/\s+/).every(word=>normalize(value).includes(word));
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
  function closeMenu(restoreFocus=false) { if (menu && toggle) { const wasOpen=menu.classList.contains('open'); menu.classList.remove('open'); toggle.setAttribute('aria-expanded','false'); toggle.setAttribute('aria-label','Open navigation'); if(restoreFocus && wasOpen) toggle.focus(); } }
  toggle?.addEventListener('click', () => {
    const expanded = menu.classList.toggle('open');
    toggle.setAttribute('aria-expanded', String(expanded));
    toggle.setAttribute('aria-label', expanded ? 'Close navigation' : 'Open navigation');
  });
  all('a', menu || document.createElement('div')).forEach(a=>a.addEventListener('click', () => closeMenu()));
  document.addEventListener('keydown',e=>{ if(e.key==='Escape' && !document.querySelector('dialog[open]')) closeMenu(true); });
  const desktop=window.matchMedia('(min-width:951px)');
  desktop.addEventListener?.('change',()=>{if(desktop.matches)closeMenu();});
  document.addEventListener('pointerdown',e=>{if(menu?.classList.contains('open') && !e.target.closest('.site-header'))closeMenu();});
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
    let trigger=null, destination=null;
    function applyCommand(){
      const term=commandInput.value.trim().toLocaleLowerCase();let count=0;
      items.forEach(item=>{
        item.hidden=!matches(term,item.dataset.search);
        if(!item.hidden)count++;
      });
      commandEmpty.hidden=count!==0;
    }
    function openCommand(){
      if(command.open)return;
      trigger=document.activeElement;destination=null;commandInput.value='';applyCommand();command.showModal();commandInput.focus();
    }
    q('[data-command-open]')?.addEventListener('click',openCommand);
    q('[data-command-close]',command)?.addEventListener('click',()=>command.close());
    commandInput.addEventListener('input',applyCommand);
    command.addEventListener('keydown',event=>{
      const available=items.filter(item=>!item.hidden).map(item=>q('a',item));
      const index=available.indexOf(document.activeElement);
      if(event.key==='ArrowDown' && available.length){event.preventDefault();available[Math.min(index+1,available.length-1)].focus();}
      if(event.key==='ArrowUp' && index>=0){event.preventDefault();(available[index-1]||commandInput).focus();}
      if(event.key==='Enter' && document.activeElement===commandInput && available.length){event.preventDefault();available[0].click();}
    });
    command.addEventListener('close',()=>{
      if(destination){
        const target=document.getElementById(destination);
        if(target){target.tabIndex=-1;target.focus({preventScroll:true});return;}
      }
      if(trigger?.isConnected)trigger.focus({preventScroll:true});
    });
    command.addEventListener('click',event=>{
      if(event.target===command){command.close();return;}
      const link=event.target.closest('a');
      if(link){if(link.pathname===location.pathname && link.hash)destination=link.hash.slice(1);command.close();}
    });
    addEventListener('keydown',event=>{if((event.ctrlKey||event.metaKey)&&event.key.toLowerCase()==='k'){event.preventDefault();openCommand();}});
  }
  const filters=all('[data-filter]'), cards=all('[data-project]'), search=q('#project-search'), more=q('[data-more]'), count=q('[data-project-count]'), empty=q('[data-no-results]');
  let category='all', limit=6;
  function applyFilters() {
    const term=(search?.value||'').trim().toLocaleLowerCase();
    let n=0, matched=0;
    for(const c of cards) {
      const hit=(category==='all'||c.dataset.category===category) && (!term||matches(term,c.dataset.project));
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
    more?.addEventListener('click',()=>{const before=cards.filter(c=>!c.hidden).length;limit+=6;applyFilters();const revealed=cards.filter(c=>!c.hidden)[before];if(revealed)q('h3 a',revealed)?.focus({preventScroll:true});});
    applyFilters();
  }
  // Independent responsive layout controls: certificates support 3 or 4 columns on wide screens.
  const wideGrid = matchMedia('(min-width:960px)');
  const extraWide = matchMedia('(min-width:1200px)');
  all('.grid-switch').forEach(group => {
    const buttons = all('[data-cols]', group);
    const grid = document.getElementById(buttons[0].getAttribute('aria-controls'));
    const certificates = grid.id === 'awards-grid';
    function maximum() { return certificates && extraWide.matches ? 4 : wideGrid.matches ? 3 : 2; }
    function defaultColumns() { return certificates && extraWide.matches ? 3 : maximum(); }
    function layout(n) {
      const max = maximum();
      n = Math.max(max - 1, Math.min(max, n));
      grid.classList.toggle('roomy', n < max && !(certificates && extraWide.matches));
      if (certificates) grid.dataset.columns = String(n);
      buttons.forEach(button => {
        const cols = Number(button.dataset.cols);
        button.hidden = cols > max || cols < max - 1;
        button.setAttribute('aria-pressed', String(cols === n));
      });
    }
    buttons.forEach(button => button.addEventListener('click', () => layout(Number(button.dataset.cols))));
    wideGrid.addEventListener('change', () => layout(defaultColumns()));
    extraWide.addEventListener('change', () => layout(defaultColumns()));
    layout(defaultColumns());
    group.hidden = false;
  });

  const dialog = q('#gallery-dialog');
  if (dialog && typeof dialog.showModal === 'function') {
    const frame = q('.gallery-frame', dialog), img = q('img', frame);
    const caption = q('figcaption', dialog), original = q('[data-gallery-original]', dialog);
    const previous = q('[data-gallery-prev]', dialog), next = q('[data-gallery-next]', dialog);
    const position = q('[data-gallery-position]', dialog), zoom = q('[data-gallery-zoom]', dialog);
    let gallery = [], at = 0, last;
    function magnify(active) {
      zoom.setAttribute('aria-pressed', String(active));
      zoom.textContent = active ? 'Fit' : 'Zoom';
      frame.classList.toggle('magnified', active);
      frame.scrollTo(0, 0);
    }
    function show(i) {
      magnify(false);
      at = (i + gallery.length) % gallery.length;
      const link = gallery[at];
      original.href = img.src = link.href;
      img.alt = link.dataset.alt;
      caption.textContent = link.dataset.caption || img.alt;
      previous.hidden = next.hidden = position.hidden = gallery.length < 2;
      position.textContent = (at + 1) + ' / ' + gallery.length;
    }
    all('[data-gallery-item]').forEach(link => link.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      last = link;
      const group = link.closest('.certificate-grid, .detail-gallery, .record-grid, .paper-grid');
      gallery = group ? all('[data-gallery-item]', group) : [link];
      show(gallery.indexOf(link));
      dialog.showModal();
      q('[data-gallery-close]', dialog).focus();
    }));
    zoom.addEventListener('click', () => magnify(!frame.classList.contains('magnified')));
    previous.addEventListener('click', () => show(at - 1));
    next.addEventListener('click', () => show(at + 1));
    q('[data-gallery-close]', dialog).addEventListener('click', () => dialog.close());
    dialog.addEventListener('close', () => last?.focus({preventScroll:true}));
    dialog.addEventListener('keydown', event => {
      if (event.target === frame && frame.classList.contains('magnified')) return;
      if (event.key === 'ArrowRight') show(at + 1);
      if (event.key === 'ArrowLeft') show(at - 1);
    });
    dialog.addEventListener('click', event => { if (event.target === dialog) dialog.close(); });
  }
  const stats=q('[data-github-summary]');
  if(stats){
    const status=q('[data-github-status]', stats);
    const retry=q('[data-github-retry]',stats);
    let requested=false, observer;
    const chart=q('[data-github-telemetry]');
    const chartStatus=q('[data-github-chart-status]');
    let chartRequested=false;
    function refreshChart(){
      if(!chart||chartRequested)return;
      chartRequested=true;
      const candidate=new Image();
      candidate.referrerPolicy='no-referrer';
      candidate.onload=()=>{chart.src=chart.dataset.liveSrc;if(chartStatus)chartStatus.textContent='Latest chart from my GitHub profile · automatically refreshed every six hours; reporting dates appear in the chart.';};
      candidate.onerror=()=>{if(chartStatus)chartStatus.textContent='Live chart unavailable; showing the last verified saved chart.';chartRequested=false;};
      candidate.src=chart.dataset.liveSrc;
    }
    async function requestMetrics(){
      if(requested)return;
      requested=true;observer?.disconnect();if(retry)retry.hidden=true;refreshChart();
      if(status)status.textContent='Loading GitHub public metrics…';
      const controller=new AbortController();
      const timeout=setTimeout(()=>controller.abort(),8000);
      try{
        const response=await fetch('https://api.github.com/users/Musfiq53062',{headers:{Accept:'application/vnd.github+json'},signal:controller.signal,credentials:'omit',redirect:'error',referrerPolicy:'no-referrer'});
        if(!response.ok)throw Error('GitHub unavailable');
        const d=await response.json(), keys=['public_repos','followers','following'];
        if(!keys.every(key=>Number.isInteger(d[key]) && d[key]>=0))throw Error('Invalid metrics');
        for(const key of keys){const field=q(`[data-stat="${key}"]`,stats);if(field)field.textContent=String(d[key]);}
        if(status)status.textContent='Source: GitHub public API · fetched just now';
      }catch{
        if(status)status.textContent='GitHub metrics currently unavailable. Showing the last verified figures where available; visit the profile for current numbers.';
        requested=false;if(retry)retry.hidden=false;
      }finally{clearTimeout(timeout);}
    }
    retry?.addEventListener('click',requestMetrics);
    if('IntersectionObserver' in window){
      observer=new IntersectionObserver(entries=>{if(entries.some(e=>e.isIntersecting))requestMetrics();},{rootMargin:'320px'});
      observer.observe(stats);
      q('#github')?.addEventListener('focusin',requestMetrics,{once:true});
    }else requestMetrics();
  }
})();
