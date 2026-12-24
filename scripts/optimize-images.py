import json
from pathlib import Path
from PIL import Image
root=Path(__file__).resolve().parents[1]
manifest={}
for file in sorted((root/'assets/images').glob('*')):
 if file.suffix.lower() not in ['.webp','.png'] or '-w' in file.stem: continue
 with Image.open(file) as img:
  width,height=img.size
  data={'src':'assets/images/'+file.name,'width':width,'height':height,'variants':[]}
  if file.suffix=='.webp' and width>400 and 'logo' not in file.name:
   for target in [160,320,480,768,960,1280]:
    if target>=width:continue
    path=file.with_name(file.stem+'-w'+str(target)+'.webp')
    scaled=img.copy();scaled.thumbnail((target,10000));scaled.save(path,'WEBP',quality=80,method=6)
    data['variants'].append({'src':'assets/images/'+path.name,'width':scaled.width,'height':scaled.height})
  data['variants'].append({'src':data['src'],'width':width,'height':height})
  if file.suffix=='.webp' and width>400 and 'logo' not in file.name:
   data['avif']=[]
   for variant in data['variants']:
    # Encode from the preserved original, never from another lossy derivative.
    scaled=img.copy();scaled.thumbnail((variant['width'],10000))
    dest=root/Path(variant['src']).with_suffix('.avif')
    scaled.save(dest,'AVIF',quality=55,speed=6)
    data['avif'].append({'src':dest.relative_to(root).as_posix(),'width':scaled.width,'height':scaled.height})
  data['illustration']=file.stem in ['service-funeraire','soins-illustration','soins-domicile-illustration']
  manifest[file.stem]=data
(root/'content/images.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print('Manifest:',len(manifest),'images; responsive variants prepared.')
