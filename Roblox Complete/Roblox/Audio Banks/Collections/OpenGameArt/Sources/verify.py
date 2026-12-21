"""Inventory CC0 originals from public OpenGameArt downloads. No audio processing."""
from pathlib import Path, PurePosixPath
import sys,io,json,re,zipfile,stat,subprocess as sp,hashlib,collections
P=Path(__file__).resolve().parent
D=P.parent
sys.path.insert(0,str(D.parents[2]/'Campus Animation/_Work/voice_clone/.venv/Lib/site-packages'))
import numpy as np,soundfile as sf
sha=lambda b:hashlib.sha256(b).hexdigest()
items=[]; seen=set(); names=set(); assets=[]
def audio(m,a,name,blob,folder,title,words,artist=None,source=None):
 assert len(blob)>100
 ext=Path(name).suffix.lower()
 assert ext in ['.wav','.ogg','.flac']
 x,sr=sf.read(io.BytesIO(blob),always_2d=True,dtype='float32')
 assert np.isfinite(x).all() and np.max(abs(x))>.00001 and 0<len(x)/sr<45 and 1<=x.shape[1]<=2
 sig=sha(x.tobytes())
 if sig in seen:print('Duplicate skipped',name);return
 seen.add(sig)
 title=title.strip()
 assert re.fullmatch(r"[\w .()'&-]+",title),title
 out=D/'Clips'/folder/(title+ext)
 assert out.resolve().is_relative_to((D/'Clips').resolve())
 assert str(out).casefold() not in names,out
 names.add(str(out).casefold())
 out.parent.mkdir(parents=True,exist_ok=True)
 if not out.exists():out.write_bytes(blob)
 assert sha(out.read_bytes())==sha(blob)
 tags=list(dict.fromkeys(re.findall('[a-z]+',(words+' '+title).lower())))
 tags=[t for t in tags if t not in ['s','the','of','vs','a'] and len(t)>1]
 item=dict(path=out.relative_to(D).as_posix(),bank=m['bank'],title=title,source=m['source'],license='CC0 1.0',tags=tags,creator=artist or m['creator'],duration=round(len(x)/sr,6),sample_rate=sr,channels=x.shape[1],sha256=sha(blob),original_name=name,download_url=a['url'])
 if source:item['credit_source']=source
 items.append(item)
def entries(path,spec):
 data=path.read_bytes()
 assert sha(data)==spec['sha256']
 if path.suffix=='.7z':
  assert path.parent.name=='2558'
  listing=sp.check_output(['tar.exe','-tvf',path]).decode().splitlines()
  assert len(listing)==37
  lengths=[]
  for j,line in enumerate(listing,1):
   cols=line.split()
   assert cols[0][0]=='-' and cols[-1]==f'hits/hit{j:02d}.mp3.flac'
   lengths.append(int(cols[4]))
  assert sum(lengths)<4_000_000
  b=sp.check_output(['tar.exe','-xOf',path])
  assert len(b)==sum(lengths)
  pos=0
  for length,line in zip(lengths,listing):
   yield line.split()[-1],b[pos:pos+length]
   pos+=length
 elif path.suffix=='.zip':
  with zipfile.ZipFile(path) as z:
   infos=z.infolist()
   assert len(infos)<500 and sum(i.file_size for i in infos)<180_000_000
   for i in infos:
    assert not i.flag_bits&1 and not stat.S_ISLNK(i.external_attr>>16)
    assert not PurePosixPath(i.filename).is_absolute() and '..' not in PurePosixPath(i.filename).parts and not any(c in i.filename for c in ':\\')
    assert i.file_size<15_000_000
    if i.is_dir() or '__MACOSX' in i.filename or PurePosixPath(i.filename).name.startswith('.'):continue
    if i.filename.lower().endswith('.txt'):
     slug=PurePosixPath(i.filename).name
     assert re.fullmatch('[a-zA-Z0-9 _-]+[.]txt',slug)
     (path.parent/slug).write_bytes(z.read(i))
     continue
    if i.filename.lower().endswith(('.flac','.wav','.ogg')):yield i.filename,z.read(i)
 else:yield spec['name'],data
def clean(title):
 t=re.sub(r"(?<=[a-z])(?=[A-Z])",' ',title)
 t=re.sub('[._-]+',' ',t)
 return re.sub(r'(\D)(\d+)$',lambda m:m[1]+('' if m[1]==' ' else ' ')+m[2].zfill(2),t).title()
