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
        if name in ('doom.js','curves.js'):
            src=p.parents[1]/('Minute/Arrival/doom.js' if name=='doom.js' else 'Section 02/Court/curves.js')
            data=src.read_bytes()
            self.response('text/javascript',len(data));self.wfile.write(data);return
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
