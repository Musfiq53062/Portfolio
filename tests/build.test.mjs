import assert from 'node:assert/strict';
import {test} from 'node:test';
import {existsSync,readFileSync} from 'node:fs';
import {join} from 'node:path';
const content=JSON.parse(readFileSync('content.json','utf8'));
const output='dist';
const home=readFileSync(join(output,'index.html'),'utf8');
test('all source project records are unique and link to real standalone detail pages',()=>{
  assert.equal(new Set(content.projects.map(p=>p.id)).size,content.projects.length);
  for(const p of content.projects){
    const path=join(output,'projects',p.id,'index.html');
    assert.ok(existsSync(path),p.id);assert.ok(home.includes('/Portfolio/projects/'+p.id+'/'));
    const html=readFileSync(path,'utf8');
    assert.ok(html.includes('https://musfiq53062.github.io/Portfolio/projects/'+p.id+'/'));
    assert.match(html,/<main id="main" tabindex="-1">/);
    assert.match(html,/<h1 class="detail-title">/);
  }
});
test('every homepage fragment exists and all local resources point to deploy output',()=>{
 const fragments=new Set([...home.matchAll(/href="#([^"]+)"/g)].map(x=>x[1]));
 for(const id of fragments)assert.ok(home.includes('id="'+id+'"'),id);
 for(const page of ['index.html','404.html',...content.projects.map(x=>'projects/'+x.id+'/index.html'),...content.papers.map(x=>'research/'+x.id+'/index.html'),...content.datasets.map(x=>'datasets/'+x.id+'/index.html')]){
    const html=readFileSync(join(output,page),'utf8');
    for(const m of html.matchAll(/(?:href|src)="\/Portfolio\/([^"?#]+)(?:\?[^"#]*)?"/g)){
        const p=m[1].endsWith('/')?join(output,m[1],'index.html'):join(output,m[1]);
        assert.ok(existsSync(p),page+' -> '+p);
    }
 }
});
test('three conference entries, one published dataset and plan-only project statuses preserved',()=>{
 assert.equal(content.papers.length,3);assert.equal(content.datasets.length,1);assert.equal(content.datasets.filter(x=>x.status.startsWith('Published')).length,1);
 assert.match(home,/Accepted and presented/);
 assert.match(home,/Acceptance and presentation do not imply proceedings publication/);
 for(const record of content.projects.filter(x=>x.category==='planned'))assert.match(record.status,/Planning only/i);
});
test('no private telephone, credentials or unverified repository links in public HTML',()=>{
 const htmls=[home,...content.projects.map(x=>readFileSync(join(output,'projects',x.id,'index.html'),'utf8')),...content.papers.map(x=>readFileSync(join(output,'research',x.id,'index.html'),'utf8')),...content.datasets.map(x=>readFileSync(join(output,'datasets',x.id,'index.html'),'utf8'))];
 const allowed=new Set([content.profile.github,...[...content.projects,...content.papers,...content.datasets].flatMap(r=>(r.links||[]).map(l=>l.url)).filter(url=>url.startsWith('https://github.com/'))]);
 for(const html of htmls){
   assert.doesNotMatch(html,/(?:^|[^0-9A-Za-z])(?:\+?880|0)1[3-9]\d{8}(?!\d)/i);
   assert.doesNotMatch(html,/hf_[a-zA-Z0-9]{20,}|KGAT_[a-zA-Z0-9]{20,}|supabase_service_role/i);
   for(const match of html.matchAll(/href="(https:\/\/github\.com\/[^"]+)"/gi)){
      assert.ok(allowed.has(match[1].replaceAll('&amp;','&')), 'Unverified GitHub link');
   }
 }
 assert.ok(existsSync(join(output,'documents','Md-Musfiqur-Rahman-CV.pdf')));
});
test('GitHub Pages output includes a no-Jekyll marker, sitemap and valid robots',()=>{
 assert.ok(existsSync(join(output,'.nojekyll')));
 const xml=readFileSync(join(output,'sitemap.xml'),'utf8');
 assert.equal((xml.match(/<loc>/g)||[]).length,content.projects.length+content.papers.length+content.datasets.length+1);
 assert.match(readFileSync(join(output,'robots.txt'),'utf8'),/Sitemap: https:\/\/musfiq53062.github.io\/Portfolio\/sitemap.xml/);
});

test('paper and dataset records have standalone detail pages and verified dataset citations',()=>{
 for(const p of content.papers){
   const page=readFileSync(join(output,'research',p.id,'index.html'),'utf8');
   assert.ok(home.includes('/Portfolio/research/'+p.id+'/'));
   assert.ok(page.includes('Accepted &amp; presented'));
   assert.match(page,/No DOI or BibTeX is supplied/);
   assert.doesNotMatch(page,/download>Download BibTeX/);
 }
 for(const d of content.datasets){
   const page=readFileSync(join(output,'datasets',d.id,'index.html'),'utf8');
   const bib=readFileSync(join(output,'datasets',d.id,'citation.bib'),'utf8');
   assert.ok(home.includes('/Portfolio/datasets/'+d.id+'/'));
   assert.match(page,/Download BibTeX/);
   assert.ok(bib.includes(d.citation.doi));
   assert.ok(bib.includes(d.citation.authors.join(' and ')));
 }
 assert.match(home,/View research/);
});

test('responsive cover thumbnails are local build assets and full project gallery evidence remains linked',()=>{
 for(const set of home.matchAll(/srcset="([^"]+)"/g)){
   for(const item of set[1].split(', ')){
     const url=item.split(' ')[0];assert.ok(url.startsWith('/Portfolio/'));
     assert.ok(existsSync(join(output,url.replace('/Portfolio/',''))),url);
   }
 }
 assert.match(home,/srcset="\/Portfolio\/assets\//);
 assert.match(home,/rel="preload"[^>]+as="font"/);
 assert.doesNotMatch(home,/script src="\/Portfolio\/theme.js"/);
 assert.ok(readFileSync(join(output,'projects/lifeos/index.html'),'utf8').includes('/Portfolio/assets/lifeos-home.webp'));
});


test('mobile monogram home link has an accessible name',()=>{ assert.match(home,/class="brand"[^>]*aria-label="Md\. Musfiqur Rahman, home"/); });

test('audit 1: skip destination is focusable and mobile menu has a no-script fallback',()=>{
 assert.match(home,/<main id="main" tabindex="-1">/);
 const css=readFileSync('public/site.css','utf8');
 assert.match(css,/:root:not\(\[data-js\]\) .site-header .nav-links\{display:flex/);
 assert.match(css,/\.site-header \.nav-links\.open\{position:absolute/);
});

test('audit 2: command index includes experience, GitHub and searchable project technology',()=>{
 assert.match(home,/data-search="Experience Section"/);
 assert.match(home,/data-search="GitHub Section"/);
 assert.match(home,/data-search="[^"]*Supabase[^"]*"/);
 assert.match(home,/data-command-empty hidden class="subtle" role="status"/);
});

test('audit 3: live metrics expose an accessible status and explicit retry',()=>{
 assert.match(home,/data-github-status role="status"/);
 assert.match(home,/data-github-retry hidden/);
 const js=readFileSync('public/site.js','utf8');
 assert.match(js,/setTimeout\(\(\)=>controller.abort\(\),8000\)/);
 assert.match(js,/Number.isInteger\(d\[key\]\) && d\[key\]>=0/);
});

test('audit 4: every HTML page includes restrictive CSP and no-referrer policy',()=>{
 for(const file of ['index.html','404.html',...content.projects.map(x=>'projects/'+x.id+'/index.html'),...content.papers.map(x=>'research/'+x.id+'/index.html'),...content.datasets.map(x=>'datasets/'+x.id+'/index.html')]){
  const page=readFileSync(join(output,file),'utf8');
  assert.match(page,/http-equiv="Content-Security-Policy"/);
  assert.match(page,/connect-src &#x27;self&#x27; https:\/\/api.github.com/);
  assert.match(page,/form-action &#x27;none&#x27;/);
  assert.match(page,/name="referrer" content="no-referrer"/);
  assert.doesNotMatch(page,/href="javascript:/i);
 }
});

test('audit 5: production verification compares exact built bytes, not stale titles',()=>{
 const verifier=readFileSync('tests/verify_production.py','utf8');
 assert.match(verifier,/hashlib.sha256\(remote\).digest\(\)==hashlib.sha256\(expected_file.read_bytes\(\)\).digest\(\)/);
 const workflow=readFileSync('.github/workflows/pages.yml','utf8').split('  verify-production:')[1];
 assert.match(workflow,/npm run build/);
});

test('public dataset card links to the co-published DOI and BPDB archive only',()=>{
 const [dataset]=content.datasets;
 assert.deepEqual(dataset.links.map(x=>x.url),[
  'https://doi.org/10.17632/yp5y4thtfm.1',
  'https://misc.bpdb.gov.bd/daily-generation-archive',
 ]);
 assert.match(dataset.summary,/Full source attribution and reproduction details/);
});

test('GitHub showcase contains six verified research or software repositories',()=>{
 assert.deepEqual(content.githubShowcase.pinnedProjectIds,['regional-load-shedding','pawsight','lifeos','car-rental','pharmacy','portfolio-cms']);
 const section=home.split('id="github"')[1].split('</section>')[0];
 assert.deepEqual([...section.matchAll(/data-pinned-project="([^"]+)"/g)].map(x=>x[1]),content.githubShowcase.pinnedProjectIds);
 assert.equal((section.match(/Ongoing · planning/g)||[]).length,0);
 assert.equal(content.projects.filter(x=>x.category==='planned').length,0);
 assert.ok(section.includes('data-stat="public_repos">'+content.githubShowcase.snapshot.public_repos+'<'));
 assert.ok(section.includes('Repository count verified on '+content.githubShowcase.snapshot.checked));
 assert.match(section,/data-github-telemetry/);
 assert.ok(existsSync('dist/assets/github-telemetry.svg'));
 assert.match(home,/AI\/ML Engineering · Research · Software Engineering/);
 assert.match(home,/img-src &#x27;self&#x27; data: https:\/\/raw\.githubusercontent\.com\/Musfiq53062\/Musfiq53062\/main\/assets\/telemetry\.svg;/);
});

test('published dataset precedes conference research and the Dean recognition stat matches the verified record',()=>{
 const dean=content.profile.stats.find(s=>s.label==="Dean's List recognitions").value;
 assert.equal(dean,'5');
 assert.ok(home.includes('<strong>×'+dean+'</strong><span>Dean’s List</span>'));
 assert.ok(home.indexOf('id="datasets"')<home.indexOf('id="research"'));
 assert.ok(home.indexOf('href="#datasets"')<home.indexOf('href="#research"'));
 assert.ok(home.indexOf('<span>Published dataset</span>')<home.indexOf('<span>Papers accepted &amp; presented</span>'));
 const section=home.split('id="datasets"')[1].split('</section>')[0];
 assert.ok(section.includes('10.17632/yp5y4thtfm.1'));
});

test('homepage identifies one ProfilePage and stable Person, with distinct detail-page authors and canonical URLs',()=>{
 const getSchema=html=>JSON.parse(html.match(/<script type="application\/ld\+json">([^<]+)<\/script>/)[1]);
 const s=getSchema(home), base='https://musfiq53062.github.io/Portfolio/';
 assert.equal(s['@type'],'ProfilePage');
 assert.equal(s['@id'],base+'#profilepage');
 assert.equal(s.url,base);
 const p=s.mainEntity;
 assert.equal(p['@type'],'Person');
 assert.equal(p['@id'],base+'#person');
 assert.equal(p.name,content.profile.name);
 assert.deepEqual(p.alternateName,['Musfiqur Rahman','Musfiq','Musfiq53062']);
 assert.deepEqual(p.sameAs,[content.profile.github,content.profile.linkedin,content.profile.orcid,'https://cms-musfiq53062.vercel.app/']);
 assert.match(p.affiliation.name,/AIUB/);
 assert.equal(p.image,base+'assets/profile.webp');
 assert.match(home,/<title>Md\. Musfiqur Rahman[^<]*AIUB<\/title>/);
 assert.match(home,/<link rel="canonical" href="https:\/\/musfiq53062\.github\.io\/Portfolio\/">/);
 for(const [kind,items] of [['projects',content.projects],['research',content.papers],['datasets',content.datasets]]){
   for(const item of items){
     const html=readFileSync(join(output,kind,item.id,'index.html'),'utf8');
     const detail=getSchema(html), url=base+kind+'/'+item.id+'/';
     assert.equal(detail['@type'],'CreativeWork');
     assert.equal(detail.url,url);
     assert.equal(detail.author['@id'],p['@id']);
     assert.ok(html.includes('<link rel="canonical" href="'+url+'">'));
   }
 }
 assert.match(readFileSync(join(output,'404.html'),'utf8'),/<meta name="robots" content="noindex">/);
});

test('Search Console verification file survives the build verbatim',()=>{
 const file='google2ecfd725b187fad7.html';
 assert.deepEqual(readFileSync(join(output,file)),readFileSync(join('public',file)));
 assert.equal(readFileSync(join(output,file),'utf8'),'google-site-verification: google2ecfd725b187fad7.html');
});

test('one ordered credential grid contains all ten scans and two recognition records without duplicates',()=>{
 const section=home.split('id="awards-grid"')[1].split('</section>')[0];
 const docs=[...content.papers.map(p=>p.certificate),...content.education.flatMap(x=>x.certificates),
             ...content.awards.map(x=>x.certificate)].filter(Boolean);
 assert.equal(docs.length,10);
 const order=['aiub-deans-list-2025','icoste-2026-presentation','iccit-2026-paper-1610','iccit-2026-paper-2253',
              'aiub-irpc-2026','aiub-sustainable-futures-2026','buet-nsyss','adsc-responsible-ai-2026',
              'hackerrank-sql','hsc-certificate-2021','ssc-certificate-2019','ssc-transcript-2019'];
 assert.deepEqual([...section.matchAll(/id="credential-([^"]+)"/g)].map(m=>m[1]),order);
 assert.equal((section.match(/data-gallery-item/g)||[]).length,10);
 assert.equal((home.match(/id="gallery-dialog"/g)||[]).length,1);
 assert.doesNotMatch(section,/All awards and participation records/);
 assert.doesNotMatch(home,/<img[^>]+src="[^"]*certificates\/[^"]+\.jpg/);
 for(const c of docs){
   const file='/Portfolio/assets/'+c.src;
   const href=file+(c.revision?'?v='+c.revision:'');
   assert.equal(home.split('href="'+href+'"').length-1,1,href);
   assert.ok(section.includes('href="'+href+'"'));
   assert.ok(section.includes('src="'+file.replace(/\.jpg$/,'-thumb.webp')+'"'));
 }
});

test('initial project grid has six illustrated cards and keeps every project searchable',()=>{
 const cards=home.split('id="projects-grid"')[1].split('</section>')[0].split('</article>').slice(0,-1);
 assert.equal(cards.length,content.projects.length);
 const featured=content.projects.filter(p=>p.featured);
 assert.equal(featured.length,6);
 for(const [i,p] of featured.entries()){
   assert.ok(cards[i].includes('href="/Portfolio/projects/'+p.id+'/"'),p.id);
   assert.match(cards[i],/<img /);
 }
 for(const id of ['projects','awards']){
   assert.equal((home.match(new RegExp('aria-controls="'+id+'-grid"','g'))||[]).length,id==='awards'?4:3);
 }
});


test('experience retains only private home tutoring',()=>{
 assert.deepEqual(content.experience.map(x=>x.title),['Private Home Tutor (Part-Time)']);
 assert.match(home,/Private Home Tutor/);
 assert.doesNotMatch(home,/University Course Tutor|Peer Mentor|peer tutoring/i);
});
