"""Render the absolute 2760..3359 Strike interval. Only the Redo Arrival performer."""
from pathlib import Path
import sys
p=Path(__file__).resolve().parent
root=p.parents[2]/'Full 01'
arrival=p.parents[1]/'Minute/Arrival'
sys.path.insert(0,str(root/'engine'))
import render
old=render.LocalHandler.do_GET
def serve(self):
    url=self.local_path()
    if url.startswith(render.BASE):
        name=url[len(render.BASE):]
        if name=='engine/bridge.js':
            # Retain a private RGBA snapshot until POST. Avoid Chromium's blob quota.
            data=(root/name).read_text(encoding='utf-8-sig').replace('new Blob([raw])','raw.slice()').replace('!payload?.size','!(payload?.byteLength || payload?.size)').replace('queue.length >= 4','queue.length >= 2').encode()
            self.response('text/javascript',len(data))
            self.wfile.write(data)
            return
        source={'main.js':p/'main.js','doom.js':arrival/'doom.js','strike.js':p/'strike.js','library.js':root/'library.js','resources.js':root/'resources.js'}.get(name)
        if source:
            data=source.read_text(encoding='utf-8-sig')
            if name=='library.js':data=data[:data.index('export const castPath')]+data[data.index('src.sand'):]
            if name=='resources.js':data=data[:data.index('export async function acquire')].replace(',getCast','')
            data=data.encode()
            self.response('text/javascript',len(data))
            self.wfile.write(data)
            return
    if 'cast/' in url.lower() or 'Campus Animation' in url:return self.send_error(404)
    old(self)
render.LocalHandler.do_GET=serve
if len(sys.argv)==1:sys.argv+=['--start','2760','--end','3360','--out',str(p/'Strike.mp4'),'--transport','rgba']
args=render.cli()
if not all(2760<=f<=3359 for f in args.numbers):raise ValueError('Outside assigned range')
o=render.Output(args)
try:render.run(args,o)
finally:o.close()
