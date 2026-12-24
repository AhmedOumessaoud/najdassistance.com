import json
from pathlib import Path
from urllib.request import urlopen
from jsonschema import Draft7Validator
config=json.loads(Path('vercel.json').read_text(encoding='utf-8-sig'))
with urlopen('https://openapi.vercel.sh/vercel.json')as r:schema=json.load(r)
errors=list(Draft7Validator(schema).iter_errors(config));assert not errors,[e.message for e in errors]
r=config['redirects'];assert all(x['statusCode']==301 for x in r)
assert r[0]['source']=='/index.html' and r[0]['destination']=='https://www.najdassistance.com/'
assert r[1]['source']=='/:path*/index.html' and r[1]['destination']=='https://www.najdassistance.com/:path*/'
assert r[2]['has']==[{'type':'host','value':'najdassistance.com'}]
result={'officialSchema':'https://openapi.vercel.sh/vercel.json','instanceValid':True,'explicitRedirects301':len(r),'runtimeRedirectsTested':False,'remaining':'Verify real Vercel status codes, query retention, host redirects and slash behavior after authorized deployment.'}
Path('docs/seo/evidence/vercel-config-validation.json').write_text(json.dumps(result,indent=2))
print(result)
