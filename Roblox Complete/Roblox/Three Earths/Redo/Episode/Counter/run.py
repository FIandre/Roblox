from pathlib import Path
import sys
p=Path(__file__).resolve().parent
root=p.parents[2]/'Full 01'
sys.path.insert(0,str(root/'engine'))
import render
old=render.LocalHandler.do_GET
def serve(self):
    url=self.local_path()
    if url.startswith(render.BASE):
        name=url[len(render.BASE):]
        if name == 'engine/bridge.js':
            data=(root/name).read_text(encoding='utf8').replace('new Blob([raw])','raw.slice()').replace('if (!payload?.size)','if (!(payload?.size || payload?.byteLength))').replace('queue.length >= 4','queue.length >= 2').encode()
            self.response('text/javascript',len(data))
            self.wfile.write(data)
            return
        if name == 'doom.js':
            data=(p.parents[1]/'Minute/Arrival/doom.js').read_bytes()
            self.response('text/javascript',len(data))
            self.wfile.write(data)
            return
        if '/' not in name and name.endswith('.js') and (p/name).is_file():
            data=(p/name).read_text(encoding='utf-8-sig').encode()
            self.response('text/javascript',len(data))
            self.wfile.write(data)
            return
    old(self)
render.LocalHandler.do_GET=serve
args=render.cli()
o=render.Output(args)
try:render.run(args,o)
finally:o.close()
