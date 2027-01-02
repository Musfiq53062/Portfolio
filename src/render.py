from pathlib import Path
from html import escape
from urllib.parse import urlparse
import json, re, shutil, hashlib, base64

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'dist'
PUBLIC=ROOT/'public'
BASE='/Portfolio/'
ORIGIN='https://musfiq53062.github.io'
LIVE=ORIGIN+BASE
data=json.loads((ROOT/'content.json').read_text(encoding='utf-8'))
profile=data['profile']
projects=data['projects']
papers=data['papers']
assets_path=PUBLIC/'assets'/'manifest.json'
asset_manifest=json.loads(assets_path.read_text(encoding='utf-8')) if assets_path.exists() else {'profile':'profile.webp','projects':{}}
categories={'software':'Software Engineering','ml':'AI / ML Research','coursework':'Coursework & Systems','planned':'In planning'}
nav=[('about','About'),('projects','Work'),('github','GitHub'),('datasets','Datasets'),('research','Research'),('education','Education'),('skills','Skills'),('awards','Certificates')]
e=lambda value: escape(str(value or ''),quote=True)
def safe_url(url):
    try:
        p=urlparse(url)
        if (p.scheme=='https' and p.hostname and not p.username and not p.password
                and not re.search(r'[\x00-\x20\x7f\\]',url) and p.port in (None,443)):
            return e(url)
    except ValueError: pass
    return ''
def a(url,label,cls='',extra=''):
    u=safe_url(url)
    return f'<a class="{e(cls)}" href="{u}" target="_blank" rel="noopener noreferrer" {extra}>{e(label)} <span aria-hidden="true">↗</span></a>' if u else ''
def paras(value):
    if isinstance(value,list):return '<ul>'+''.join(f'<li>{e(v)}</li>' for v in value)+'</ul>'
    return ''.join(f'<p>{e(p)}</p>' for p in str(value).split('\n\n') if p.strip()) if value else ''
def tags(items):
    return '<div class="tags">'+''.join(f'<span class="tag">{e(x)}</span>' for x in items or [])+'</div>'
def links(items,cls='card-links'):
    return f'<div class="{cls}">'+''.join(a(x.get('url',''),x.get('label','Resource')) for x in items or [])+'</div>' if items else ''
def asset(relative):
    if not relative or '..' in relative or relative.startswith('/'):return ''
    candidate = PUBLIC/'assets'/relative
    return BASE+'assets/'+e(relative) if candidate.is_file() else ''
def certificate_url(cert):
    src=asset(cert.get('src'))
    if src and cert.get('revision'):src += '?v='+e(cert['revision'])
    return src
def certificate_preview(record):
    cert=record.get('certificate',{})
    src=certificate_url(cert)
    if not src:return ''
    return f'<figure class="certificate-preview"><a href="{src}" target="_blank" rel="noopener noreferrer" aria-label="Open larger: {e(cert["alt"])}"><img src="{src}" alt="{e(cert["alt"])}" loading="lazy" decoding="async"><span>View certificate ↗</span></a><figcaption>{e(cert["caption"])}</figcaption></figure>'
def certificate_id(cert):
    return 'credential-'+Path(cert['src']).stem
def certificate_reference(cert):
    return f'<a class="cert-link" href="#{certificate_id(cert)}">{e(cert.get("label","Certificate"))}</a>' if certificate_url(cert) else ''
def certificate_link(cert, tile=False):
    src=certificate_url(cert)
    if not src:return ''
    label=e(cert.get('label','Certificate'))
    if tile:
        info=cert['highlight']
        thumb=asset(str(Path(cert['src']).with_suffix(''))+'-thumb.webp')
        assert thumb, f'Missing certificate thumbnail: {src}'
        short,separator,extra=info['subtitle'].partition(' · ')
        label=f'''<span class="cert-image"><img src="{thumb}" alt="" loading="lazy" decoding="async">
        <span class="expand" aria-hidden="true"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 4h6v6m0-6-7 7M10 20H4v-6m0 6 7-7"/></svg></span></span>
        <span class="cert-info"><span class="cert-meta"><b>{e(info['issuer'])}</b><span>{e(info['year'])}</span></span>
        <strong>{e(info['title'])}</strong><span>{e(short)}<span class="cert-extra">{e(separator+extra)}</span></span></span>'''
    else:
        label+=f'<span class="sr-only"> · {e(cert["alt"])}</span>'
    cls='cert-tile' if tile else 'cert-link'
    return f'<a class="{cls}" href="{src}" target="_blank" rel="noopener noreferrer" data-gallery-item data-alt="{e(cert["alt"])}" data-caption="{e(cert["caption"])}">{label}</a>'
def gallery_viewer(label):
    return f'''<dialog id="gallery-dialog" aria-label="{e(label)}">
    <div class="dialog-controls"><button class="button small" data-gallery-prev aria-label="Previous image">←</button>
    <span data-gallery-position></span><button class="button small" data-gallery-next aria-label="Next image">→</button>
    <button class="button small" data-gallery-zoom aria-pressed="false">Zoom</button>
    <button class="button small" data-gallery-close>Close ×</button></div>
    <figure><div class="gallery-frame" tabindex="0" role="region" aria-label="Image preview"><img alt=""></div>
    <figcaption aria-live="polite"></figcaption></figure><a data-gallery-original target="_blank" rel="noopener noreferrer">Open full image ↗</a></dialog>'''