for p in sorted(P.glob('*/manifest.json')):
 m=json.loads(p.read_text('utf8'))
 assert m['license']=='CC0 1.0'
 slug=p.parent.name
 if slug=='2558':
  m.update(creator='Independent.nu',submitted_by='qubodup')
 if slug=='3-melee-sounds':m.update(creator='Iwan Gabovitch (qubodup), edited by remaxim')
 p.write_text(json.dumps(m,ensure_ascii=False,indent=2),'utf8')
 initial=len(items)
 for spec in m['sources']:
  for name,b in entries(p.parent/spec['file'],spec):
   stem=Path(name).stem
   t=clean(stem);artist=orig=None
   if slug=='2558':
    folder='Hits and punches';t='Punch '+stem[3:5];words='hit impact punch strike melee'
   elif slug.startswith('150-'):
    id=re.search(r'_(s\d\d)\.wav$',name).group(1)
    if id in ('s02','s03','s04'):continue
    credits=(p.parent/'LICENSES.txt').read_text('utf8').replace('\r','')
    artist,orig=re.search(r'\['+id+r'\] ([^\n]+)\s+Source: ([^\s]+)\s+License: CC0 1.0 Universal',credits).groups()
    t=clean(stem[:-4]).replace('Stereo Up','Stereo').replace('Stereoup','Stereo')
    part=name[:2]
    folder,words={'01':('Combat/Strikes','hit melee impact'),'02':('Combat/Ranged','energy ranged projectile'),'03':('Combat/Destruction','explosion impact blast'),'04':('Combat/Spells','magic energy')}[part]
    if 'Spell' in t:folder='Combat/Spells/'+t.split()[0];words='elemental spell magic hit impact'
    if 'Zap' in t or 'Electric' in t:words+=' electric lightning'
    if 'Laser' in t:words+=' beam'
    if 'Glass' in t:words+=' shatter break'
    if 'Charge' in t:words+=' charge power'
   elif slug=='100-cc0-sfx':
    if stem.split('_')[0] not in ('glass','metal','slam','hit','explosion','gong'):continue
    folder='Glass and impacts';words={'glass':'glass break shatter','metal':'metal clash strike','slam':'slam hit impact','hit':'hit impact melee','explosion':'explosion blast','gong':'gong metal ring'}[stem.split('_')[0]]
   elif slug=='50-cc0-sci-fi-sfx':
    if stem.split('_')[0] not in ('teleport','explosion','shoot','rocket') and not stem.startswith('retro_laser'):continue
    folder='Energy';words='energy '+('vanish teleport' if 'teleport' in stem else 'blast')
   elif slug.startswith('10-impact'):folder='Shield blocks';t=t.replace('Impact','Block');words='shield block parry impact'
   elif slug.startswith('20-sword'):folder='Swords';words='sword steel blade metal '+('parry clash' if 'clash' in stem else 'attack swing slash')
   elif slug.startswith('3-melee'):folder='Melee';words='melee strike'
   elif slug=='swishes-sound-pack':folder='Swishes';words='swish whoosh dash movement swing air'
   elif slug=='thwack-sounds':folder='Thwacks';words='hit slap punch impact'
   elif slug=='earth-element-magic-spell':
    if not name.endswith('flac'):continue
    folder='Magic';words='earth elemental spell magic'
   elif slug=='magic-spell-sfx':folder='Magic';words='magic spell energy'
   elif slug=='machete-vs-spatula':folder='Machete';words='clash parry sword metal blade'
   elif slug=='synthesized-explosion':folder='Energy';words='explosion blast'
   else:raise ValueError(slug)
   audio(m,spec,name,b,folder,t,words,artist,orig)
 m['count']=len(items)-initial
 assets.append(m)
 print(slug,m['count'])
items.sort(key=lambda k:k['path'].lower())
assert len(items)==len(list((D/'Clips').rglob('*.*')))
for name,obj in [('index',items),('licenses',assets)]:
 (D/(name+'.json')).write_text(json.dumps(obj,ensure_ascii=False,indent=2),'utf8')
print('Complete',len(items),sum(i['duration'] for i in items),collections.Counter(Path(i['path']).suffix for i in items))
