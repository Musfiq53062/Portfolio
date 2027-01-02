"""Independent local UI regression using a static HTTP server mounted at production base path."""
from pathlib import Path
from threading import Thread
from urllib.parse import urljoin
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import os, json, tempfile
from playwright.sync_api import sync_playwright, expect
root=Path(__file__).resolve().parents[1]
data=json.loads((root/'content.json').read_text())
errors=[]
artifact_dir=Path(os.environ.get('PORTFOLIO_TEST_ARTIFACTS',tempfile.mkdtemp(prefix='portfolio-browser-')))
artifact_dir.mkdir(parents=True,exist_ok=True)
class Handler(SimpleHTTPRequestHandler):
    def translate_path(self,path):
        from urllib.parse import unquote,urlsplit
        p=unquote(urlsplit(path).path)
        if not p.startswith('/Portfolio/'): return str(root/'missing')
        rel=p[len('/Portfolio/'):].lstrip('/')
        return str(root/'dist'/rel)
    def log_message(self,*args): pass
def assert_no_horizontal_overflow(page,label):
    size=page.evaluate('''() => {
      const width=window.innerWidth, root=document.documentElement;
      return { width, scrollWidth:root.scrollWidth,
        overflow:[...document.querySelectorAll('body *')].filter(e=>{
          const r=e.getBoundingClientRect(), style=getComputedStyle(e);
          return r.width>0 && style.display!=='none' && (r.right>width+0.5 || r.left<-.5);
        }).slice(0,20).map(e=>{const r=e.getBoundingClientRect();return {
          tag:e.tagName, id:e.id, className:String(e.className).slice(0,100),
          left:Math.round(r.left),right:Math.round(r.right),width:Math.round(r.width),
          scrollWidth:e.scrollWidth,clientWidth:e.clientWidth,
          text:(e.textContent||'').trim().slice(0,100)
        }})
      }
    }''')
    if size['scrollWidth']>size['width']:
        import re
        name=re.sub(r'[^a-zA-Z0-9._-]+','-',label)
        (artifact_dir/(name+'-overflow.json')).write_text(json.dumps(size,ensure_ascii=False,indent=2))
        page.screenshot(path=str(artifact_dir/(name+'-overflow.png')),full_page=True,type='png')
        raise AssertionError(f'{label}: {json.dumps(size,ensure_ascii=False)}')

