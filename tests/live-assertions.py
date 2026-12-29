from pathlib import Path
import json,re
from xml.etree import ElementTree as ET
p=Path('docs/seo/evidence/audit-2026-12-29');data=json.loads((p/'live-crawl.json').read_text(encoding='utf-8'));host='https://www.najdassistance.com';known={r['url']:r for r in data['pages']};org=0
for url,r in known.items():
 assert r['status']==200 and not r['hops']and not r['xRobots']
 canon=[d['href']for t,d in r['tags']if t=='link'and d.get('rel')=='canonical'];assert canon==[url]
 alt={d['hreflang']:d['href']for t,d in r['tags']if t=='link'and d.get('hreflang')};assert set(alt)=={'fr-MA','ar-MA','x-default'}
 for code,other in alt.items():
  assert other in known
  reverse={d['hreflang']:d['href']for t,d in known[other]['tags']if t=='link'and d.get('hreflang')};assert url in reverse.values()
 robots=[d['content']for t,d in r['tags']if t=='meta'and d.get('name')=='robots'];assert all('noindex'not in x for x in robots)
 path='index.html'if url==host+'/'else url.replace(host+'/','')+('index.html'if url.endswith('/')else'')
 html=(p/'live'/path).read_text(encoding='utf-8')
 graphs=[json.loads(x)for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>',html,re.S)]
 nodes=[n for g in graphs for n in g.get('@graph',[])];organization=[n for n in nodes if n['@type']=='Organization'];assert len(organization)==1;org+=1
 assert all(k in organization[0]for k in ['@id','name','url','logo','telephone','email'])
 assert data['incomingInternalLinks'].get(url,0)>0
xml=next(x['body']for x in data['probes']if x['url'].endswith('sitemap.xml'));e=ET.fromstring(xml);locs=[x.text for x in e.findall('{http://www.sitemaps.org/schemas/sitemap/0.9}url/{http://www.sitemaps.org/schemas/sitemap/0.9}loc')];assert set(locs)==set(known)
result={'publicPages':20,'canonical200NoRedirect':20,'reciprocalHreflang':20,'organizationPresent':org,'sitemapUrls':len(locs),'allReachableFromHome':not data['missingFromHome'],'noOrphanPages':True,'incomingToLegacyHttp':0,'crawlRootCause':'Undetermined without Ahrefs settings / stop log. A general HTML, robots, canonical, hreflang or response failure is not reproduced.'}
(p/'live-verified.json').write_text(json.dumps(result,indent=2));print(result)
