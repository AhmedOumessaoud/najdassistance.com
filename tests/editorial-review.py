"""Local editorial diagnostics, not a claim about Google's query rankings."""
from pathlib import Path
from collections import Counter
from itertools import combinations
import json,re,unicodedata

root=Path(__file__).resolve().parents[1]
articles=sum([json.loads((root/'content'/f'{name}.json').read_text(encoding='utf-8-sig')) for name in ['transport','services']],[])
out=root/'docs/seo/evidence/revalidation-2026-12-24'
out.mkdir(parents=True,exist_ok=True)
def text_values(value):
    if isinstance(value,str):yield value
    elif isinstance(value,list):
        for item in value:yield from text_values(item)
    elif isinstance(value,dict):
        for key,item in value.items():
            if key not in ['primaryKeyword','secondaryKeywords','seoTitle','description','category']:yield from text_values(item)
def shingles(text):
    words=re.findall(r'\w+',unicodedata.normalize('NFKC',text).casefold())
    return set(tuple(words[i:i+5]) for i in range(len(words)-4))

records=[];pairs=[]
for language in ['fr','ar']:
    for field in ['title','seoTitle','description','primaryKeyword']:
        values=[a[language][field].strip().casefold() for a in articles]
        assert len(values)==len(set(values)),(language,field,'duplicate')
    texts={}
    for article in articles:
        copy=article[language];values=list(text_values(copy));text=' '.join(values)
        assert '\ufffd' not in text,(article['id'],language,'replacement character')
        texts[article['id']]=shingles(text)
        records.append({'id':article['id'],'language':language,'primaryKeyword':copy['primaryKeyword'],'image':article['image'],'service':article['service'],'sectionHeadings':[s['heading'] for s in copy['sections']],'wordCountApprox':len(re.findall(r'\w+',text)),'exactRepeatedParagraphs':[{ 'text':t,'occurrences':count } for t,count in Counter(t.strip() for t in values if len(t)>120).items() if count>1]})
    for a,b in combinations(articles,2):
        sa,sb=texts[a['id']],texts[b['id']]
        pairs.append({'language':language,'a':a['id'],'b':b['id'],'fiveWordShingleJaccard':round(len(sa&sb)/len(sa|sb),4) if sa|sb else 0})
result={'articleVersions':len(records),'records':records,'mostSimilarPairs':sorted(pairs,key=lambda r:r['fiveWordShingleJaccard'],reverse=True)[:12],'scope':'Unique metadata and lexical overlap are diagnostics only. Distinct purchasing questions must be reviewed editorially; actual cannibalization needs Search Console query/page data. Clinical accuracy, service eligibility and image rights still require business/professional approval.'}
(out/'editorial-diagnostics.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'articles':len(records),'highestLexicalOverlap':result['mostSimilarPairs'][0],'repeatedLongParagraphsWithinArticle':sum(len(r['exactRepeatedParagraphs']) for r in records)},ensure_ascii=True))
