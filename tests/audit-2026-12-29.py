from pathlib import Path
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.parse import urljoin,urlparse
from html.parser import HTMLParser
from concurrent.futures import ThreadPoolExecutor
import json,datetime,collections
out=Path('docs/seo/evidence/audit-2026-12-29');out.mkdir(parents=True,exist_ok=True)
class Trace(HTTPRedirectHandler):
 def __init__(self):self.hops=[]
 def redirect_request(self,req,fp,code,msg,headers,newurl):self.hops.append({'status':code,'from':req.full_url,'to':newurl});return super().redirect_request(req,fp,code,msg,headers,newurl)
class Page(HTMLParser):
 def __init__(self):super().__init__();self.tags=[]
 def handle_starttag(self,t,a):self.tags.append((t,dict(a)))
def fetch(url,ua='Mozilla/5.0 NajdTechnicalAudit/1.0'):
 t=Trace()
 try:
  with build_opener(t).open(Request(url,headers={'User-Agent':ua}),timeout=25)as r:
   h=r.read().decode('utf-8','replace');p=Page();p.feed(h)
   row={'url':url,'final':r.url,'status':r.status,'hops':t.hops,'xRobots':r.headers.get('X-Robots-Tag'),'server':r.headers.get('Server'),'tags':p.tags}
   return row,h
 except Exception as e:return {'url':url,'error':str(e),'hops':t.hops},''
host='https://www.najdassistance.com';routes=json.loads(Path('content/routes.json').read_text());urls=[host+r['url']for r in routes]
results={};htmls={}
with ThreadPoolExecutor(max_workers=4)as pool:
 for row,h in pool.map(fetch,urls):results[row['url']]=row;htmls[row['url']]=h
# Count every ordinary HTML link, excluding fragments, without relying on JS or sitemaps.
edges={};incoming=collections.Counter()
for url,row in results.items():
 links=sorted({urljoin(url,d['href']).split('#')[0].split('?')[0]for t,d in row.get('tags',[])if t=='a'and d.get('href')and urljoin(url,d['href']).startswith(host)})
 edges[url]=links
 for target in links:
  if target!=url:incoming[target]+=1
known={host};todo=[host+'/']
while todo:
 u=todo.pop()
 for v in edges.get(u,[]):
  if v not in known:known.add(v);todo.append(v)
# normalize the initial root spelling
known.add(host+'/')
probes=['http://najdassistance.com/','http://www.najdassistance.com/','https://najdassistance.com/','https://najdassistance.com/fr.html?audit=20261229',host+'/index.html',host+'/blog/index.html',host+'/ar/blog/index.html',host+'/blog',host+'/robots.txt',host+'/sitemap.xml',host+'/audit-missing-20261229']
probe=[]
for u in probes:
 row,h=fetch(u);row.pop('tags',None)
 if u.endswith('robots.txt')or u.endswith('sitemap.xml'):row['body']=h
 probe.append(row)
ua=[]
for agent in ['Mozilla/5.0 (compatible; AhrefsSiteAudit/6.1; +http://ahrefs.com/robot/site-audit)','Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)']:
 for u in [host+'/',host+'/fr.html',host+'/ar/blog/transport-apres-hospitalisation/']:
  row,h=fetch(u,agent);row.pop('tags',None);row['agent']=agent;ua.append(row)
for u,h in htmls.items():
 file=next(r['file']for r in routes if host+r['url']==u);dest=out/'live'/file;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(h,encoding='utf-8')
summary={'testedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pages':list(results.values()),'reachableFromHome':sorted(u for u in known if u in results),'missingFromHome':sorted(set(results)-known),'incomingInternalLinks':dict(incoming),'edges':edges,'probes':probe,'userAgentProbes':ua}
(out/'live-crawl.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'pages':[(u,r.get('status',r.get('error')))for u,r in results.items()],'reachable':len(summary['reachableFromHome']),'missing':summary['missingFromHome'],'redirects':[(r['url'],r.get('status'),r['hops'])for r in probe],'userAgentStatus':[(r['agent'].split(';')[1],r['url'],r.get('status'))for r in ua]},ensure_ascii=True))
