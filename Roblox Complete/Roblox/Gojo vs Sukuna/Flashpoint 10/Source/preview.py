"""Compact phone copy of the same edit, exported from the full picture frames."""
from release import *
p=ROOT/'Flashpoint 10 - Phone.mp4'
opt=encode_options()
opt[opt.index(FILTER)] = FILTER+',scale=720:1280:flags=lanczos'
opt[opt.index('15')]='20'
opt[opt.index('10')]='6'
opt[opt.index('320k')]='192k'
if 'check' not in sys.argv:
    sp.run([*FF,'-v','error','-filter_threads','4','-framerate','30','-start_number','0','-i',FRAMES/'%04d.jpg','-i',AUDIO,'-frames:v',str(COUNT), *opt,p],cwd=SRC,check=True)
stats=inspect_picture(p, ROOT/'Build'/'Phone.jpg',(720,1280))
stats.update(sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size)
decoded=sp.check_output([*FF,'-loglevel','error','-i',p,'-vn','-f','s16le','-ac','2','-ar','48000','-'])
stats['audio_samples']=len(decoded)//4
assert 4464000<=stats['audio_samples']<4465024
sp.run([sys.executable,'-B',ROOT/'Audio/verify.py',p],check=True,stdout=sp.DEVNULL)
(ROOT/'Build'/'Phone.json').write_text(json.dumps(stats,indent=2))
print('Checked',stats['bytes'], 'bytes,',stats['frames'],'frames',stats['black_seconds'])
