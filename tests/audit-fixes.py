from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urljoin,urlparse
import json,re
root=Path.cwd();out=root/'public';host='https://www.najdassistance.com';routes=json.loads((root/'content/routes.json').read_text());expected={host+r['url']:r['file']for r in routes}
class Page(HTMLParser):
 def __init__(self):super().__init__();self.tags=[]
 def handle_starttag(self,t,a):self.tags.append((t,dict(a)))
orgs=[];actions=0;guide_links=0;pages=[]
for url,file in expected.items():
 html=(out/file).read_text(encoding='utf-8');p=Page();p.feed(html)
 for raw in re.findall(r'<script type="application/ld\+json">(.*?)</script>',html,re.S):
  for node in json.loads(raw)['@graph']:
   if node['@type']=='Organization':
    orgs.append(node);assert node['sameAs']==['https://www.google.com/maps?cid=8752946401067954523'];assert {x['telephone']for x in node['contactPoint']}=={'+212668703681','+212522272739'}
    assert all(k not in node for k in ['address','aggregateRating','review','hasCredential'])
 assert len([t for t,d in p.tags if t=='a'and 'data-blog-nav'in d])== (1 if file in ['index.html','fr.html']else 0)
 for t,d in p.tags:
  if t=='a'and (d.get('href','').startswith('tel:')or'wa.me/'in d.get('href','')or'google.com/maps?'in d.get('href','')or'local/writereview?'in d.get('href','')):
   assert d.get('data-conversion-action')in ['phone','whatsapp','google_maps','google_review'];actions+=1
  if t=='script':assert not d.get('src','').startswith('http'),d
 if file in ['index.html','fr.html']:
  assert html.count('class="service-guides"')==6
  for block in re.findall(r'<!-- SERVICE-GUIDES-START -->(.*?)<!-- SERVICE-GUIDES-END -->',html,re.S):
   for href in re.findall(r'href="([^"]+)"',block):assert urljoin(url,href)in expected;guide_links+=1
 if 'transport-funeraire-maroc/'in url:assert 'class="related-mini"'not in html and 'class="article-related"'in html
 pages.append(url)
base=json.dumps({k:v for k,v in orgs[0].items()if k!='hasOfferCatalog'},sort_keys=True)
assert len(orgs)==20
assert all(json.dumps({k:v for k,v in o.items()if k!='hasOfferCatalog'},sort_keys=True)==base for o in orgs)
result={'pages':len(pages),'consistentOrganizations':len(orgs),'serviceGuideLinks':guide_links,'inertConversionMarkers':actions,'analyticsActivated':False,'funeralClusterIsolated':True,'noInventedCredentialsOrRatings':True}
(root/'docs/seo/evidence/audit-2026-12-29/local-fixes.json').write_text(json.dumps(result,indent=2));print(result)
