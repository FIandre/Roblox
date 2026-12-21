"""Both space returns use the opening's real V12 camera, textures, backdrop and placement."""
from pathlib import Path
import sys,subprocess as sp,json,math
here=Path(__file__).resolve().parent
opening=here.parents[2]/'Opening 01'
sys.path.insert(0,str(opening))
from LayoutV12 import Staged,ff,np
from PIL import Image,ImageDraw,ImageFilter,ImageChops
def read(file):return json.loads(file.read_bytes())
base=read(opening/'V12/Camera.json')[-1]
ref=read(opening/'V11/Camera.json')[-1]
disks=np.array(base[0]);center=disks[:,:2].mean(0)
def ease(a,b,t):
    t=max(0,min(1,(t-a)/(b-a)))
    return t*t*(3-2*t)
def frame(f):
    reverse=f>=5100
    if reverse:
        opening=ease(5117,5165,f)
        factor=1.32-.493*opening
        radius=1-.13*(1-opening)
        wire=.86-.42*opening
        strength=.08+.85*opening
        spin=.095+(f-5100)*.0009
    else:
        opening=ease(4366,4416,f)
        factor=1+.32*opening
        radius=1-.13*opening
        wire=.08*(1-opening)
        strength=1-.92*opening
        spin=(f-4356)*.00169
    q=disks.copy()
    q[:,:2]=center+(disks[:,:2]-center)*factor
    q[:,2]*=radius
    if (q[:,0]-q[:,2]).min()<4 or (q[:,0]+q[:,2]).max()>=1076:raise ValueError(q)
    cam=list(base)
    cam[0]=q.tolist();cam[3]=wire;cam[4]+=spin
    px=sc.draw(*cam,reference=ref,strength=strength).copy()
    if f<4372: px=np.rint(px+(255.-px)*.77*ease(4372,4365,f)).astype("uint8")
    if reverse:
        buf=Image.new('RGB',(1080,1920));draw=ImageDraw.Draw(buf)
        # Direction indicators belong to the projection. Fade to an instant of rest before reversal.
        inward=f>=5117
        alpha=ease(5117,5122,f) if inward else 1-ease(5102,5113,f)
        for x,y,r in q:
            v=np.array((x,y))-center
            dist=np.linalg.norm(v);v/=dist
            a=center+v*26;b=center+v*(dist-r-24)
            if inward:a,b=b,a
            d=b-a
            b0=b-.2*d*(1-alpha)
            tone=(70,255,153) if inward else (104,214,255)
            draw.line([tuple(a),tuple(b0)],tone,5)
            tangent=(b0-a)/np.linalg.norm(b0-a)
            n=np.array([-tangent[1],tangent[0]])
            draw.line([tuple(b0-21*tangent+n*13),tuple(b0),tuple(b0-21*tangent-n*13)],tone,6,joint="curve")
        buf=ImageChops.add(buf,buf.filter(ImageFilter.GaussianBlur(6)))
        px=np.clip(px+np.asarray(buf)*alpha,0,255).astype("uint8")
    return px
sc=Staged()
for a,b,file in [(4366,4410,'Release'),(5100,5160,'Reverse')]:
    cmd=[ff,'-loglevel','error','-n','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:in_range=full:out_range=limited,format=yuv420p','-an','-c:v','libx264','-threads','4','-preset','veryfast','-crf','10','-color_range','tv','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',str(here/(file+'.mp4'))]
    with sp.Popen(cmd,stdin=sp.PIPE) as out:
        for f in range(a,b):
            px=frame(f)
            out.stdin.write(px.tobytes())
        out.stdin.close()
        if out.wait():raise RuntimeError(file)
    print(file,b-a,flush=True)
