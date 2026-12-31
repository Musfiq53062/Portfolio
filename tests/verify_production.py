"""Post-deployment HTTP checks for the exact GitHub Pages public URL."""
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from html import unescape
import json, os, time, hashlib
ROOT=Path(__file__).resolve().parents[1]
data=json.loads((ROOT/'content.json').read_text())
dist=ROOT/'dist'
assert (dist/'index.html').is_file(), 'Build the expected revision before verifying production'
base=os.environ.get('PORTFOLIO_LIVE_URL','https://musfiq53062.github.io/Portfolio/').rstrip('/')+'/'
assert base=='https://musfiq53062.github.io/Portfolio/',f'Unexpected production URL: {base}'
def fetch(path):
    req=Request(base+path,headers={'User-Agent':'Portfolio release verification','Cache-Control':'no-cache'})
    with urlopen(req,timeout=30) as response:
        assert response.status==200, (path,response.status)
        assert response.url.startswith(base), f'Unexpected redirect: {response.url}'
        return response.read()
def expected(path, remote):
    expected_file=dist/(path+'index.html' if not path or path.endswith('/') else path)
    assert hashlib.sha256(remote).digest()==hashlib.sha256(expected_file.read_bytes()).digest(), 'Production bytes differ from expected build: '+path
    return remote
last=None
for i in range(12):
    try:
        home=expected('',fetch('')).decode()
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
        html=unescape(expected(route,fetch(route)).decode())
        assert record['title'] in html,route
        assert base+route in html, 'Canonical route missing: '+route
        if group=='datasets':
            bib=expected(route+'citation.bib',fetch(route+'citation.bib')).decode()
            assert record['citation']['doi'] in bib
        print('OK',route)
for record in [*data['papers'],*data['education'],*data['awards']]:
    for cert in [record.get('certificate'),*record.get('certificates',[])]:
        if cert and cert.get('highlight'):
            path='assets/'+str(Path(cert['src']).with_suffix(''))+'-thumb.webp'
            expected(path,fetch(path))
assert expected('documents/Md-Musfiqur-Rahman-CV.pdf',fetch('documents/Md-Musfiqur-Rahman-CV.pdf')).startswith(b'%PDF-')
assert expected('sitemap.xml',fetch('sitemap.xml')).startswith(b'<?xml')
for path in ('site.css','site.js','robots.txt','favicon.svg','assets/profile.webp','google2ecfd725b187fad7.html'):
    expected(path,fetch(path))
print(f"Production exact-build SHA-256 and HTTP verified: homepage, {sum(len(data[group]) for group in ('projects','papers','datasets'))} detail pages, dataset citations, CV PDF and sitemap.")
