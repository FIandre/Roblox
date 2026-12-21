"""Verify the face-only revision against Flashpoint 09."""
from release import *
from PIL import Image
prior=ROOT.parent/'Flashpoint 09'
prev=prior/'Build/renders/print'
def same(p,q):
 return p.read_bytes()==q.read_bytes()
def digest(p):
 with p.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
old=json.loads((prev/'motion.json').read_bytes())
new=json.loads((FRAMES/'motion.json').read_bytes())
assert len(old)==len(new)==COUNT
# Earlier roof renders predate the optional source-time field. Validate the
# 109 newly written times against the exact two linear sections in edit.js.
missing=[int(k) for k in old if 'source' not in old[k] and 'source' in new[k]]
assert sorted(missing)==[*range(610,614),*range(705,810)]
for n in missing:
 old[str(n)]['source']=n if n<=613 else n+48
changes=[k for k in old if old[k]!=new[k]]
assert not changes,changes[:10]
active={i for i in range(COUNT) if 'Meguna' in new[str(i)]['actors']}
assert active==set(range(610,810))|set(range(1392,1536))|set(range(1951,2394))
for f in (prior/'Source').iterdir():
 if f.suffix in ('.png','.json','.bin','.js','.jpg','.ass','.cjs') and f.name not in ('scene.js','expression.js'):
  assert same(f,SRC/f.name),f.name
assert same(AUDIO,prior/'Audio/mix.wav')
assert same(ROOT/'Flashpoint 10 - English.srt',prior/'Flashpoint 09 - English.srt')
tex=SRC/'15543957823.png'
assert digest(tex)=='f8de4bfd7341e6c3426e222e548a3c955f3e2f8d638c86d8d437af9cf786770d'
assert Image.open(tex).size==(1024,1024)
_,_,o,count,asset=next(x for x in json.loads((SRC/'bodies.json').read_bytes()) if x[:2]==['Meguna','Face'])
assert asset=='atlas62d2b9cc7c18.png' and count==4752
uv=np.fromfile(SRC/'bodies.bin','<f4',count=count*8,offset=o).reshape(-1,8)[:,6:].astype(float)
native=(uv*[1024,512]-[774,264])/[116,112]
assert native.min()>0 and native.max()<1
same_active=0
updated=[]
for i in range(COUNT):
 fname=f'{i:04d}.jpg'
 if same(FRAMES/fname,prev/fname):same_active+=int(i in active)
 else:
  assert i in active,i
  updated.append(i)
assert all(i in updated for i in [679,685,1402,2037,2038,2071,2091])
proofs=[]
for img in (ROOT/'Build/renders/faceproof').glob('*.jpg'):
 if same(img,FRAMES/img.name):proofs.append(int(img.stem))
result=dict(frames=COUNT,active=len(active),verified_new_source_timestamps=len(missing),reused_clean_frames=COUNT-len(active),same_active=same_active,changed=len(updated),changed_range=[min(updated),max(updated)],exact_test_matches=sorted(proofs),
 matching_motion_records=len(new),source=tex.name,texture_sha256=digest(tex),face_uv_corners=count,native_uv_range=[native.min(0).tolist(),native.max(0).tolist()],master_mix_sha256=digest(AUDIO),srt_unchanged=True,ass_unchanged=True)
print(result,flush=True)
(ROOT/'Build/Face checks.json').write_text(json.dumps(result,indent=2))
