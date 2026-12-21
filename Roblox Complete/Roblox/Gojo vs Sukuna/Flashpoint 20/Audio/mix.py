"""Flashpoint 20. Swap one song using the 19 stems at their recorded levels."""
from pathlib import Path
import hashlib,json,subprocess as sp,shutil,wave,csv
import imageio_ffmpeg
import numpy as np
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d,uniform_filter1d
D=Path(__file__).resolve().parent
O=D.parents[1]/'Flashpoint 19'/'Audio'
R=48000
N=89*R
Q=2**23
OFF=6373229 # 270 beats, measured from drum transients in the supplied track
JOIN=(83.846,84.014)
SONG=D/'Demi Lovato - I Will Survive (from The Angry Birds Movie).mp3'
ff=imageio_ffmpeg.get_ffmpeg_exe()
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):
    rate,x=wavfile.read(p)
    assert rate==R and x.dtype==np.int32 and x.shape==(N,2)
    return x//256
def save(p,x):
    assert np.max(abs(x))<Q and x.dtype==np.int32
    with wave.open(str(p),'wb') as f:
        f.setparams((2,3,R,0,'NONE','not compressed'))
        f.writeframes(x.astype('<i4').view('u1').reshape(-1,4)[:,:3].tobytes())
def ix(t):return round(t*R)
def ease(n):
    return .5-.5*np.cos(np.linspace(0,np.pi,n))
def env(keys):
    z=np.empty(N)
    for (a,b),(c,d) in zip(keys,keys[1:]):
        z[ix(a):ix(c)]=b+(d-b)*ease(ix(c)-ix(a))
    return z
# Mixer points in seconds and dB. The low piano and wide channels carry through the opening.
faders=[(0,-10),(.16,-11.6),(3.45,-11.6),(4.08,-6.1),(4.73,-7.5),(5.13,-14.9),(11.83,-14.9),
 (12.65,-9.8),(15.6,-9.8),(18.1,-11.5),(19.68,-9.8),(21.48,-9.7),(22.15,-10.7),
 (25.8,-10.5),(26.22,-12.8),(27.35,-10.3),(33.67,-10.3),(34.16,-12.3),(36.33,-12.1),
 (36.52,-14.2),(37.21,-10.4),(39.57,-10.8),(39.98,-13.3),(40.55,-10.2),
 (48,-10.2),(51.89,-9.4),(53.75,-9.3),(55.35,-9.8),(57.72,-10.5),(58,-14.1),(59.45,-12.8),
 (60.36,-10.65),(61.27,-11.1),(62.92,-10.6),(63.4,-13.1),(64.22,-11.4),(65.35,-9.3),
 (67.5,-8.6),(69.05,-8.7),(71.51,-9.3),(71.985,-18.3),(78.73,-18.3),(79.46,-8.75),
 (82.91,-8.75),(83.76,-10.5),(84.35,-16.3),(86.17,-16.3),(86.66,-7.9),(89,-7.9)]