def project_assets(slug):
    raw=asset_manifest.get('projects',{}).get(slug,[])
    return [x for x in raw if isinstance(x,dict) and asset(x.get('src')) and x.get('alt')]
def sec(id,title,desc,content,grid=False):
    first,last=title.rsplit(" ",1) if " " in title else ("",title)
    switch=''
    if grid:
        buttons=''.join(f'<button type="button" data-cols="{n}" aria-label="{n} per row" aria-controls="{id}-grid">{n}</button>' for n in ((1,2,3,4) if id=='awards' else (1,2,3)))
        switch=f'<div class="grid-switch" role="group" aria-label="{e(title)} per row" hidden>{buttons}</div>'
    subtitle=f'<p>{e(desc)}</p>' if desc else ''
    return f'''<section class="section" id="{id}"><div class="container"><header class="section-head">
    <div class="heading-row"><h2>{e(first+' ' if first else '')}<span>{e(last)}</span></h2>{switch}</div>{subtitle}</header>{content}</div></section>'''
ICON_PATHS={'graduation': 'M2 9l10-5 10 5-10 5zM6 11v5c0 1.7 2.7 3 6 3s6-1.3 6-3v-5M22 9v6', 'flask': 'M9 3h6M10 3v6L4.5 18.5A1.7 1.7 0 0 0 6 21h12a1.7 1.7 0 0 0 1.5-2.5L14 9V3M7 15h10', 'database': 'M12 3c4.4 0 8 1.3 8 3s-3.6 3-8 3-8-1.3-8-3 3.6-3 8-3zM4 6v12c0 1.7 3.6 3 8 3s8-1.3 8-3V6M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3', 'trophy': 'M8 21h8M12 17v4M7 4h10v5a5 5 0 0 1-10 0zM7 6H4a3 3 0 0 0 3 4M17 6h3a3 3 0 0 1-3 4', 'search': 'M11 18a7 7 0 1 0 0-14 7 7 0 0 0 0 14zM20 20l-4-4', 'menu': 'M4 7h16M4 12h16M4 17h16', 'download': 'M12 4v11M7 10l5 5 5-5M5 20h14', 'arrowRight': 'M5 12h14M13 6l6 6-6 6', 'mail': 'M4 6h16v12H4zM4 7l8 6 8-6', 'github': 'M9 19c-4.3 1.4-4.3-2.5-6-3m12 5v-3.5c0-1 .1-1.4-.5-2 2.8-.3 5.5-1.4 5.5-6a4.6 4.6 0 0 0-1.3-3.2 4.2 4.2 0 0 0-.1-3.2s-1.1-.3-3.5 1.3a12.3 12.3 0 0 0-6.2 0C6.5 2.8 5.4 3.1 5.4 3.1a4.2 4.2 0 0 0-.1 3.2A4.6 4.6 0 0 0 4 9.5c0 4.6 2.7 5.7 5.5 6-.6.6-.6 1.2-.5 2V21'}
def icon_svg(name,size=18):
    return f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="{ICON_PATHS[name]}"></path></svg>'
def nav_header(detail):
    b=BASE if detail else ''
    linkshtml=''.join(f'<a href="{b}#{id}">{label}</a>' for id,label in nav)
    return f'''<a class="skip" href="#main">Skip to main content</a>
<header class="site-header"><div class="container navbar">
<a class="brand" href="{BASE}" aria-label="Md. Musfiqur Rahman, home"><span class="brand-mark" aria-hidden="true">MR</span><span class="brand-name">Musfiqur</span></a>
<nav class="nav-links" data-menu aria-label="Primary navigation" id="primary-nav">{linkshtml}</nav>
<div class="nav-actions"><button class="icon-button command-trigger" type="button" data-command-open aria-label="Search portfolio (Ctrl+K)" title="Search portfolio (Ctrl+K)">{icon_svg("search",16)}</button><button class="icon-button" data-theme-toggle aria-label="Switch to dark theme" aria-pressed="false"><span data-theme-label aria-hidden="true">☾</span></button><a class="button primary small nav-contact" href="{b}#contact">Hire me</a><button class="icon-button menu-toggle" data-menu-toggle aria-label="Open navigation" aria-controls="primary-nav" aria-expanded="false">{icon_svg("menu",19)}</button></div>
</div></header>'''
def socials():
    return '<div class="socials">'+a(profile['github'],'GitHub')+a(profile['linkedin'],'LinkedIn')+a(profile['orcid'],'ORCID')+'</div>'
