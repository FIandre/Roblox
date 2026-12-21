"""Make this revision from Flashpoint 08's verified stem print."""
from pathlib import Path
import numpy as np, subprocess
from scipy.signal import butter,sosfilt
R=48000
U=2**23
at=lambda t:round(t*R)
P=Path(__file__).resolve().parent
EIGHT=P.parents[1]/'Flashpoint 08/Audio'
take=next(P.glob('jjk-narrator-2026-12-18-20-32*.mp3'))
TAKE_HASH='6e7cd3feae3795526e7e09939468f26ddceb953b1aacaab3c7ee452aed6f1470'
def read_take(ff):
    raw=subprocess.check_output([ff,'-v','error','-i',take,'-ac','1','-ar','48000','-f','f32le','-'])
    v=np.frombuffer(raw,'<f').astype(float)
    assert len(v)==351086
    return v

def ease(u):return .5-.5*np.cos(np.pi*np.clip(u,0,1))
def env(t,levels):
    times,values=np.array(levels).T
    i=np.clip(np.searchsorted(times,t)-1,0,len(times)-2)
    return values[i]+(values[i+1]-values[i])*ease((t-times[i])/(times[i+1]-times[i]))
def db(v):return 10.**(v/20)
def unit(v):return v/np.sqrt(np.mean(v**2))
def bp(x,a,b):return sosfilt(butter(3,[a,b],fs=R,btype='bandpass',output='sos'),x,axis=0)
def phase(freq):return (2*np.pi/R)*np.cumsum(freq)
def centre(x):return np.stack([x,x],axis=1)
def mono(w):return w.mean(1)
def write(y,v):y[:]=np.rint(v*U).astype('i4')
def level(y,gain):y[:]=np.rint(y*gain[:,None]).astype('i4')
def win(a,b):
    i,j=at(a),at(b)
    return slice(i,j),np.arange(i,j)/R
def delayed(x,d):
    i=np.arange(len(x)); return np.interp(i-d*R,i,x,left=0.)
class Noise:
    def __init__(self,t,seed):
        self.t=t
        self.r=np.random.default_rng(seed)
    def band(self,l,h):return unit(bp(self.r.standard_normal(len(self.t)),l,h))
    def wide(self,l,h,spread):
        body=centre(self.band(l,h))
        side=np.stack([self.band(l,h),self.band(l,h)],axis=1)
        return unit(body+side*spread)

def speed09(i):
    # Identical to the new inner clock in Source/edit.js, applied to 08 stems.
    f=np.asarray(i)/2000
    def ramp(x,d,w):
        u=np.clip(np.minimum(x,d-x)/w,0,1)
        edge=w*(u**3-.5*u**4)
        return np.where(x<w,edge,np.where(x>d-w,d-w-edge,x-w/2))/(d-w)
    shift=np.where(f<662,ramp(f-621,41,4),np.where(f<=677,1,1-ramp(f-677,27,6)))
    return i+20000*shift
def recut(src,out,fx,conform):
    # Keep the actual fast shutter samples unchanged, move their position only.
    aa=conform(src,out,621*2000,662*2000,2000,speed09)
    bb=conform(src,out,677*2000,704*2000,2000,speed09)
    for k in fx:out[k][662*2000:677*2000]=src[k][672*2000:687*2000]
    return aa.tolist()+bb.tolist()

def pillar(out):
    # The low rolling pressure and breath are a new sound. Close, diffuse
    # reflections and a mild comb move the air as the lens meets the beam.
    w,t=win(23.8,26.62)
    n=Noise(t,7834)
    x=t-24
    env0=ease((x+.2)/.21)*ease((2.62-x)/.32)
    wet=ease((x+.05)/.135)*ease((2.46-x)/.16)
    thrust=ease(x/.039)*np.exp(-np.clip(x,0,None)*4.25)
    body=phase(65.41+62*np.exp(-np.clip(x,0,None)*21)+.49*np.sin(3.2*x))
    note=phase(65.41+.18*np.sin(2.3*x))
    pressure=.91*np.sin(body)+.44*np.sin(2*body+.28)+.21*np.sin(3*body)
    p=centre(pressure*db(-17.25)*thrust)
    growth=env(x,[(-.15,0),(.065,.78),(.78,.94),(1.055,1.0),(1.51,.7),(2.18,0)])
    chord=.86*np.sin(note)+.45*np.sin(note*2)+.27*np.sin(note*3)+.09*np.sin(note*4)
    p+=centre(db(-22.7)*growth*chord)
    # Wide/tall moving mist, no siren or laser oscillator. Slow, partly
    # decorrelated modulation limits the flanger to the lower wind bands.
    low=n.wide(48,124,.12)*.69 + n.wide(147,330,.32)*.47
    mid=n.wide(325,815,.64)*.28 + n.wide(740,1600,.72)*.136
    air=unit(low+mid)
    air*=centre(.98+.1*n.band(3,12))
    for c in (0,1):
        shifted=delayed(air[:,c],.00235+.00272*ease((x-.055)/1.22)+c*.00046)
        air[:,c]+=.47*shifted
    p+=unit(air)*centre(growth*db(-16.45))
    # White glare opens as a brief, soft downstroke. The wind recedes in
    # depth with the descending camera, while the score comes back into focus.
    open_=ease((x-.7)/.32)*np.exp(-np.maximum(x-1,0)*3.28)
    bell=np.sin(phase(49+24*np.exp(-np.maximum(x-1,0)*7.9)))
    p+=centre(open_*(db(-19.3)*bell))
    p+=n.wide(120,555,.31)*centre(open_*db(-25))
    p+=n.wide(720,2240,.72)*centre(env(x,[(-.18,0),(.2,1),(.5,.54),(.96,1),(1.53,.42),(2.13,0)])*db(-32.5))
    p=np.tanh(p*1.51)/1.51
    room=np.zeros_like(p)
    for j,lag in enumerate([.049,.085,.128,.161,.237,.291,.38,.452]):
        for c in (0,1):
            room[:,c]+=delayed(p[:,(c+j)%2],lag+.0069*c*(-1)**j)*.19*np.exp(-5*lag)
    old=out['Ritual'][w]/U
    write(out['Ritual'][w],old*centre(1-wet)+p*centre(env0))
    old=out['Reflections'][w]/U
    write(out['Reflections'][w],old*centre(1-wet)+room*centre(env0))

