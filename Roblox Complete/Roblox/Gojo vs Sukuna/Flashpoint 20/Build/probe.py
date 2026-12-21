from pathlib import Path
import numpy as np, subprocess as sp, imageio_ffmpeg as ff
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,find_peaks,correlate
P=Path(__file__).resolve().parents[1]
Q=P.parent/'Flashpoint 19'/'Audio'
song=Path('C:/Users/janss/Downloads/Demi Lovato - I Will Survive (from The Angry Birds Movie).mp3')
R=48000
def get(p):
 return wavfile.read(p)[1]/2**31
def meter(x):
 return np.maximum(-99,10*np.log10(1e-14+(x**2).mean(axis=(1,2))))
a=np.frombuffer(sp.check_output([ff.get_ffmpeg_exe(),'-v','error','-i',song,'-map','0:a','-ar',str(R),'-ac','2','-f','f32le','-']),'<f4').reshape(-1,2)
b=get(Q/'mix.wav')
m=get(Q/'Stems'/'Music.wav')
v=get(Q/'Stems'/'Gojo.wav')+get(Q/'Stems'/'Narrator.wav')
def table(x):return meter(x[:89*R].reshape(89,-1,2))
print('t   orig  music  voice   fx  new   newMid  newSide')
for i,row in enumerate(np.stack([table(x) for x in [b,m,v,b-m-v,a,a.mean(1),np.diff(a,axis=1)/2]],1)):
 print(i,' '.join('%4d'%round(k) for k in row))
x=sosfilt(butter(3,95,fs=R,output='sos'),a.mean(1))
p=np.mean(x[:R*245].reshape(-1,240)**2,axis=1)
for u,w in [(17,34),(34,52),(52,70),(70,88),(88,102),(160,190),(190,222)]:
 t=u*200
 peaks=find_peaks(p[t:200*w],distance=68,prominence=.025)[0]+t
 print('peaks',np.round(peaks/200,3))
 z=correlate(p[t:200*w],p[t:200*w]);z=z[len(z)//2:]
 print('beat',np.argmax(z[75:115])+75)
for i in range(20,85,8):
 f=a[R*i:R*(i+3)].mean(1)
 g=a[R*(i+2):R*(i+19)].mean(1)
 r=correlate(g,f,'valid',method='fft')/np.dot(f,f)
 peaks=find_peaks(r,distance=R*.3)[0];ix=peaks[np.argsort(-r[peaks])[:5]]
 print(i,[(round(2+k/R,5),round(float(r[k]),2)) for k in ix])