def command_palette():
    sections=nav+[('experience','Experience'),('contact','Contact')]
    items=[(BASE+'#'+id,label,'Section',label+(' awards achievements honors' if id=='awards' else '')) for id,label in sections]
    items += [(BASE+'projects/'+p['id']+'/',p['title'],'Project',' '.join([p['title'],p['summary'],p['category'],*p.get('stack',[])])) for p in projects]
    items += [(BASE+'datasets/'+d['id']+'/',d['title'],'Dataset',d['title']+' '+d['summary']+' '+d.get('stats','')) for d in data['datasets']]
    items += [(BASE+'research/'+p['id']+'/',p['title'],'Research',p['title']+' '+p['summary']+' '+p['venue']) for p in papers]
    options=''.join(f'<li data-command-item data-search="{e(keywords+" "+kind)}"><a href="{e(url)}"><span>{e(title)}</span><small>{e(kind)}</small></a></li>' for url,title,kind,keywords in items)
    return f'<dialog id="command-dialog" aria-labelledby="command-title"><div class="command-heading"><h2 id="command-title">Search portfolio</h2><button class="icon-button" type="button" data-command-close aria-label="Close search">×</button></div><label class="sr-only" for="command-search">Search projects, sections, research and datasets</label><input id="command-search" type="search" placeholder="Search pages, projects and research…"><p data-command-empty hidden class="subtle" role="status">No matching pages.</p><ul class="command-list">{options}</ul></dialog>'
def footer():
    return f'''<footer class="footer"><div class="container footer-row"><div><strong>Md. Musfiqur Rahman</strong><br>© 2027 · Research & engineering portfolio · Updated 1 Jan 2027</div><div>{a(profile['github'],'GitHub')}{a(profile['linkedin'],'LinkedIn')}<a href="{BASE}#contact">Contact</a></div></div></footer>'''
def page(title,desc,body,path='',image='assets/profile.webp',detail=False,notfound=False):
    canon=LIVE+path
    og=LIVE+image
    person_id=LIVE+'#person'
    person={'@type':'Person','@id':person_id,'name':profile['name'],
            'alternateName':['Musfiqur Rahman','Musfiq','Musfiq53062'],
            'url':LIVE,'description':profile['intro'],'image':LIVE+'assets/profile.webp',
            'sameAs':[profile['github'],profile['linkedin'],profile['orcid'],'https://cms-musfiq53062.vercel.app/'],
            'jobTitle':'Computer Science and Engineering undergraduate',
            'affiliation':{'@type':'EducationalOrganization','name':'American International University–Bangladesh (AIUB)','url':'https://www.aiub.edu/'},
            'alumniOf':{'@type':'EducationalOrganization','name':'Dhaka Residential Model College'}}
    schema={'@context':'https://schema.org','@type':'ProfilePage','@id':LIVE+'#profilepage',
            'name':title,'description':desc,'url':LIVE,'mainEntity':person}
    if detail:schema={'@context':'https://schema.org','@type':'CreativeWork','name':title.split(' | ')[0],'description':desc,'url':canon,'author':{'@type':'Person','@id':person_id,'name':profile['name'],'url':LIVE}}
    script=json.dumps(schema,ensure_ascii=False).replace('<','\\u003c')
    theme=(PUBLIC/'theme.js').read_text(encoding='utf-8')
    def digest(value): return base64.b64encode(hashlib.sha256(value.encode('utf-8')).digest()).decode('ascii')
    policy=f"default-src 'none'; script-src 'self' 'sha256-{digest(theme)}' 'sha256-{digest(script)}'; style-src 'self'; img-src 'self' data: https://raw.githubusercontent.com/Musfiq53062/Musfiq53062/main/assets/telemetry.svg; font-src 'self'; connect-src 'self' https://api.github.com; base-uri 'none'; form-action 'none'; object-src 'none'"
    return f'''<!doctype html><html lang="en" data-theme="light"><head>
<meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="{e(policy)}"><meta name="referrer" content="no-referrer"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light dark">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><meta name="robots" content="{'noindex' if notfound else 'index,follow'}">
<link rel="canonical" href="{e(canon)}"><link rel="icon" href="{BASE}favicon.svg" type="image/svg+xml">
<meta property="og:type" content="{'website' if detail else 'profile'}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{e(canon)}"><meta property="og:image" content="{e(og)}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(title)}"><meta name="twitter:description" content="{e(desc)}"><meta name="twitter:image" content="{e(og)}">
<script type="application/ld+json">{script}</script><script>{theme}</script><link rel="preload" href="{BASE}assets/fonts/inter-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin><link rel="preload" href="{BASE}assets/fonts/sora-latin-800-normal.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="{BASE}site.css"><script defer src="{BASE}site.js"></script></head>
<body>{nav_header(detail)}<main id="main" tabindex="-1">{body}</main>{footer()}{command_palette()}</body></html>'''
def hero():
    src=asset(asset_manifest.get('profile')) or asset('profile.webp')
    photo=f'<img src="{src}" width="420" height="420" alt="Professional portrait of Md. Musfiqur Rahman" fetchpriority="high">' if src else '<div class="portrait-fallback">MR</div>'
    return f'''<section id="top" class="container hero" aria-labelledby="hero-title">
<div class="hero-content"><p class="availability"><span class="available-dot"></span> Open to internships</p>
<h1 id="hero-title">Md. Musfiqur <span>Rahman</span></h1><p class="hero-role"><span aria-hidden="true">&gt;</span> AI/ML Engineering · Research · Software Engineering</p>
<p class="hero-intro">CSE undergraduate at AIUB. I build machine learning pipelines, investigate dependable AI, and develop secure software systems.</p><div class="actions"><a class="button primary" href="#projects">Explore my work {icon_svg("arrowRight",16)}</a><a class="button" href="#research">View research <span aria-hidden="true">→</span></a><a class="button" href="{BASE}documents/Md-Musfiqur-Rahman-CV.pdf" download>Download CV {icon_svg("download",16)}</a></div>{socials()}</div>
<div class="hero-visual"><div class="portrait-wrap">{photo}</div></div></section>'''
def stats_strip():
    dean_count=next(stat['value'] for stat in profile['stats'] if stat['label']=="Dean's List recognitions")
    return f'''<section class="container stats-strip" aria-label="Academic and research highlights"><div class="stat-tile"><span class="stat-icon">{icon_svg("graduation",19)}</span><strong>3.93<span> / 4.00</span></strong><span>B.Sc. CGPA</span></div><div class="stat-tile"><span class="stat-icon">{icon_svg("database",19)}</span><strong>{len(data['datasets']):02}</strong><span>Published dataset</span></div><div class="stat-tile"><span class="stat-icon">{icon_svg("flask",19)}</span><strong>{len(papers):02}</strong><span>Papers accepted &amp; presented</span></div><div class="stat-tile"><span class="stat-icon">{icon_svg("trophy",19)}</span><strong>×{e(dean_count)}</strong><span>Dean’s List</span></div></section>'''