def build():
    src=json.loads((O/'Sources.json').read_text(encoding='utf-8-sig'))
    assert sha(O/'mix.wav')==src['mix_sha256']
    previous=read(O/'mix.wav')
    base=np.zeros_like(previous)
    stems={}
    for k,h in src['stems_sha256'].items():
        p=O/'Stems'/f'{k}.wav'
        assert sha(p)==h
        if k=='Music':
            old=read(p)
            continue
        f=D/'Stems'/p.name
        if not f.exists():shutil.copyfile(p,f)
        assert sha(f)==h
        stems[k]=h
        base+=read(f)
    assert np.array_equal(base+old,previous)
    assert not base[ix(88.6):].any()
    cmd=[ff,'-nostdin','-v','error','-i',SONG,'-map','0:a:0','-t','223','-ac','2','-ar',str(R),'-f','f32le','-']
    orig=np.frombuffer(sp.check_output(cmd),'<f4').reshape(-1,2)
    a,b=map(ix,JOIN)
    song=orig[:N].astype('f8')
    # Constant-sum, phase-matched overlap. Use the drum break to clear the last line.
    u=ease(b-a)[:,None]
    song[a:b]+=u*(orig[a+OFF:b+OFF]-song[a:b])
    song[b:]=orig[b+OFF:N+OFF]
    # Keep stereo width while easing down the competing centered sung verse during narration.
    mid=env([(0,0),(4.87,0),(5.32,-5.4),(11.91,-5.4),(12.6,0),(89,0)])
    n=ix(12.61)
    song[:n]+=(10**(mid[:n,None]/20)-1)*song[:n].mean(1,keepdims=True)
    gain=10**(env(faders)/20)
    gain[ix(60.96):ix(61)]*=ease(ix(.04))[::-1]
    gain[ix(61):ix(61.2)]=0
    gain[ix(61.2):ix(61.245)]*=ease(ix(.045))
    gain[ix(88.6):]*=ease(ix(.4))[::-1]
    song*=gain[:,None]
    # If a drum and a hit overlap, borrow headroom from the song only.
    # Conservative forward and backward guard around individual peaks.
    bed=base/Q
    limit=max(10**(-1.55/20),abs(bed).max()+.0001)
    cut=np.clip(((limit-np.sign(song)*bed)/np.maximum(1e-7,abs(song))).min(axis=1),0,1)
    cut=uniform_filter1d(1-maximum_filter1d(1-cut,ix(.061)),ix(.051))
    song*=cut[:,None]
    music=np.rint(song*Q).astype(np.int32)
    out=music+base
    assert not music[ix(61):ix(61.2)].any() and not out[-1].any()
    save(D/'Stems/Music.wav',music)
    stems['Music']=sha(D/'Stems/Music.wav')
    save(D/'mix.wav',out)
    assert np.array_equal(read(D/'mix.wav'),read(D/'Stems/Music.wav')+base)
    print('peak dBFS',20*np.log10(abs(out).max()/Q),'FX peak',20*np.log10(abs(bed).max()),'max song trim',20*np.log10(cut.min()),'secs trimmed',np.sum(cut<.99)/R)
    # Comparison at the same gain, prior then current for each excerpt.
    compare=[]
    pairs=[(4.7,13.8),(36.15,41.15),(57.4,62.4),(82.95,89)]
    for i,j in pairs:
        for track in (previous,out):
            seg=track[ix(i):ix(j)].copy()
            w=ease(ix(.02))[:,None]
            seg[:len(w)]=np.rint(seg[:len(w)]*w)
            seg[-len(w):]=np.rint(seg[-len(w):]*w[::-1])
            compare.append(seg)
    save(D/'Compare 19 then 20.wav',np.concatenate(compare))
    meta=dict(source=str(O/'Sources.json'),source_mix_sha256=src['mix_sha256'],music=SONG.name,music_sha256=sha(SONG),
        mix_sha256=sha(D/'mix.wav'),stems_sha256=stems,sample_rate=R,samples=N,channels=2,join=JOIN,offset_samples=OFF,
        music_mute=[ix(61),ix(61.2)],music_only_tail=[ix(88.6),N],gain_db=faders,comparison=pairs)
    (D/'Sources.json').write_text(json.dumps(meta,indent=2))
    with (O/'Cues.csv').open(encoding='utf-8-sig') as f:
        header,*rows=csv.reader(f)
    rows=rows[:-1]
    for s,label in [(0,'Demi Lovato · I Will Survive, piano opening'),(JOIN[0],'Match the drums into the outro'),(JOIN[1],'Outro alone under the closing line'),(86.66,'Let the whispered hook answer Gojo'),(88.6,'Music fades through final black')]:
        rows.append([round(s*24 if s<58 else 1392+(s-58)*30,4),ix(s),s,label])
    with (D/'Cues.csv').open('w',encoding='utf8',newline='') as f:
        csv.writer(f).writerows([header]+sorted(rows,key=lambda r:int(r[1])))
if __name__=='__main__':build()

