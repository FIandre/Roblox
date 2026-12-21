"""Render a reversible 48 kHz floating-point stereo music transition. Requires FFmpeg."""
import argparse, array, math, os, shutil, subprocess, sys
from pathlib import Path
R=48000

def crossfade(a,b,frames):
    """Stereo float arrays to stereo. Last N of A overlaps the first N of B."""
    n=frames*2
    if frames<2 or n>min(len(a),len(b)) or len(a)%2 or len(b)%2:
        raise ValueError('Insufficient stereo audio for overlap')
    tail=a[-n:]
    c=a[:-n]
    for i in range(frames):
        u=i/frames
        theta=math.pi/2*u*u*(3-2*u)
        x,y=math.cos(theta),math.sin(theta)
        for ch in (0,1):
            idx=2*i+ch
            c.append(tail[idx]*x+b[idx]*y)
    c.extend(b[n:])
    return c

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for field in ('outgoing','incoming','destination'):p.add_argument(field,type=Path)
    p.add_argument('--center',type=float,required=True,help='Timeline seconds at equal relative faders')
    p.add_argument('--width',type=float,required=True,help='Full duration of crossfade in seconds')
    p.add_argument('--cue',type=float,required=True,help='Incoming source time at fade center, in seconds')
    p.add_argument('--out-gain',type=float,default=1.,help='Linear level on outgoing music')
    p.add_argument('--in-gain',type=float,default=1.,help='Linear level on incoming music')
    p.add_argument('--ffmpeg',default=os.environ.get('FFMPEG') or shutil.which('ffmpeg'))
    a=p.parse_args()
    if not a.ffmpeg:
        local=Path('Campus Animation/_Work/voice_clone/bin/ffmpeg.exe')
        if not local.is_file():p.error('Supply --ffmpeg or set FFMPEG.')
        a.ffmpeg=str(local.resolve())
    if a.destination.suffix.lower()!='.wav' or a.destination.exists():p.error('Choose a new WAV filename')
    mid=round(a.center*R)
    half=round(a.width*R/2)
    start=round(a.cue*R)-half
    if half<1 or mid<half or start<0 or min(a.in_gain,a.out_gain)<0:
        p.error('Use nonnegative gains and allow at least half a fade of audio before both markers')
    cmd=[a.ffmpeg,'-nostdin','-v','error','-xerror']
    def decode(path,gain,trim):
        x=array.array('f',subprocess.check_output(cmd+['-i',str(path),'-map','0:a:0','-vn','-af',
            f'aresample={R},aformat=channel_layouts=stereo,atrim={trim},volume={gain:.10g}',
            '-f','f32le','-']))
        if sys.byteorder!='little':x.byteswap()
        return x
    left=decode(a.outgoing,a.out_gain,f'end_sample={mid+half}')
    right=decode(a.incoming,a.in_gain,f'start_sample={start}')
    if len(left)!=2*(mid+half) or len(right)<4*half:p.error('Source ends inside the fade')
    y=crossfade(left,right,half*2)
    peak=max(abs(min(y)),abs(max(y)))
    if sys.byteorder!='little':y.byteswap()
    subprocess.run(cmd+['-n','-f','f32le','-ar',str(R),'-ac','2','-i','-','-c:a','pcm_f32le',str(a.destination)],input=y.tobytes(),check=True)
    print(f'{len(y)//2} stereo pairs. Fade samples {mid-half} to {mid+half} exclusive. Peak {peak:.4f} linear.')
    if peak>1:print('Floating-point peak exceeds full scale. Reduce levels before delivery.')
if __name__=='__main__':main()