def blast(out):
    # Bridge both timbres. Let the Purple pressure run under the first
    # tumbling concrete, and hear a low version of the collapse approaching.
    w,t=win(62.58,66.32)
    n=Noise(t,6481)
    x=t-64.
    # Ease back on the original hard switchover without moving the contact.
    level(out['Ritual'][w],db(env(x,[(-1.42,0),(-.94,-1.7),(-.53,-4.4),(-.18,-6.6),(0,-7),(.17,-1.8),(.91,0)])))
    level(out['Contact'][w],db(env(x,[(-.9,0),(-.03,-5),(.18,-4.1),(.8,-3.45),(1.18,-4.75),(1.36,0)])))
    level(out['Reflections'][w],db(env(x,[(-1.32,0),(-.53,-3.15),(.3,-1.25),(1.4,0)])))
    # Broadband moving air. The source bridges all the way from the near
    # camera through the first debris roll-off around 65.25.
    blast=n.wide(31,92,.14)*.64+n.wide(89,232,.27)*.58+n.wide(220,580,.44)*.49
    blast+=n.wide(525,1340,.44)*.33+n.wide(1220,3650,.7)*.211+n.wide(3350,6330,.9)*.08
    blast*=centre(.98+.093*n.band(3,15)+.044*n.band(32,70))
    blast=unit(np.tanh(blast*1.23))
    g=env(x,[(-1.34,0),(-.83,.3),(-.48,.62),(-.21,.87),(-.012,1),(.26,.82),(.94,.61),(1.32,.79),(1.69,.39),(2.27,0)])
    bed=blast*centre(g*db(-17.35))
    # Let the high partials and nearby texture of the spell ring through
    # the wide angle. Several offset reflections keep a diffuse image.
    src=out['Ritual'][w]/U
    tail=np.zeros_like(bed)
    src=bp(src,116,3400)*centre(ease((-x-.01)/.09))
    for j,d in enumerate([.207,.343,.489,.61,.777,.923]):
        for c in (0,1):
            tail[:,c]+=delayed(src[:,c],d+(-1)**j*.003*c)*(1.-.46*d)
    tail=unit(tail)*centre(env(x,[(-.91,0),(-.15,.83),(.18,1),(.67,.44),(.92,0)])*db(-28.6))
    write(out['Reflections'][w],out['Reflections'][w]/U+tail)
    # The lower structure strains before visible contact, then fractures.
    spine=np.sin(phase(48.95+2*np.sin(4*x)+4*ease((x+.73)/.7)))
    c=centre(spine*db(-26.7)*env(x,[(-.975,0),(-.29,.69),(-.034,1),(.3,.55),(1.44,0)]))
    rubble=n.wide(89,434,.3)+n.wide(416,1920,.44)*.53
    rubble*=centre(.94+.34*n.band(5,21))
    c+=unit(rubble)*centre(env(x,[(-.715,0),(-.391,.37),(-.22,.61),(.04,1),(.68,.46),(1.15,.44),(1.3,.61),(1.81,0)])*db(-23.7))
    write(out['Ritual'][w],out['Ritual'][w]/U+c)
    write(out['Air'][w],out['Air'][w]/U+bed)

voice_gain=[(0,9.35),(.62,9.3),(1.12,11.36),(1.46,10.5),(1.76,9.1),(1.94,9.15),(2.29,10.78),(2.81,10.33),(3.07,10.47),(3.34,13.3),(3.58,10.9),(3.86,9.37),(4.13,10.15),(4.43,10.9),(4.88,10.21),(5.43,9.9),(6.14,10.46),(6.54,11.2),(6.81,11),(7.315,9.28)]
music_gain=[(77.65,0),(78.096,-10.1),(78.97,-10.69),(79.78,-9.57),(80.49,-9.74),(81.32,-12.3),(81.84,-9.78),(82.7,-9.19),(83.35,-9.43),(84.28,-10.88),(84.69,-11.21),(85.735,0)]
fx_gain=[(77.65,0),(78.07,-8.64),(78.54,-6.07),(79.01,-7.72),(79.63,-6.24),(80.24,-7.36),(81.31,-8.18),(82.4,-5.39),(83.04,-8.54),(84.62,-6.65),(85.49,0)]
def repeat(out,ff,fx):
    line=read_take(ff)
    w,t=win(77.65,85.74)
    y=out['Narrator'][at(78):at(78)+len(line)]
    assert not y.any()
    voice=centre(line*db(env(np.arange(len(line))/R,voice_gain)))
    write(y,voice)
    level(out['Music'][w],db(env(t,music_gain)))
    for k in fx:
        level(out[k][w],db(env(t,fx_gain)))
    return dict(source=take.name,sha256=TAKE_HASH,sample_in=at(78),samples=len(line),end_s=78+len(line)/R,
                speech=[78.10,81.56,81.82,84.90],voice_gain_db=voice_gain,music_duck_db=music_gain,effects_duck_db=fx_gain)