def about():
    return sec('about','About me','',f'''<div class="two-col"><article class="panel"><h3>AI/ML engineering, research and software development</h3><p>{e(profile['intro'])}</p><h3 class="sub-heading">Research interests</h3>{tags(data['researchInterests'])}</article>
<article class="panel"><h3>At a glance</h3><div class="info-list"><div class="info-row"><strong>Education</strong><span>B.Sc. Computer Science & Engineering · AIUB</span></div><div class="info-row"><strong>CGPA</strong><span>3.93 / 4.00</span></div><div class="info-row"><strong>Focus</strong><span>Computational Theory</span></div><div class="info-row"><strong>Minor</strong><span>.NET</span></div><div class="info-row"><strong>Based in</strong><span>Dhaka, Bangladesh</span></div><div class="info-row"><strong>Looking for</strong><span>AI/ML, research and software engineering internships</span></div></div></article></div>''')
def card(p):
    items=project_assets(p['id']); gallery=len(items)
    if items:
        s=items[0]
        thumb_list=[t for t in s.get('thumbnails',[]) if asset(t.get('src'))]
        thumb_src=asset(thumb_list[0]['src']) if thumb_list else asset(s["src"])
        srcset=''
        if thumb_list:
            variants=[f'{asset(t["src"])} {int(t["width"])}w' for t in thumb_list]+[f'{asset(s["src"])} {int(s["originalWidth"])}w']
            srcset=' srcset="'+', '.join(variants)+'" sizes="auto, (max-width:349px) 100vw, (max-width:959px) 50vw, 400px"'
        cover=f'<img loading="lazy" decoding="async" fetchpriority="low" src="{thumb_src}"{srcset} alt="{e(s["alt"])}" width="800" height="450"><span class="gallery-count">{gallery} visual{"s" if gallery>1 else ""}</span>' 
    else:
        symbol={'software':'&lt;/&gt;','ml':'∑','coursework':'[ ]','planned':'···'}.get(p['category'],'MR')
        msg='Concept / planning only' if p['category']=='planned' else 'No public screenshot available'
        cover=f'<div class="cover-placeholder"><span class="project-symbol" aria-hidden="true">{symbol}</span><span>{msg}</span></div>'
    purl=BASE+'projects/'+p['id']+'/'
    preview=p.get('featured',p)
    cat=preview['category'] if 'featured' in p else categories.get(p['category'],p['category'])
    searchable=' '.join(str(x) for x in (p['title'],preview['title'],p['category'],cat,p['summary'],preview['summary'],p['status'],' '.join(p.get('stack',[]))))
    quick=[l for l in p.get('links',[]) if l['label'] in ('View code','Live demo','Live browser demo','Live site','Notebook')][:2]
    status='' if 'featured' in p else f'<div class="meta"><span class="status">{e(p["status"])}</span></div>'
    stack='' if 'featured' in p else tags(p.get('stack',[])[:3])
    return f'''<article class="card" data-project="{e(searchable)}" data-category="{e(p['category'])}"><a class="cover" href="{purl}" aria-label="View details for {e(p['title'])}">{cover}</a>
<div class="card-body"><div class="meta"><span>{e(cat)}</span><span>{e(p['year'])}</span></div>{status}<h3><a href="{purl}">{e(preview['title'])}</a></h3><p>{e(preview['summary'])}</p>{stack}
<div class="card-links"><a href="{purl}">Read more <span aria-hidden="true">→</span><span class="sr-only"> about {e(p['title'])}</span></a>{''.join(a(x['url'],'Live demo' if x['label']=='Live browser demo' else x['label']) for x in quick)}</div></div></article>'''
def selected():
    counts={key:sum(p['category']==key for p in projects) for key in categories}
    filters='<button type="button" class="filter-button" data-filter="all" aria-pressed="true">All '+str(len(projects))+'</button>'+''.join(f'<button type="button" class="filter-button" data-filter="{k}" aria-pressed="false">{v} {counts[k]}</button>' for k,v in categories.items() if counts[k])
    tools=f'''<div class="project-tools"><div class="filter-list" role="group" aria-label="Filter project category">{filters}</div><label class="search-field"><span class="sr-only">Search projects</span><input id="project-search" type="search" placeholder="Search projects or technology…"></label></div><p class="project-count" data-project-count aria-live="polite"></p>'''
    ordered=sorted(projects,key=lambda p: 'featured' not in p)
    html=tools+'<div id="projects-grid" class="project-grid">'+''.join(card(p) for p in ordered)+'</div><div data-no-results hidden class="empty">No matching projects. Try another search or category.</div><div class="more-row"><button type="button" class="button" data-more hidden>Show more projects ↓</button> '+a(profile['github'],'More on GitHub','button')+'</div>'
    return sec('projects','Selected work','',html,grid=True)
