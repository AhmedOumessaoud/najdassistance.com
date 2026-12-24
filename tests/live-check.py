import urllib.request,urllib.error,concurrent.futures,json,datetime,re
from pathlib import Path
class Trace(urllib.request.HTTPRedirectHandler):
 def __init__(self):self.hops=[]
 def redirect_request(self,req,fp,code,msg,headers,newurl):
  self.hops.append({'from':req.full_url,'status':code,'location':newurl});return super().redirect_request(req,fp,code,msg,headers,newurl)
urls=['http://najdassistance.com/','https://najdassistance.com/','https://www.najdassistance.com/','https://www.najdassistance.com/fr.html','https://www.najdassistance.com/index.html','https://www.najdassistance.com/robots.txt','https://www.najdassistance.com/sitemap.xml','https://www.najdassistance.com/audit-inexistant-20261224','https://najdassistance.com/fr.html?seo_audit=20261224']
def check(url):
 trace=Trace();op=urllib.request.build_opener(trace)
 try:
  with op.open(url,timeout=12)as r:
   body=r.read().decode('utf-8','replace');return dict(requested=url,status=r.status,final=r.url,hops=trace.hops,canonical=re.findall(r'<link[^>]*rel="canonical"[^>]*>',body),type=r.headers.get('Content-Type'),xRobots=r.headers.get('X-Robots-Tag'),server=r.headers.get('Server'))
 except urllib.error.HTTPError as e:return dict(requested=url,status=e.code,hops=trace.hops)
 except Exception as e:return dict(requested=url,error=str(e),hops=trace.hops)
with concurrent.futures.ThreadPoolExecutor(max_workers=5)as pool:rows=list(pool.map(check,urls))
Path('docs/seo/evidence/production-before-deployment.json').write_text(json.dumps({'note':'Existing production, not the new local build. No deployment performed.','testedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'results':rows},indent=2),encoding='utf-8')
print('Production check saved:',[(r.get('status','error'),r['requested'])for r in rows])
