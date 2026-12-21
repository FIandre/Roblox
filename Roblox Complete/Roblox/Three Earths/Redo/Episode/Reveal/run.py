from pathlib import Path
import sys,subprocess,re,contextlib
from imageio_ffmpeg import get_ffmpeg_exe
p=Path(__file__).resolve().parent
root=p.parents[2]/'Full 01'
sys.path.insert(0,str(root/'engine'))
import render
old=render.LocalHandler.do_GET
def serve(self):
    url=self.local_path()
    if url.startswith(render.BASE):
        name=url[len(render.BASE):]
        if name=='engine/bridge.js':
            js=(root/name).read_text('utf-8-sig').replace('new Blob([raw])','raw.slice()').replace('!payload?.size','!(payload?.byteLength || payload?.size)').replace('queue.length >= 4','queue.length >= 2')
            data=js.encode()
            self.response('text/javascript',len(data))
            self.wfile.write(data)
            return
        if '/' not in name and name.endswith('.js'):
            file=(p.parents[1]/'Minute/Arrival/doom.js' if name=='doom.js' else p/name)
            if file.is_file():
                data=file.read_text(encoding='utf-8-sig').encode()
                self.response('text/javascript',len(data))
                self.wfile.write(data)
                return
    old(self)
render.LocalHandler.do_GET=serve
name=sys.argv[1]
lo,hi={'Fallen':(4410,4540),'Reveal':(4576,5100),'Army':(5160,5250)}[name]
raw=p/(name+'Engine.mp4')
movie=p/(name+'.mp4')
sys.argv=[sys.argv[0],'--start',str(lo),'--end',str(hi),'--transport','rgba','--width','1080','--height','1920','--query','part='+name,'--out',str(raw)]
a=render.cli();o=render.Output(a)
try:
    with (p/(name+'.log')).open('w',encoding='utf8') as log,contextlib.redirect_stdout(log):render.run(a,o)
finally:o.close()
ff=get_ffmpeg_exe()
subprocess.run([ff,'-nostdin','-v','error','-n','-i',raw,'-map','0:v:0','-c:v','copy','-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv','-movflags','+faststart','-an',movie],check=True)
probe=subprocess.run([ff,'-hide_banner','-i',movie,'-f','null','-'],capture_output=True,text=True,check=True).stderr
stream=next(x for x in probe.splitlines() if 'Video:' in x)
count=int(re.findall(r'frame=\s*(\d+)',probe)[-1])
assert all(k in stream for k in ['h264','1080x1920','tv, bt709,','30 fps']) and 'Audio:' not in probe and count==hi-lo,stream
print(str(movie),count,stream,flush=True)