def github():
    showcase=data['githubShowcase']
    by_id={p['id']:p for p in projects}
    pin_cards=[]
    for id in showcase['pinnedProjectIds']:
        p=by_id[id]
        repo=next(l['url'] for l in p['links'] if l['label']=='View code')
        name=repo.rsplit('/',1)[-1]
        badge='Ongoing · planning' if p['category']=='planned' else ('AI/ML research' if p['category']=='ml' else 'Implemented software')
        pin_cards.append(f"""<article class="github-pin" data-pinned-project="{e(id)}"><div class="meta"><span class="status">{e(badge)}</span></div><h4>{a(repo,name)}</h4><p>{e(p['summary'])}</p><div class="github-pin-bottom"><a href="{BASE}projects/{e(id)}/">Project details →</a><span>{e(p['stack'][0])}</span></div></article>""")
    snapshot=showcase['snapshot']
    body=f"""<div class="github-columns"><article class="panel" data-github-summary><h3>Public repository activity</h3><div class="github-stats"><div class="metric"><strong data-stat="public_repos">{e(snapshot['public_repos'])}</strong><span>Public repositories</span></div><div class="metric"><strong data-stat="followers">—</strong><span>Followers</span></div><div class="metric"><strong data-stat="following">—</strong><span>Following</span></div></div><p class="subtle" data-github-status role="status">Repository count verified on {e(snapshot['checked'])}. Live public metrics load as you approach this section.</p><button type="button" class="button small" data-github-retry hidden>Retry GitHub metrics</button></article><article class="panel github-profile"><p class="eyebrow">{icon_svg('github',18)} GitHub profile</p><h3>@Musfiq53062</h3><p>AI/ML Engineering · Research · Software Engineering</p><p class="subtle">See the latest source code, contributions and pinned work directly on GitHub.</p>{a(profile['github'],'View GitHub profile','button primary')}</article></div>
    <article class="panel github-telemetry"><div class="github-telemetry-head"><div><h3>Contribution telemetry</h3><p class="subtle">Public contribution history, activity and streaks, using the same automatically refreshed chart as my GitHub profile.</p></div>{a(profile['github'],'View full activity','button small')}</div><figure><div class="github-chart-scroll" tabindex="0" role="region" aria-label="Contribution chart, scroll horizontally on small screens"><img data-github-telemetry data-live-src="{e(showcase['telemetryUrl'])}" src="{BASE}assets/github-telemetry.svg" alt="Public contribution heatmap and activity totals; reporting period is shown in the chart. See GitHub profile for full details." width="1100" height="400" loading="lazy" decoding="async"></div><figcaption class="subtle" data-github-chart-status>Saved public chart. The latest verified chart is fetched when available; its reporting dates appear above.</figcaption></figure></article>
    <details class="more-records"><summary>Pinned repositories ({len(pin_cards)})</summary><div class="github-pin-heading"><div><p class="subtle">Six pinned public repositories with verified research or implemented software, in the same order as my GitHub profile.</p></div>{a(profile['github'],'All repositories','button small')}</div><div class="github-pin-grid">{''.join(pin_cards)}</div></details>"""
    return sec('github','Live on GitHub','',body)
def paper_card(p):
    venue_short='IEEE i-COSTE 2026' if 'i-COSTE' in p['venue'] else 'ICCIT 2026' if 'ICCIT' in p['venue'] else p['venue']
    url=BASE+'research/'+p['id']+'/'
    return f'''<article class="paper"><div class="paper-venue"><span class="paper-venue-icon">{icon_svg("flask",16)}</span>{e(venue_short)}</div>
    <div class="meta"><span class="status">{e(p['role'])}</span></div><h3><a href="{url}">{e(p['title'])}</a></h3>
    <div class="card-links"><a href="{url}">Research details →</a>{certificate_reference(p.get('certificate',{}))}</div>
    {links(p.get('links'))}</article>'''
def research():
    owned=sum(d['status'].lower().startswith('published') for d in data['datasets'])
    metrics=f'<div class="research-summary"><div class="metric"><strong>{owned:02}</strong><span>Published research dataset</span></div><div class="metric"><strong>{len(papers):02}</strong><span>Accepted and presented</span></div><div class="metric"><strong>01</strong><span>First-author paper</span></div></div>'
    active='<h3 class="sub-heading">Ongoing research</h3><div class="record-grid">'+''.join(f'<article class="panel"><h3>{e(p["title"])}</h3><p class="status">{e(p["status"])}</p></article>' for p in data.get('ongoing',[]))+'</div>'
    return sec('research','Research & papers','Acceptance and presentation do not imply proceedings publication.',metrics+'<div class="paper-grid">'+''.join(paper_card(p) for p in papers)+'</div>'+active)
