"""Director • three-way synchronization, repair and last assault"""
from pathlib import Path
import hashlib,json,sys
here=Path(__file__).resolve().parent
s=here.parents[1]/'Section 02'
folder=s/'Court'
one=s.parent/'Section 01'
film=s.parents[1]/'Full 01'
def load(file):return json.loads(file.read_text('utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for p,h in load(s/'Support check/Measurements.json')['sha256'].items():
    src=s.parents[2]/p if p.startswith('Three Earths/') else s/p
    if sha(src)!=h:raise ValueError(p)
for x in load(s/'New cast rest/Files.json'):
    if sha(s/x['file'])!=x['sha256']:raise ValueError(x)
sys.path.insert(0,str(film/'engine'))
import render
orig=render.LocalHandler.do_GET
def serve(self):
    url=self.local_path()
    if url.startswith(render.BASE):
        key=url[len(render.BASE):]
        if key=='engine/bridge.js':
            data=(film/'engine/bridge.js').read_text(encoding='utf-8-sig').replace('new Blob([raw])','raw.slice()').replace('if (!payload?.size)','if (!(payload?.size || payload?.byteLength))').replace('queue.length >= 4','queue.length >= 2').encode()
            self.response('text/javascript',len(data)); self.wfile.write(data); return
        if key=='anchor.json':
            data=(s/'Equipment.log').read_text('utf-8-sig').split('STATIC ANCHOR ')[1].splitlines()[0].encode()
            self.response('application/json',len(data)); self.wfile.write(data); return
        route={'curves.js':folder/'curves.js','main.js':here/'call.js','doom.js':here.parents[1]/'Minute/Arrival/doom.js','holo.js':folder/'holo.js','room.js':folder/'ground.js','fixed.js':one/'studioC.js','reed.js':one/'reed.js'}
        if key in route:
            code=route[key].read_text('utf-8-sig')
            if key=='main.js':
                code=code.replace("'./court.js'","'./room.js'").replace("opts.query.includes('room')",str(a.query=='proof=room').lower())
            if key=='fixed.js':
                code=code.replace(' return c\n}', ' c.opaque=back;return c\n}')
            data=code.encode()
            self.response('text/javascript',len(data));self.wfile.write(data);return
    orig(self)
render.LocalHandler.do_GET=serve
a=render.cli()

first,last=3750,4366
if any(not first<=n<last for n in a.numbers):raise ValueError('Section bounds')
for doc in ['Ground approval.json','Verify.json']:
    for x in load(folder/doc):
        if sha(s/x['file'])!=x['sha256']:raise ValueError(x['file'])
out=render.Output(a)
try:render.run(a,out)
finally:out.close()