server=ThreadingHTTPServer(('127.0.0.1',0),Handler); Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/Portfolio/'
with sync_playwright() as pw:
    browser_path = os.getenv('PORTFOLIO_CHROMIUM')
    kwargs = {'executable_path': browser_path} if browser_path else {}
    b=pw.chromium.launch(**kwargs,args=['--no-sandbox','--disable-dev-shm-usage'])
    context=b.new_context(viewport={'width':1440,'height':1000})
    # Isolate third-party availability from browser behavior; do not claim external data is verified.
    metric_requests=[]
    def mock_metrics(r):
        metric_requests.append(r.request.url)
        r.fulfill(status=200,content_type='application/json',body='{"public_repos":12,"followers":4,"following":5}')
    context.route('https://api.github.com/users/Musfiq53062',mock_metrics)
    chart_uri='https://raw.githubusercontent.com/Musfiq53062/Musfiq53062/main/assets/telemetry.svg'
    chart_body=(root/'public/assets/github-telemetry.svg').read_text()
    context.route(chart_uri,lambda r:r.fulfill(status=200,content_type='image/svg+xml',body=chart_body))
    p=context.new_page();p.on('pageerror',lambda e:errors.append(str(e)))
    p.goto(url,wait_until='networkidle')
    assert p.locator('h1').inner_text().replace('\n',' ')=='Md. Musfiqur Rahman'
    assert not metric_requests, f'GitHub request started before section approach: {metric_requests}'
    p.keyboard.press('Tab');assert p.locator('.skip').evaluate('(e)=>e===document.activeElement')
    p.keyboard.press('Enter');assert p.evaluate('document.activeElement.id')=='main'
    p.keyboard.press('Control+k')
    assert p.locator('#command-dialog').is_visible()
    assert p.evaluate('document.activeElement.id')=='command-search'
    p.locator('#command-search').fill('pawsight')
    assert p.locator('#command-dialog [data-command-item]:visible').count()==1
    assert '/projects/pawsight/' in p.locator('#command-dialog [data-command-item]:visible a').get_attribute('href')
    p.keyboard.press('ArrowDown')
    assert p.evaluate('document.activeElement.tagName')=='A'
    p.keyboard.press('Escape')
    assert not p.locator('#command-dialog').is_visible()
    p.locator('[data-command-open]').click()
    p.locator('#command-search').fill('supabase')
    assert p.locator('#command-dialog [data-command-item]:visible').count()>=2
    p.keyboard.press('ArrowDown');first=p.evaluate('document.activeElement.href')
    p.keyboard.press('ArrowDown');assert p.evaluate('document.activeElement.href')!=first
    p.keyboard.press('ArrowUp');assert p.evaluate('document.activeElement.href')==first
    p.keyboard.press('ArrowUp');assert p.evaluate('document.activeElement.id')=='command-search'
    p.locator('#command-search').fill('definitely no result')
    assert p.locator('[data-command-empty]').is_visible()
    p.locator('[data-command-close]').click()
    assert not p.locator('#command-dialog').is_visible()

    p.locator('#github').scroll_into_view_if_needed()
    expect(p.locator('[data-stat=public_repos]')).to_have_text('12',timeout=20000)
    expect(p.locator('[data-github-chart-status]')).to_contain_text('Latest chart',timeout=20000)
    assert p.locator('[data-pinned-project]').count()==6
    assert p.locator('[data-pinned-project]').evaluate_all('(xs)=>xs.map(x=>x.dataset.pinnedProject)')==['regional-load-shedding','pawsight','lifeos','car-rental','pharmacy','portfolio-cms']
    assert p.locator('[data-github-telemetry]').evaluate('(i)=>i.complete && i.naturalWidth>0')
    p.goto(url+'#projects',wait_until='networkidle')
    assert p.locator('[data-project]:visible').count()==6
    p.locator('[data-filter="ml"]').click();assert p.locator('[data-project][data-category="ml"]:visible').count()==min(6, sum(record["category"]=="ml" for record in data["projects"]))
    p.locator('#project-search').fill('resnet pawsight');assert p.locator('[data-project]:visible').count()==1
    p.locator('#project-search').fill('xyz nonexistent');assert p.locator('[data-no-results]').is_visible()
    p.locator('#project-search').fill('');p.locator('[data-filter="all"]').click();p.locator('[data-more]').click();assert p.locator('[data-project]:visible').count()==12
    p.locator('[data-theme-toggle]').click();assert p.locator('html').get_attribute('data-theme')=='dark'
    p.reload(wait_until='networkidle');assert p.locator('html').get_attribute('data-theme')=='dark'
    p.locator('[data-theme-toggle]').click()
    p.goto(url+'#projects',wait_until='networkidle')
    assert p.locator('[data-project]:visible').first.locator('h3 a').get_attribute('href').endswith('/regional-load-shedding/')
    p.locator('[data-project]:visible h3 a[href$="/lifeos/"]').click();assert '/projects/lifeos/' in p.url
    p.reload(wait_until='networkidle');assert 'LifeOS' in p.locator('h1').inner_text()
    p.locator('[data-gallery-item]').first.click();assert p.locator('#gallery-dialog').is_visible()
    p.keyboard.press('Escape');assert not p.locator('#gallery-dialog').is_visible()
    p.goto(url)
    p.screenshot(path=str(artifact_dir/'desktop.png'),type='png')
    for link,target in [('.nav-contact','#contact .actions'),('.hero a[href="#research"]','#research h2'),
                        ('.hero a[href="#projects"]','#projects h2'),('.nav-links a[href="#awards"]','#awards h2')]:
        p.locator(link).click()
        expect(p.locator(target)).to_be_in_viewport(ratio=0.95)
    tiles=p.locator('#awards-grid [data-gallery-item]')
    expect(tiles).to_have_count(10)
    expect(p.locator('#awards-grid .credential-card')).to_have_count(12)
    tiles.first.click()
    expect(p.locator('#gallery-dialog')).to_be_visible()
    p.keyboard.press('ArrowRight')
    expect(p.locator('#gallery-dialog img')).to_have_attribute('src',urljoin(url,tiles.nth(1).get_attribute('href')))
    p.locator('[data-gallery-zoom]').click()
    expect(p.locator('[data-gallery-zoom]')).to_have_attribute('aria-pressed','true')
    p.keyboard.press('Escape')
    expect(tiles.first).to_be_focused()
    p.goto(url)
    for width in [320,360,375,390,430,768,925,950,1024,1280,1440,1920]:
        p.set_viewport_size({'width':width,'height':900});p.reload(wait_until='networkidle')
        assert_no_horizontal_overflow(p,f'Homepage at {width}px')
        columns=3 if width>=960 else 2 if width>=350 else 1
        for grid_id in ('awards','projects'):
            grid=p.locator('#'+grid_id+'-grid')
            column_count='el=>getComputedStyle(el).gridTemplateColumns.split(" ").length'
            assert grid.evaluate(column_count)==columns,(width,grid_id)
            if width in (390,1440):
                for n in ((3,4) if grid_id=='awards' and width>=1200 else (columns-1,columns)):
                    p.locator(f'#{grid_id} [data-cols="{n}"]').click()
                    assert grid.evaluate(column_count)==n,(width,grid_id,n)
                assert_no_horizontal_overflow(p,f'{grid_id} after column changes')
        if width in (390,925,950):
            p.locator('[data-menu-toggle]').click();assert p.locator('[data-menu]').is_visible()
            p.locator('[data-menu] a').first.focus();p.keyboard.press('Escape');assert not p.locator('[data-menu]').is_visible()
            assert p.locator('[data-menu-toggle]').evaluate('(e)=>e===document.activeElement')
            assert_no_horizontal_overflow(p,f'Expanded navigation at {width}px')
        if width==390:
            p.locator('[data-menu-toggle]').click();assert p.locator('[data-menu]').is_visible()
            p.locator('[data-menu] a').first.click();assert not p.locator('[data-menu]').is_visible()
            p.evaluate('scrollTo(0,0)');p.screenshot(path=str(artifact_dir/'mobile.png'),type='png')
    data=json.loads((root/'content.json').read_text())
    for record in data['projects']:
        p.goto(url+'projects/'+record['id']+'/',wait_until='networkidle')
        assert p.locator('h1').count()==1
        assert p.locator('h1').inner_text().strip()==record['title']
        for w in (390,1440):
            p.set_viewport_size({'width':w,'height':1000});assert_no_horizontal_overflow(p,record['id']+f' at {w}px')
        broken=[i for i in p.locator('img[src]').evaluate_all('(imgs)=>imgs.filter(i=>i.complete && i.naturalWidth===0).map(i=>i.src)')]
        assert not broken,broken
    for group,folder in [('papers','research'),('datasets','datasets')]:
        for record in data[group]:
            p.goto(url+folder+'/'+record['id']+'/',wait_until='networkidle')
            assert p.locator('h1').inner_text().strip()==record['title']
            for w in (360,390,430,768,1024,1280,1440,1920):
                p.set_viewport_size({'width':w,'height':1000})
                assert_no_horizontal_overflow(p,record['id']+f' at {w}px')
            if group=='papers':
                assert 'Accepted & presented' in p.locator('.detail-header .status').inner_text()
            else:
                dl=p.locator('a[download]').first
                assert dl.get_attribute('href').endswith('/citation.bib')
                assert p.request.get(url+'datasets/'+record['id']+'/citation.bib').ok
    assert not errors,errors
    # Verify the failure fallback independently.
    context.unroute('https://api.github.com/users/Musfiq53062')
    context.unroute(chart_uri)
    context.route(chart_uri,lambda r:r.abort())
    context.route('https://api.github.com/users/Musfiq53062',lambda r:r.fulfill(status=403,content_type='application/json',body='{}'))
    p.goto(url,wait_until='networkidle');p.locator('#github').scroll_into_view_if_needed();expect(p.locator("[data-github-status]")).to_contain_text("unavailable",timeout=20000)
    assert p.locator('[data-github-retry]').is_visible()
    expect(p.locator('[data-github-chart-status]')).to_contain_text('Live chart unavailable',timeout=20000)
    assert p.locator('[data-stat=public_repos]').inner_text()==str(data['githubShowcase']['snapshot']['public_repos'])
    assert p.locator('[data-github-telemetry]').evaluate('(i)=>i.complete && i.naturalWidth>0')
    context.unroute(chart_uri)
    context.route(chart_uri,lambda r:r.fulfill(status=200,content_type='image/svg+xml',body=chart_body))
    context.unroute('https://api.github.com/users/Musfiq53062')
    context.route('https://api.github.com/users/Musfiq53062',mock_metrics)
    p.locator('[data-github-retry]').click();expect(p.locator("[data-stat=public_repos]")).to_have_text("12",timeout=20000)
    expect(p.locator('[data-github-chart-status]')).to_contain_text('Latest chart',timeout=20000)
    plain=b.new_context(java_script_enabled=False,viewport={'width':940,'height':900})
    nojs=plain.new_page();nojs.goto(url);assert nojs.locator('[data-menu]').is_visible();assert nojs.locator('[data-project]:visible').count()==len(data['projects'])
    nojs.locator('[data-menu] a[href=\"#research\"]').click();assert nojs.url.endswith('#research')
    plain.close()
    assert not errors,errors
    b.close()
server.shutdown()
print(f"Browser checks passed: responsive widths 320–1920; filters/search/show-more, theme persistence, mobile navigation, gallery; {sum(len(data[group]) for group in ('projects','papers','datasets'))} direct project/research/dataset detail routes, search palette and GitHub fallback, no JS errors.")
