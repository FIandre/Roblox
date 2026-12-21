"""Check the test shots at final resolution and compare compressed audio packet bytes."""
from release import *
from PIL import Image
base=ROOT.parent/'Flashpoint 09'
stats={}
for f in sorted((ROOT/'Build/renders/faceproof').glob('*.jpg')):
 frame=np.array(Image.open(FRAMES/f.name),dtype=np.int16)
 test=np.array(Image.open(f),dtype=np.int16)
 prior=np.array(Image.open(base/'Build/renders/print'/f.name),dtype=np.int16)
 diff=np.abs(frame-test)
 assert diff.mean()<.01 and diff.max()<10
 stats[f.name]={'mean_abs_error_against_test':float(diff.mean()),'max_error_against_test':int(diff.max()),'pixels_over_28_vs_09':int((np.abs(frame-prior).max(2)>28).sum())}
assert len(stats)==8
print('All test frames retained within render noise',flush=True)
report=dict(frames=stats)
if '--stills' not in sys.argv:
 def packetdigest(p):
  b=sp.check_output([*FF,'-v','error','-i',p,'-map','0:a:0','-c:a','copy','-f','adts','-'])
  return hashlib.sha256(b).hexdigest()
 for f in (OUT,ROOT/'Flashpoint 10 - Phone.mp4'):
  prior=base/f.name.replace('Flashpoint 10','Flashpoint 09')
  newdigest=packetdigest(f)
  assert newdigest==packetdigest(prior),f
  report[f.name]=dict(identical_aac_to_09=True,audio_sha256=newdigest)
  print('Unchanged AAC',f.name,flush=True)
 for ver in [ROOT/'Verification.json', ROOT/'Build/Phone.json']:
  current=json.loads(ver.read_bytes())
  assert current['frames']==COUNT and current['duration_seconds']==93
  other=json.loads((base/ver.relative_to(ROOT)).read_bytes())
  for key in ['frames','duration_seconds','rates','black_frames','white_cut_frames','repeated']:
   assert other[key]==current[key],(key,other[key],current[key])
(ROOT/'Build/Match.json').write_text(json.dumps(report,indent=2))