def datasets():
    d=''.join(f'<article class="panel dataset-panel"><span class="status">{e(x["status"])}</span><h3><a href="{BASE}datasets/{e(x["id"])}/">{e(x["title"])}</a></h3>{paras(x.get("summary"))}<div class="dataset-stats"><span class="tag">{e(x.get("stats",""))}</span>{f"""<span class="tag">{e(x["license"])}</span>""" if x.get("license") else ""}</div><div class="card-links"><a href="{BASE}datasets/{e(x["id"])}/">Dataset details →</a></div>{links(x.get("links"))}</article>' for x in data['datasets'])
    return sec('datasets','Datasets','',f'<div class="dataset-grid">{d}</div>')
def education():
    cards=[]
    for x in data['education']:
        evidence=''.join(certificate_reference(c) for c in x.get('certificates',[]))
        cards.append(f'''<article class="panel"><div class="record-meta"><span>{e(x['period'])}</span><strong>{e(x['result'])}</strong></div>
        <h3>{e(x['title'])}</h3><p>{e(x['degree'])}</p><p class="subtle">{e(x.get('details'))}</p>
        <div class="card-links">{evidence}</div></article>''')
    return sec('education','Education','', '<div class="record-grid">'+''.join(cards)+'</div>')
def skills():
    return sec('skills','Technical skills','', '<div class="skills-grid">'+''.join(f'<article class="panel skill-panel"><h3>{e(x["title"])}</h3>{tags(x["items"])}</article>' for x in data['skills'])+'</div>')
def experience():
    cards=''.join(f'''<article class="panel"><div class="record-meta">{e(x['period'])}</div>
    <h3>{e(x['title'])}</h3>{paras(x['summary'])}</article>''' for x in data['experience'])
    return sec('experience','Experience','',f'<div class="record-grid">{cards}</div>')
def awards():
    docs=[p['certificate'] for p in papers if p.get('certificate')]
    docs.extend(c for x in data['education'] for c in x.get('certificates',[]))
    docs.extend(x['certificate'] for x in data['awards'] if x.get('certificate'))
    by_src={Path(c['src']).stem:c for c in docs}
    award_by_src={Path(x['certificate']['src']).stem:x for x in data['awards'] if x.get('certificate')}
    # One card per unique credential, merging the Dean's recognition and its available scan.
    order=['aiub-deans-list-2025','icoste-2026-presentation','iccit-2026-paper-1610',
           'iccit-2026-paper-2253','aiub-irpc-2026','aiub-sustainable-futures-2026',
           'buet-nsyss','adsc-responsible-ai-2026','hackerrank-sql',
           'hsc-certificate-2021','ssc-certificate-2019','ssc-transcript-2019']
    records={'buet-nsyss':next(x for x in data['awards'] if x['title'].startswith('BUET NSysS')),
             'hackerrank-sql':next(x for x in data['awards'] if x['title'].startswith('HackerRank'))}
    # Catch future certificate additions instead of silently dropping them.
    order.extend(key for key in by_src if key not in order)
    assert len(by_src)==len(docs), 'Duplicate certificate source'
    cards=[]
    for key in order:
        if key in by_src:
            c=by_src[key]
            additional=links(award_by_src.get(key,{}).get('links'),'cert-support')
            cards.append(f'<article class="credential-card" id="{certificate_id(c)}">{certificate_link(c,tile=True)}{additional}</article>')
        else:
            record=records[key]
            info=record['highlight']
            cards.append(f"""<article class="credential-card" id="credential-{key}"><div class="cert-tile cert-record">
            <div class="cert-image"><span class="record-symbol">{icon_svg('trophy',30)}<span>Recognition record</span></span></div>
            <div class="cert-info"><span class="cert-meta"><b>{e(info['issuer'])}</b><span>{e(info['year'])}</span></span>
            <strong>{e(info['title'])}</strong><span>{e(info['subtitle'])}</span></div></div>{links(record.get('links'),'cert-support')}</article>""")
    return sec('awards','Certificates & honors','',f'<div id="awards-grid" class="certificate-grid">{"".join(cards)}</div>',grid=True)+gallery_viewer('Certificate viewer')
def contact():
    return sec('contact','Let’s connect','Available for AI/ML, research and software engineering internships and entry-level opportunities.',f'''<div class="contact-panel"><h3>Have a research question or project in mind?</h3><p>I welcome discussions about trustworthy AI, applied machine learning and practical software engineering.</p><div class="actions"><a class="button primary" href="mailto:{e(profile['email'])}">Email me <span aria-hidden="true">↗</span></a><a class="button" href="{BASE}documents/Md-Musfiqur-Rahman-CV.pdf" download>Download CV ↓</a></div><p class="contact-email"><a href="mailto:{e(profile['email'])}">{e(profile['email'])}</a></p>{socials()}</div>''')
