"""Tide/Sync/Fire on the master clock inclusive. Source-locked, silent render."""
import contextlib, io, json, hashlib, sys, re, shutil
from pathlib import Path
here=Path(__file__).resolve().parent
s=here.parents[1]/'Section 02'
root=s.parents[2]
film=s.parents[1]/'Full 01'
sys.path.insert(0,str(film/'engine'))
import render
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rel(p):return p.resolve().relative_to(root).as_posix()
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def record(p):return dict(file=rel(p),sha256=sha(p))
baseline=s/'Basin/Review/Register.json'
light=s/'Basin light/RestD/Evidence.json'
assert sha(baseline)=='64f756e5c76d2b5f47a7b5cd7fcd48f55c40ebee9c4a0c3a76bcff0a7592c1bf'
assert sha(light)=='5963e5ed8dfdb7e2e7743c167dad1e1064d7a89dd70e640d58c91cd17d3aa803'
data=load(baseline)
for item in data['inputs']:
    p=root/item['file']
    if sha(p)!=item['sha256']:raise ValueError('Changed '+str(p))
dest=here
routes={k:root/p for k,p in data['routes'].items()}
routes['portraits.js']=routes['main.js']
routes['main.js']=dest/'take.js'
allowed={root/p for p in load(s/'Basin/Pilot/Register.json')['loaded']}
assert allowed <= {root/r['file'] for r in data['inputs']}
allowed.update((film/name).resolve() for name in ('Sets/Water/W3.glb','fittings.js','energy.js','engine/three/examples/jsm/utils/SkeletonUtils.js'))
old=render.LocalHandler.do_GET
def get(self):
    url=self.local_path()
    if url==render.BASE:return old(self)
    if url.startswith(render.BASE) and url[len(render.BASE):] in routes:
        b=routes[url[len(render.BASE):]].read_bytes()
        self.response('text/javascript',len(b));self.wfile.write(b);return
    if (root/url.lstrip('/')).resolve() in allowed:return old(self)
    return self.send_error(404)
render.LocalHandler.do_GET=get
ranges={'Tide':(3540,3750),'Sync':(3750,3900),'Fire':(4332,4356),'Rest':(4540,4558)}
target=sys.argv[1]
small=target not in ranges
if not small: start,end=ranges[target]
w,h=(288,512) if small else (1080,1920)
inputs=[record(p) for p in sorted({*allowed,*routes.values(),dest/'run.py',baseline,light,film/'engine/render.py'})]
capture=['--frames',sys.argv[1],'--out',str(dest/'Scout'),'--replace'] if small else ['--start',str(start),'--end',str(end),'--out',str(dest/(target+'.mp4'))]
sys.argv=[sys.argv[0],'--transport','rgba',*capture,'--width',str(w),'--height',str(h)]
args=render.cli()
out=render.Output(args)
log=io.StringIO()
try:
    with contextlib.redirect_stdout(log):render.run(args,out)
finally:
    out.close()
    (dest/(('Scout' if small else target)+'.log')).write_text(log.getvalue(),encoding='utf8')
    print(log.getvalue()[-620:])
records=[json.loads(l.split('FRAME ',1)[1]) for l in log.getvalue().splitlines() if 'FRAME ' in l]
if small:sys.exit(0)
assert [x['f'] for x in records]==list(range(start,end))
(dest/(target+' Checks.json')).write_text(json.dumps(records,indent=2),encoding='utf-8')
for r in inputs:assert sha(root/r['file'])==r['sha256']
(dest/(target+' Register.json')).write_text(json.dumps(dict(scope=f'{target}, silent raw f{start}-{end-1}',dimensions=[w,h],routes={k:rel(p) for k,p in routes.items()},inputs=inputs,outputs=[record(f) for f in [dest/(target+'.mp4'),dest/(target+' Checks.json')]]),indent=2),encoding='utf8')
print('Ready',dest/(target+'.mp4'))
