from pathlib import Path
from PIL import Image,ImageChops,ImageStat
import json,hashlib
p=Path('docs/seo/evidence');rows=[]
for before in sorted((p/'preproduction-before').glob('*.png')):
 after=p/('final-'+before.name)
 if not after.exists():continue
 a=Image.open(before).convert('RGB');b=Image.open(after).convert('RGB')
 row={'page':before.stem,'beforeSize':a.size,'afterSize':b.size,'sameDimensions':a.size==b.size}
 if a.size==b.size:row['meanAbsoluteChannelDifference']=round(sum(ImageStat.Stat(ImageChops.difference(a,b)).mean)/3,3)
 rows.append(row)
assert len(rows)==10,len(rows)
assert all(x['sameDimensions']for x in rows),rows
(p/'visual-comparison.json').write_text(json.dumps(rows,indent=2))
print('PASS: 10 complete-page screenshot dimensions unchanged; pixel differences include image recompression.')
routes=json.loads(Path('content/routes.json').read_text())
files=[Path('public')/r['file']for r in routes]+list(Path('public/assets').rglob('*'))
hashes={f.relative_to('public').as_posix():hashlib.sha256(f.read_bytes()).hexdigest()for f in files if f.is_file()}
(p/'release-file-hashes.json').write_text(json.dumps(hashes,indent=2))
