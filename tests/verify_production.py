"""Post-deployment HTTP checks for the exact GitHub Pages public URL."""
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from html import unescape
import json, os, time
ROOT=Path(__file__).resolve().parents[1]
data=json.loads((ROOT/'content.json').read_text())
base=os.environ.get('PORTFOLIO_LIVE_URL','https://musfiq53062.github.io/Portfolio/').rstrip('/')+'/'
assert base=='https://musfiq53062.github.io/Portfolio/',f'Unexpected production URL: {base}'
def fetch(path):
    req=Request(base+path,headers={'User-Agent':'Portfolio release verification','Cache-Control':'no-cache'})
    with urlopen(req,timeout=30) as response:
        assert response.status==200, (path,response.status)
        assert response.url.startswith(base), f'Unexpected redirect: {response.url}'
        return response.read()
last=None
for i in range(12):
    try:
        home=fetch('').decode()
        assert 'Md. Musfiqur' in home
        assert 'datasets/extended-bangladesh-electricity/' in home
        break
    except Exception as exc:
        last=exc
        time.sleep(5)
else: raise RuntimeError('Deployment not available at expected revision') from last
for group,folder in [('projects','projects'),('papers','research'),('datasets','datasets')]:
    for record in data[group]:
        route=folder+'/'+record['id']+'/'
        html=unescape(fetch(route).decode())
        assert record['title'] in html,route
        assert base+route in html, 'Canonical route missing: '+route
        if group=='datasets':
            bib=fetch(route+'citation.bib').decode()
            assert record['citation']['doi'] in bib
        print('OK',route)
assert fetch('documents/Md-Musfiqur-Rahman-CV.pdf').startswith(b'%PDF-')
assert fetch('sitemap.xml').startswith(b'<?xml')
print('Production HTTP verified: homepage, 21 detail pages, 2 dataset citations, CV PDF and sitemap.')