def detail(p):
    items=project_assets(p['id'])
    if items:
        gallery='<div class="detail-gallery">'+''.join(f'''<figure><a href="{asset(s["src"])}" data-gallery-item data-alt="{e(s["alt"])}" data-caption="{e(s.get("caption",s["alt"]))}" aria-label="Open larger: {e(s["alt"])}"><img src="{asset(s["src"])}" alt="{e(s["alt"])}" loading="lazy" decoding="async" width="800" height="450"></a><figcaption>{e(s.get("caption",s["alt"]))}</figcaption></figure>''' for s in items)+'</div>'
    else:gallery='<div class="gallery-placeholder">No public-safe image available for this project. Source links and technical details are provided below.</div>'
    fields=[('overview','Project overview'),('problem','Problem statement'),('objectives','Objectives'),('solution','Solution'),('features','Core features'),('architecture','Architecture'),('implementation','Implementation'),('database','Database or dataset'),('methodology','Algorithms and methodology'),('contribution','My contribution'),('challenges','Technical challenges'),('evaluation','Evaluation and evidence'),('future','Future improvements')]
    content=''.join(f'<article class="panel"><h2>{title}</h2>{paras(p[key])}</article>' for key,title in fields if p.get(key))
    gallery_dialog=gallery_viewer('Project screenshot viewer') if items else ''
    return f'''<article class="detail container"><a class="back-link" href="{BASE}#projects">← Back to selected work</a><header class="detail-header"><p class="eyebrow">{e(categories.get(p["category"],p["category"]))} / {e(p['year'])}</p><h1 class="detail-title">{e(p["title"])}</h1><div class="meta"><span class="status">{e(p["status"])}</span></div><p class="detail-lead">{e(p["summary"])}</p>{links(p.get('links'),'actions')}</header>{gallery}
<div class="detail-columns"><div class="detail-main">{content}</div><aside class="detail-aside"><article class="panel"><h2>Technology stack</h2>{tags(p.get("stack"))}</article><article class="panel"><h2>Project record</h2><p>{e(p["status"])} · {e(p["year"])}</p>{links(p.get("links"))}</article></aside></div></article>{gallery_dialog}'''
def citation_bib(d):
    c=d['citation']
    # Standardized BibTeX misc entry with the authoritative DOI and dataset version.
    authors=' and '.join(c['authors'])
    doi=c['doi']
    return ('@misc{'+c['key']+',\n'
        +'  author = {'+authors+'},\n'
        +'  title = {{'+c['title']+'}},\n'
        +'  year = {'+str(c['year'])+'},\n'
        +'  publisher = {'+c['publisher']+'},\n'
        +'  howpublished = {Dataset, Version '+str(c['version'])+'},\n'
        +'  doi = {'+doi+'},\n'
        +'  url = {https://doi.org/'+doi+'},\n'
        +'  note = {CC BY 4.0}\n'
        +'}\n')
def related_project(record):
    slug=record.get('relatedProject')
    if not slug:return ''
    p=next((p for p in projects if p['id']==slug),None)
    return f'<article class="panel"><h2>Related project</h2><p><a href="{BASE}projects/{e(slug)}/">{e(p["title"])} →</a></p></article>' if p else ''
def paper_detail(p):
    authors=f'<article class="panel"><h2>Authorship</h2><p>{e(p["role"])}</p>{paras(p.get("authors"))}</article>'
    return f'''<article class="detail container"><a class="back-link" href="{BASE}#research">← Back to research</a><header class="detail-header"><p class="eyebrow">{e(p["venue"])} / {e(p["year"])}</p><h1 class="detail-title">{e(p["title"])}</h1><div class="meta"><span class="status">{e(p["status"])}</span><span>{e(p["role"])}</span></div><p class="detail-lead">{e(p["summary"])}</p>{links(p.get("links"),"actions")}</header><div class="detail-columns"><div class="detail-main"><article class="panel"><h2>Research overview</h2>{paras(p["summary"])}</article>{authors}{certificate_preview(p)}<article class="panel"><h2>Citation status</h2><p>{e(p["citationNote"])}</p><p>Acceptance and presentation do not establish proceedings publication.</p></article></div><aside class="detail-aside"><article class="panel"><h2>Conference record</h2><p>{e(p["venue"])}</p><p>{e(p["status"])}</p>{links(p.get("links"))}</article>{related_project(p)}</aside></div></article>'''
def dataset_detail(d):
    citation=d.get('citation');cite=''
    if citation:
        bib=citation_bib(d)
        cite=f'<article class="panel"><h2>Citation and attribution</h2><p>{e("; ".join(citation["authors"]))} ({citation["year"]}). {e(citation["title"])}. {e(citation["publisher"])}, Version {citation["version"]}.</p><p><a href="https://doi.org/{e(citation["doi"])}">DOI: {e(citation["doi"])}</a></p><div class="citation-block"><pre><code>{e(bib)}</code></pre></div><p><a class="button" href="{BASE}datasets/{e(d["id"])}/citation.bib" download>Download BibTeX ↓</a></p></article>'
    return f'''<article class="detail container"><a class="back-link" href="{BASE}#datasets">← Back to datasets</a><header class="detail-header"><p class="eyebrow">Dataset record</p><h1 class="detail-title">{e(d["title"])}</h1><div class="meta"><span class="status">{e(d["status"])}</span></div><p class="detail-lead">{e(d["summary"])}</p>{links(d.get("links"),"actions")}</header><div class="detail-columns"><div class="detail-main"><article class="panel"><h2>Dataset overview and provenance</h2>{paras(d["summary"])}<h2 class="sub-heading">Dataset dimensions</h2><p>{e(d["stats"])}</p></article>{cite}</div><aside class="detail-aside"><article class="panel"><h2>Dataset record</h2><p>{e(d["status"])}</p><p>License: {e(d.get("license","Not established"))}</p>{links(d.get("links"))}</article>{related_project(d)}</aside></div></article>'''
