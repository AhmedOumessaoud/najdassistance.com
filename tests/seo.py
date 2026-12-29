from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urljoin,urlparse,parse_qs,unquote
from urllib.robotparser import RobotFileParser
from xml.etree import ElementTree as ET
from urllib.request import urlopen
from urllib.error import HTTPError
from PIL import Image
import json,collections,re,gzip,hashlib
ROOT=Path.cwd();OUT=ROOT/'public';HOST='https://www.najdassistance.com';LOCAL='http://127.0.0.1:8001'
routes=json.loads((ROOT/'content/routes.json').read_text());known={HOST+x['url']:x for x in routes}
class Page(HTMLParser):
 def __init__(self):super().__init__();self.tags=[]
 def handle_starttag(self,t,a):self.tags.append((t,dict(a)))
pages={url:Page() for url in known}
for url,p in pages.items():p.feed((OUT/known[url]['file']).read_text(encoding='utf-8'))
checks=collections.Counter();titles=[];descriptions=[];resources=set();contacts=0
for url,p in pages.items():
 ids=[d['id'] for t,d in p.tags if 'id'in d];assert len(ids)==len(set(ids)),url
 canonical=[d['href'] for t,d in p.tags if t=='link'and d.get('rel')=='canonical'];assert canonical==[url],(url,canonical)
 alternatives={d['hreflang']:d['href'] for t,d in p.tags if t=='link'and 'hreflang'in d};assert set(alternatives)=={'fr-MA','ar-MA','x-default'}
 for code,target in alternatives.items():
  assert target in known,(url,target)
  reverse={d['hreflang']:d['href'] for t,d in pages[target].tags if t=='link'and 'hreflang'in d};assert url in reverse.values()
 for t,d in p.tags:
  if t=='meta'and d.get('name')=='robots':assert 'noindex'not in d.get('content','')
  if t=='meta'and d.get('name')=='description':descriptions.append(d['content'])
  if t=='img'and d.get('src'):
   assert 'alt'in d
   source=(OUT/known[url]['file']).parent/d['src'];im=Image.open(source)
   assert (int(d['width']),int(d['height']))==im.size,(url,d['src'],im.size,d.get('width'),d.get('height'))
  if t in ['img','source']:
   for part in d.get('srcset','').split(','):
    if not part.strip():continue
    src,width=part.strip().split();variant=(OUT/known[url]['file']).parent/src
    with Image.open(variant) as v:assert int(width[:-1])==v.width
    resources.add(urlparse(urljoin(url,src)).path)
  if t=='a'and d.get('href'):
   href=d['href'];target=urljoin(url,href);parsed=urlparse(target)
   if href.startswith('tel:'):assert href in ['tel:+212668703681','tel:+212522272739'];contacts+=1
   elif parsed.netloc=='wa.me':assert parsed.path=='/212668703681'and parse_qs(parsed.query).get('text');contacts+=1
   elif parsed.netloc==urlparse(HOST).netloc:
    dest=parsed._replace(fragment='',query='').geturl();assert dest in known,(url,href,target)
    if parsed.fragment:assert any(d.get('id')==unquote(parsed.fragment) for t,d in pages[dest].tags),(url,target)
  if t in ['img','script','link']:
   resource=d.get('src')or(d.get('href')if d.get('rel')in ['stylesheet','icon','preload']else None)
   if resource and not resource.startswith('http'):resources.add(urlparse(urljoin(url,resource)).path)
 html=(OUT/known[url]['file']).read_text(encoding='utf-8')
 titles+=re.findall(r'<title>(.*?)</title>',html,re.S)
 assert len(re.findall(r'<h1\b',html))==1
 if url.endswith('/blog/'):
  first=re.search(r'<article class="blog-card">.*?(<img[^>]*>)',html,re.S).group(1)
  assert 'loading="lazy"'not in first and 'fetchpriority="high"'in first
 if 'class="article-content"'in html:
  cover=re.search(r'<figure class="article-cover">(.*?)</figure>',html,re.S).group(1)
  assert 'loading="lazy"'not in cover and 'fetchpriority="high"'in cover
 assert 'https://najdassistance.com' not in html
 for raw in re.findall(r'<script type="application/ld\+json">(.*?)</script>',html,re.S):
  data=json.loads(raw);graph=data['@graph'];org=next(e for e in graph if e['@type']=='Organization')
  assert org['@id']==HOST+'/#organization'
  for item in graph:
   assert 'aggregateRating'not in item and 'review'not in item
   if item['@type']=='BlogPosting':assert item['author']['@id']==org['@id']and item['publisher']['@id']==org['@id']
 with urlopen(LOCAL+known[url]['url']) as response:assert response.status==200
 checks['pages']+=1
assert len(titles)==len(set(titles));assert len(descriptions)==len(set(descriptions))
for resource in resources:
 with urlopen(LOCAL+resource) as response:assert response.status==200
 checks['resources']+=1
ns={'s':'http://www.sitemaps.org/schemas/sitemap/0.9','x':'http://www.w3.org/1999/xhtml'}
sitemap=ET.parse(OUT/'sitemap.xml');locs=[e.text for e in sitemap.findall('s:url/s:loc',ns)];assert set(locs)==set(known)
for e in sitemap.findall('s:url',ns):
 alternate={a.attrib['hreflang']:a.attrib['href'] for a in e.findall('x:link',ns)};assert len(alternate)==3
 current=e.find('s:loc',ns).text
 html_alts={d['hreflang']:d['href'] for t,d in pages[current].tags if t=='link'and 'hreflang'in d};assert alternate==html_alts
robot=RobotFileParser();robot.parse((OUT/'robots.txt').read_text().splitlines());assert all(robot.can_fetch('*',url)for url in known)
for internal in ['/docs/seo/SEO-FINAL-REPORT.md','/content/drafts.json','/scripts/generate-blog.mjs','/Najd-Assistance-Codex-SEO.md','/page-inexistante-audit']:
 try:urlopen(LOCAL+internal);raise AssertionError('Unexpected public file '+internal)
 except HTTPError as e:assert e.code==404
for a in json.loads((ROOT/'content/drafts.json').read_text(encoding='utf-8')):
 assert not any(a['id']in url for url in known)
# The Hero markup may only differ in technical image attributes, not content or structure.
import subprocess
for file in ['index.html','fr.html']:
 before=subprocess.check_output(['git','show','HEAD:'+file]).decode('utf-8');after=(OUT/file).read_text(encoding='utf-8')
 extract=lambda x:re.search(r'<section class="hero".*?</section>',x,re.S).group(0)
 def normalize(x):
  x=re.sub(r'<picture class="responsive-picture"><source[^>]*>(<img[^>]*>)</picture>',r'\1',x)
  return re.sub(r'\s(?:srcset|sizes|decoding|data-conversion-action)="[^"]*"','',x)
 assert normalize(extract(before))==normalize(extract(after)),file+' hero modified'
checks['contact_links']=contacts;checks['sitemap_urls']=len(locs);checks['private_paths_404']=5
result={'checks':dict(checks),'unique_titles':len(titles),'unique_descriptions':len(descriptions),'hero_content_preserved':True,'drafts_excluded':True}
(ROOT/'docs/seo/evidence/static-tests.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result))
