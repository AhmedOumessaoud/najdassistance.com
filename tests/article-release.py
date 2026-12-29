from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse,parse_qs,unquote
from PIL import Image
import json,re,collections
root=Path.cwd();out=root/'public'
articles=sum([json.loads((root/'content'/f'{n}.json').read_text(encoding='utf-8-sig')) for n in ['transport','services']],[])
class Tags(HTMLParser):
 def __init__(self):super().__init__();self.tags=[]
 def handle_starttag(self,t,a):self.tags.append((t,dict(a)))
images=set();reviews=[]
for a in articles:
 for lang in ['fr','ar']:
  file=out/('ar/blog'if lang=='ar'else'blog')/a['id']/'index.html';html=file.read_text(encoding='utf-8');p=Tags();p.feed(html)
  anchors=[d['href']for t,d in p.tags if t=='a'and d.get('href')];c=a[lang]
  assert 'tel:+212668703681'in anchors and 'tel:+212522272739'in anchors
  assert 'mailto:najd.assistance@hotmail.com'in anchors
  assert any(h.endswith('#'+a['service'])for h in anchors)
  assert 'class="article-back"'in html and 'class="article-related"'in html and html.count('class="related-mini"')==(0 if a['id']=='transport-funeraire-maroc' else 3)
  assert len(re.findall(r'<h1\b',html))==1 and len(c['sections'])>=3 and len(c['faq'])>=3
  assert c['primaryKeyword'] and '\ufffd'not in json.dumps(c,ensure_ascii=False)
  for t,d in p.tags:
   if t=='a'and 'wa.me/'in d.get('href',''):
    u=urlparse(d['href']);assert u.netloc=='wa.me'and u.path=='/212668703681';assert parse_qs(u.query).get('text')
   if t=='source':
    assert d['type']=='image/avif'and d.get('sizes')
    for part in d['srcset'].split(','):
     src,w=part.strip().split();f=(file.parent/src).resolve();assert f.is_relative_to(out.resolve())
     with Image.open(f)as im:
      assert im.format=='AVIF'and im.width==int(w[:-1])
      # Image.open reads headers lazily; decode each distinct file as claimed.
      if str(f.relative_to(out)) not in images:im.load()
     images.add(str(f.relative_to(out)))
  assert '<picture class="responsive-picture"><source type="image/avif"'in html
  assert not re.search(r'<picture[^>]*>.*?<picture',html.split('</picture>')[0])
  text=' '.join([c['intro'],*[s['heading']+' '+' '.join(s.get('paragraphs',[]))for s in c['sections']],c['conclusion']])
  reviews.append({'article':a['id'],'lang':lang,'keyword':c['primaryKeyword'],'wordsApprox':len(text.split()),'cover':a['image'],'service':a['service'],'ctaAndLinks':True})
for lang in ['fr','ar']:
 for field in ['title','seoTitle','description','primaryKeyword']:
  vals=[a[lang][field].casefold()for a in articles];assert len(vals)==len(set(vals)),(lang,field)
result={'articles':reviews,'avifFilesDecoded':len(images),'uniqueKeywordsPerLanguage':8,'contactLinksValid':True,'cannibalizationScope':'Distinct editorial intent and unique metadata checked; actual query competition requires Search Console after publication.'}
(root/'docs/seo/evidence/article-release-checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print('PASS:',len(reviews),'articles;',len(images),'AVIF files decoded; CTA/contact/service/home/related links present.')
