"""Episode, Earth-828. Sealed Redo skyline, supplied Scott and imported S19 mist."""
import sys,re,json,hashlib,subprocess
from pathlib import Path
from imageio_ffmpeg import get_ffmpeg_exe
here=Path(__file__).resolve().parent
redo=here.parents[1];s=redo/'Section 03';film=redo.parent/'Full 01';root=film.parents[1]
sys.path.insert(0,str(film/'engine'))
import render
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
reg=json.loads((s/'Inside/Light/Register.json').read_text())
allowed={root/k for k in reg['loaded']}
routes={k:root/q for k,q in reg['sources'].items()}
for p in allowed|set(routes.values()):
    k=p.relative_to(root).as_posix()
    assert sha(p)==(reg['inputs']|reg['outputs'])[k],p
for q in json.loads((redo/'Section 02/Basin/Review/Register.json').read_text())['inputs']:
    if q['file'].endswith(('SkeletonUtils.js','S19.glb')):
        assert sha(root/q['file'])==q['sha256']
        allowed.add(root/q['file'])
routes.update({'inside.js':s/'Inside/Seat/inside.js','outer.js':s/'Exterior/take.js','keys.js':s/'Reaction/easing.js','stage-ny.js':here/'stage.js'})
assert sha(routes['inside.js'])=='4b91f386bd7408e239a4c31db13997664c8605fb81f96ac65f0d27b2dfa80cf2'
routes.pop('main.js')
memory={k:p.read_bytes() for k,p in routes.items()}
old=render.LocalHandler.do_GET
def serve(self):
    u=self.local_path()
    if u.startswith(render.BASE) and u[len(render.BASE):] in memory:
        data=memory[u[len(render.BASE):]]
        self.response('text/javascript',len(data));self.wfile.write(data);return
    if u==render.BASE or (root/u.lstrip('/')).resolve() in allowed:return old(self)
    return self.send_error(404)
render.LocalHandler.do_GET=serve
shots={'Escape':(3360,3540),'Sync':(3750,3900),'Fire':(4308,4332),'Rest':(4558,4576)}
ff=get_ffmpeg_exe()
for name in sys.argv[1:]:
    a,b=shots[name]
    src=here/(name+'.mp4');tmp=here/(name+'.source.mp4')
    if src.exists():raise FileExistsError(src)
    memory['main.js']=(here/('actors.js' if name in ('Sync','Rest') else 'rush.js')).read_bytes()
    sys.argv=[sys.argv[0],'--start',str(a),'--end',str(b),'--transport','rgba','--out',str(tmp),'--width','1080','--height','1920','--query','shot='+name]
    args=render.cli();out=render.Output(args)
    try:render.run(args,out)
    finally:out.close()
    submit=here/(name+'.tv.mp4')
    subprocess.run([ff,'-nostdin','-loglevel','error','-xerror','-n','-i',tmp,'-map','0:v:0','-an','-c:v','copy','-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv','-movflags','+faststart',submit],check=True)
    meta=subprocess.run([ff,'-nostdin','-hide_banner','-xerror','-i',submit,'-f','null','-'],capture_output=True,text=True,check=True).stderr
    stream=next(l for l in meta.splitlines() if 'Video:' in l)
    assert all(x in stream for x in ['h264','tv, bt709','1080x1920','30 fps']) and 'Audio:' not in meta
    assert int(re.findall(r'frame=\s*(\d+)',meta)[-1])==b-a
    submit.rename(src)
    print('DELIVERED',src,b-a,stream,flush=True)