def validate_content():
    showcase=data['githubShowcase']
    pinned=showcase['pinnedProjectIds']
    assert len(pinned)==6 and len(set(pinned))==6,'Invalid pin list'
    for id in pinned:
        project=next((p for p in projects if p['id']==id),None)
        assert project and any(l.get('label')=='View code' and l.get('url','').startswith('https://github.com/Musfiq53062/') for l in project['links']),'Missing pin source'
    assert showcase['telemetryUrl']=='https://raw.githubusercontent.com/Musfiq53062/Musfiq53062/main/assets/telemetry.svg'
    assert isinstance(showcase['snapshot']['public_repos'],int) and showcase['snapshot']['public_repos']>=0
    for key in ("github","linkedin","orcid"):
        assert safe_url(profile[key]), f"Invalid profile URL: {key}"
    assert re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",profile["email"]), "Invalid contact email"
    for collection,required in [(projects,['id','title','category','status','year','summary','stack']),(papers,['id','title','status','venue','year','role','summary','citationNote']),(data['datasets'],['id','title','status','summary','stats','license'])]:
        assert isinstance(collection,list)
        ids=[r['id'] for r in collection]
        assert len(ids)==len(set(ids)) and all(re.fullmatch('[a-z0-9-]+',id) for id in ids)
        for record in collection:
            for key in required:
                assert key in record and isinstance(record[key],(str,int,list)) and record[key] not in ('',None),f'Missing or invalid {key}: {record.get("id")}'
            for link in record.get('links',[]):
                assert safe_url(link.get('url','')),f'Unsafe URL: {record["id"]}'
    for record in [*papers,*data['datasets']]:
        assert not record.get('relatedProject') or record['relatedProject'] in {p['id'] for p in projects}, 'Unknown related project'
    for record in data['awards']:
        for link in record.get('links',[]):assert safe_url(link.get('url','')), 'Unsafe award link'
    for d in data['datasets']:
        c=d.get('citation')
        if c:
            assert all(c.get(k) for k in ('authors','title','year','version','publisher','doi','key'))
            assert re.fullmatch(r'10\.\d{4,9}/[a-zA-Z0-9./_-]+',c['doi'])
            assert any('doi.org/'+c['doi'] in l['url'] for l in d['links'])

def build():
    validate_content()
    ids=[p['id'] for p in projects]
    assert len(set(ids))==len(ids) and all(re.fullmatch('[a-z0-9-]+',x) for x in ids),'invalid or duplicate slugs'
    if OUT.exists():shutil.rmtree(OUT)
    shutil.copytree(PUBLIC,OUT)
    main=hero()+stats_strip()+about()+selected()+github()+datasets()+research()+education()+skills()+experience()+awards()+contact()
    (OUT/'index.html').write_text(page('Md. Musfiqur Rahman | AI/ML Engineering & Research | AIUB','Portfolio of Md. Musfiqur Rahman, a Computer Science and Engineering undergraduate at AIUB in Dhaka, Bangladesh. Explore AI/ML research, software engineering projects, published datasets and CV.',main),encoding='utf-8')
    for p in projects:
        path=OUT/'projects'/p['id']
        path.mkdir(parents=True)
        imgs=project_assets(p['id'])
        cover='assets/'+imgs[0]['src'] if imgs else 'assets/profile.webp'
        (path/'index.html').write_text(page(p['title']+' | Md. Musfiqur Rahman',p['summary'],detail(p),'projects/'+p['id']+'/',cover,True),encoding='utf-8')
    for p in papers:
        path=OUT/'research'/p['id']
        path.mkdir(parents=True)
        (path/'index.html').write_text(page(p['title']+' | Md. Musfiqur Rahman',p['summary'],paper_detail(p),'research/'+p['id']+'/',detail=True),encoding='utf-8')
    for d in data['datasets']:
        path=OUT/'datasets'/d['id']
        path.mkdir(parents=True)
        (path/'index.html').write_text(page(d['title']+' | Md. Musfiqur Rahman',d['summary'],dataset_detail(d),'datasets/'+d['id']+'/',detail=True),encoding='utf-8')
        if d.get('citation'):(path/'citation.bib').write_text(citation_bib(d),encoding='utf-8')
    (OUT/'404.html').write_text(page('Page not found | Md. Musfiqur Rahman','The requested portfolio page does not exist.',f'<section class="container detail"><h1>Page not found</h1><p>The requested page is not available.</p><p><a class="button" href="{BASE}">Return home</a></p></section>','404.html',detail=True,notfound=True),encoding='utf-8')
    urls=[LIVE]+[LIVE+'projects/'+p['id']+'/' for p in projects]+[LIVE+'research/'+p['id']+'/' for p in papers]+[LIVE+'datasets/'+d['id']+'/' for d in data['datasets']]
    (OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+u+'</loc></url>' for u in urls)+'</urlset>',encoding='utf-8')
    print(f'Built {len(projects)} project, {len(papers)} research, {len(data['datasets'])} dataset pages, homepage and 404 into {OUT}')
if __name__=='__main__':build()
