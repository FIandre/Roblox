"""Check the actual handoff picture on the absolute episode clock. No files written."""
from pathlib import Path
import av, hashlib, numpy as np, sys
here=Path(__file__).resolve().parent
path=here/'Strike.mp4'
if len(sys.argv)>1:path=here/sys.argv[1]
with av.open(str(path)) as mux:
    assert len(mux.streams)==len(mux.streams.video)==1
    v=mux.streams.video[0];cc=v.codec_context
    assert (cc.name,cc.width,cc.height,cc.format.name)==('h264',1080,1920,'yuv420p')
    assert (cc.colorspace,cc.color_range)==(1,1)
    assert v.frames==600 and v.average_rate==30 and v.duration*v.time_base==20 and v.start_time==0
    print('Raw silent',v.frames,v.average_rate,v.time_base,'matrix,range,primaries,trc',cc.colorspace,cc.color_range,cc.color_primaries,cc.color_trc)
    last=None;previous=None;contacts=[]
    count=0;blank=[];holds=[];cuts=[];diff=[]
    for packet in mux.demux(v):
        if packet.size:
            assert last is None or packet.dts>last
            last=packet.dts
            assert packet.duration*v.time_base*30==1
        for pic in packet.decode():
            assert pic.pts*pic.time_base*30==count
            n=count+2760;count+=1
            plane=pic.planes[0]
            y=np.frombuffer(plane,np.uint8).reshape(-1,plane.line_size)[:1920:8,:1080:8].astype(np.int16)
            if y.std()<1 or y.max()<28:blank.append(n)
            if previous is not None:
                d=float(np.abs(y-previous).mean())
                diff.append((round(d,2),n))
                if d==0:holds.append(n)
            previous=y
            if n in {2760,2780,2827,2851,2954,2980,3103,3120,3246,3268,3288,3305,3321,3359}:
                contacts.append((n,*np.round(np.percentile(y,[2,50,98]),1).tolist()))
    assert count==600
    print('Decoded',count,'blank',blank,'identical',holds,'largest changes',sorted(diff,reverse=True)[:12])
    print('Contact luma p02/50/98',contacts)
    print('SHA256',hashlib.sha256(path.read_bytes()).hexdigest())
    assert not blank
