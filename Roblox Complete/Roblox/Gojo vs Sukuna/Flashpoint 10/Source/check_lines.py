"""Measure all four lines against the final master and phone decodes."""
from release import *
from scipy.io import wavfile
from scipy.signal import correlate
def mono(p):
    return wavfile.read(p)[1].mean(1)/2147483648.
mix=mono(AUDIO)
voice=mono(AUDIO.parent/'Stems/Gojo.wav')
assert len(mix)==4464000 and not voice[:9600].any() and not voice[4444800:].any()
narration=mono(AUDIO.parent/'Stems/Narrator.wav')
assert not narration[:5*48000].any() and not narration[13*48000:78*48000].any() and not narration[86*48000:].any()
report={}
for film in (OUT,ROOT/'Flashpoint 10 - Phone.mp4'):
    raw=sp.check_output([*FF,'-v','error','-i',film,'-vn','-ac','2','-ar','48000','-f','f32le','-'])
    data=np.frombuffer(raw,np.float32).reshape(-1,2).mean(1)[:len(mix)]
    report[film.name]={}
    for name,lo,hi in [('Opening',0,5),('Narrator',5,13),('Narrator return',78,86),('Closing',90,92.6)]:
        t=slice(round(lo*48000),round(hi*48000))
        target=(narration if name.startswith('Narrator') else voice)[t]
        alone=data[t]-mix[t]+target
        offset=int(np.argmax(correlate(alone,target,method='fft'))-len(target)+1)
        corr=np.corrcoef(alone,target)[0,1]
        assert offset==0 and corr>.99,(name,corr,offset)
        report[film.name][name]=dict(lag_samples=offset,correlation=corr)
print(report)
(ROOT/'Build'/'Lines.json').write_text(json.dumps(report,indent=2))

