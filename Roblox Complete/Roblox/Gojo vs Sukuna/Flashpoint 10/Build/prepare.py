"""Make independent copies of the Flashpoint 09 sources and untouched frames."""
from pathlib import Path
import shutil,hashlib,json
r=Path(__file__).resolve().parents[1]
p=r.parent/'Flashpoint 09'
def clone(a,b):
 b.parent.mkdir(parents=True,exist_ok=True)
 if not b.exists():shutil.copy2(a,b)
for x in (p/'Source').iterdir():
 if not x.is_file() or x.name in ('check09.py','changes.py','captions.py'):continue
 dest=r/'Source'/x.name
 if x.suffix=='.py' and not dest.exists():
  dest.parent.mkdir(exist_ok=True)
  dest.write_bytes(x.read_bytes().replace(b'Flashpoint 09',b'Flashpoint 10'))
 else:clone(x,dest)
for f in ['mix.wav','Sources.json','pass09.py','verify.py','Stems/Narrator.wav','Stems/Gojo.wav']+[x.name for x in (p/'Audio').glob('*.mp3')]:
 clone(p/'Audio'/f,r/'Audio'/f)
clone(p/'Flashpoint 09 - English.srt',r/'Flashpoint 10 - English.srt')
art=r.parents[1]/'Avatar Imports/Sukuna face review/Review/Textures/15543957823.png'
assert hashlib.sha256(art.read_bytes()).hexdigest()=='f8de4bfd7341e6c3426e222e548a3c955f3e2f8d638c86d8d437af9cf786770d'
clone(art,r/'Source/15543957823.png')
base=Path('Build/renders/print')
d=json.loads((p/base/'motion.json').read_bytes())
assert len(d)==2406
clone(p/base/'motion.json',r/base/'motion.json')
for i in range(2406):
 if 'Meguna' not in d[str(i)]['actors']:
  clone(p/base/f'{i:04d}.jpg',r/base/f'{i:04d}.jpg')
print('Unchanged frames ready',len(list((r/base).glob('*.jpg'))))
