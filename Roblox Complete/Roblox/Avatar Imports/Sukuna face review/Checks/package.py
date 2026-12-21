from pathlib import Path
import json,hashlib,zipfile,html,re,urllib.parse
from PIL import Image
here=Path(__file__).resolve().parent
out=here.parent/'Review'
variants=json.loads((here/'Variants.json').read_bytes())
choices=[
 ('Blue smirk','Closest different face','The eyes stay blue-gray and the mouth keeps its slight smile. The skin is darker and the hair covers the top of the forehead mark.',18629735650),
 ('Original HD','Sharpest close-up','The same face at full resolution. Compare the lower eyelids, the stripe over the nose and the jaw markings.',17831030739),
 ('Red smirk','Four red eyes','A similar smile with heavier lines. The lower pair of eyes stand out and the chin marks reach the edge of the face.',98135326985110),
 ('Red glare','Stern expression','Bright red eyes and a straight mouth. The skin stays close to the original and the wider forehead marking reaches the hairline.',127436175109723)]
def q(name):return urllib.parse.quote(name)
def pictures(name):
 return ''.join(f'<a class="{cl}" href="{ref}{q(name)}.png"><img alt="{name} {cl}" width="750" height="750" src="{ref}{q(name)}.png"></a>' for cl,ref in [('front',''),('angle','Angles/')])
def option(i,name,heading,body,id):
 v=variants[name]
 return f"""<article id="p{i}">{pictures(name)}<h2>{name} <small>{v['dimensions'][0]} × {v['dimensions'][1]} px</small></h2>
 <strong>{heading}</strong><p>{body}</p>
 <footer><a href="{q(v['blend'])}" download>Blender copy</a> <a href="Textures/{v['image']}">Face texture</a> <a href="https://create.roblox.com/store/asset/{id}">Roblox source ↗</a></footer></article>"""
page="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Sukuna in Megumi’s body · Face review</title><style>
*{box-sizing:border-box}body{background:#f6f4ee;color:#132533;margin:0 auto;padding:2.5vh 3vw 3rem;max-width:1180px;font:17px/1.46 'Segoe UI',sans-serif}
header,nav,footer,h2{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px}
header,strong,a{color:#08695c}a{font-weight:600;text-underline-offset:4px}header{font-weight:650;font-size:14px}
h1{font:700 clamp(26px,4vw,44px)/1.15 Georgia,serif;margin:.36em 0 .55em}
input{position:absolute;opacity:0;width:1px;height:1px}label{display:inline-block;cursor:pointer;font-weight:600;font-size:16px;padding:8px 14px;border:1px solid #9eafaf;border-radius:6px}
nav div{display:flex;flex-wrap:wrap;gap:6px}main{display:grid;grid-template-columns:1fr 1fr;gap:min(2.4vw,26px);margin:20px 0}
article,.angle,#turn:checked~main .front{display:none}#turn:checked~main .angle,.front{display:block}img{background:#485462;display:block;width:100%;height:auto;aspect-ratio:1;object-fit:contain}
h2{margin:.45em 0 .18em;font-size:clamp(20px,2.5vw,28px)}small{font-size:15px;font-weight:500;color:#415364}
p{margin:.32em 0 1em}footer{justify-content:flex-start;gap:6px 16px;font-size:16px}
@media(max-width:650px){body{font-size:15px}label,footer,small{font-size:13px}label{padding:6px 8px}h2{display:block}small{display:block}}
"""
for i,key in enumerate(['v0','v1','v2','v3','straight','turn']):
 page+=f'#{key}:checked~nav label[for="{key}"]{{background:#08695c;color:white;border-color:#08695c}}#{key}:focus-visible~nav label[for="{key}"]{{outline:3px solid #db8121}}'
 if i<4:page+=f'#v{i}:checked~main #p{i}{{display:block}}'
page+='</style><header>P02 &nbsp; / &nbsp; FACE REVIEW <a href="Alternatives.jpg">All three alternatives ↗</a></header><h1>Sukuna in Megumi’s body</h1>'
for i,key in enumerate(['v0','v1','v2','v3','straight','turn']):
 group='choice' if i<4 else 'view'
 flag='checked' if i in (0,4) else ''
 page+=f'<input type="radio" name="{group}" id="{key}" {flag}>'
page+='<nav aria-label="Face and angle"><div>'+''.join(f'<label for="v{i}">{c[0]}</label>' for i,c in enumerate(choices))+'</div><div><label for="straight">Front</label><label for="turn">Three-quarter</label></div></nav>'
page+='<main><section>'+pictures('Current')+'<h2>Current <small>≈ 113 × 108 px on face</small></h2><strong>P02 cast</strong><p>The face uses a small area of the shared texture sheet. Both sides use the same head, hair, outfit and lighting.</p><footer><a href="Compare.jpg">Comparison sheet</a><a href="Director.md">Director notes</a></footer></section>'
page+=''.join(option(i,*c) for i,c in enumerate(choices))+'</main>'
(out/'index.html').write_text(page,encoding='utf-8')
for f in re.findall('(?:href|src)="([^"]+)"',page)+re.findall(r'\]\(([^)]+)\)',(out/'Director.md').read_text(encoding='utf-8')):
 if f.startswith('https://'): continue
 assert (out/urllib.parse.unquote(f)).is_file(),f
for p in out.rglob('*'):
 if p.suffix in ['.png','.jpg']: Image.open(p).verify()
for v in ('4.2.3 LTS','5.3.0'):
 checked=json.loads((here/('Verified '+v+'.json')).read_bytes())
 for name,row in variants.items():
  assert hashlib.sha256((out/row['blend']).read_bytes()).hexdigest()==checked[name]['blend_sha256']
  assert hashlib.sha256((out/'Textures'/row['image']).read_bytes()).hexdigest()==row['sha256']
archive=here.parent/'Sukuna faces.zip'
files=sorted(f for f in out.rglob('*') if f.is_file())
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
 for f in files:z.write(f,('Sukuna faces/'+f.relative_to(out).as_posix()))
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None and len(z.namelist())==len(files)
 for f in files: assert z.read('Sukuna faces/'+f.relative_to(out).as_posix())==f.read_bytes()
 print(len(files),'verified files packed',archive.stat().st_size,'bytes')
