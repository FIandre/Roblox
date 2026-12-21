"""Copy the two Flashpoint 19 H.264 streams. Compare all access units and timestamps."""
from pathlib import Path
import sys,subprocess as sp,re,json,hashlib
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy.signal import correlate
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'Audio'))
from mix import R,N,Q,ff,O,D,read,sha
F=[ff,'-nostdin','-v','error','-xerror']
films={'Gojo vs Sukuna - Flashpoint 19.mp4':320,'Flashpoint 19 - Phone.mp4':320}
def packets(f):
    lines=sp.check_output([*F,'-i',f,'-map','0:v:0','-c','copy','-f','framehash','-hash','sha256','-']).decode().splitlines()
    timebase=next(l for l in lines if l.startswith('#tb'))
    dims=next(l for l in lines if l.startswith('#dimensions'))
    entries=[l for l in lines if l.startswith('0,')]
    return timebase,dims,entries
def rmsdb(x):return 10*np.log10(1e-16+np.mean(x*x))
def check_audio(f):
    stream=sp.check_output([*F,'-i',f,'-map','0:a:0','-f','f32le','-'])
    stereo=np.frombuffer(stream,'<f4').reshape(-1,2)
    assert N<=len(stereo)<N+1024
    mono=stereo[:N].mean(axis=1,dtype='f8')
    m=read(D/'mix.wav').mean(1)/Q
    corr=float(np.corrcoef(mono,m)[0,1])
    assert corr>.995
    levels=sp.run([ff,'-hide_banner','-nostdin','-nostats','-i',f,'-map','0:a:0','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],capture_output=True,check=True).stderr.decode(errors='replace')
    assert '48000 Hz, stereo' in levels and 'Duration: 00:01:29.00' in levels
    tail=levels.split('Summary:')[-1]
    lufs=float(re.search(r'I:\s*(-?[\d.]+) LUFS',tail)[1])
    dbtp=float(re.search(r'Peak:\s*(-?[\d.]+) dBFS',tail)[1])
    print(f.name, lufs,'LUFS',dbtp,'dBTP',flush=True)
    assert dbtp<=-1 and -15<=lufs<=-13
    lines={}
    for stem,lo,hi in [('Gojo',.2,4.12),('Narrator',5,12.12),('Narrator',72,78.9),('Gojo',84.4,86.6),
                       ('Fusion',36.35,37.3),('Contact',58,58.8),('Music',83.8,88.9)]:
        s=slice(round(lo*R),round(hi*R))
        ref=read(D/'Stems'/f'{stem}.wav')[s].mean(1)/Q
        if not np.any(ref):raise ValueError(stem)
        voice=mono[s]
        lag=int(np.argmax(correlate(voice,ref,mode='full',method='fft'))-len(ref)+1)
        assert abs(lag)<=1,(stem,lo,lag)
        residual=voice-ref
        lines[str(lo)]={'track':stem,'lag_samples':lag,'margin_over_remaining_mono_dB':round(float(rmsdb(ref)-rmsdb(residual)),2)}
    return {'loudness_LUFS':lufs,'true_peak_dBTP':dbtp,'sample_rate':R,'audio_samples_per_channel':N,'aac_padding':len(stereo)-N,
            'mix_correlation_mono':corr,'cues':lines}
def export(item):
    name,k=item
    src=O.parent/name
    final=P/name.replace('19','20')
    if 'check' not in sys.argv:
        tmp=P/'Build'/final.name
        sp.run([*F,'-y','-i',src,'-i',D/'mix.wav','-map','0:v:0','-map','1:a:0','-c:v','copy',
                '-video_track_timescale','12000','-c:a','aac','-b:a',f'{k}k','-ar','48000','-movflags','+faststart',
                '-metadata','title=Gojo vs Sukuna | Flashpoint 20','-metadata','comment=Music: Demi Lovato - I Will Survive (from The Angry Birds Movie)',
                '-metadata:s:a:0','language=eng',tmp],check=True)
    else:tmp=final
    a=packets(src);b=packets(tmp)
    assert a==b and len(a[2])==2322,(a[:2],b[:2],len(b[2]))
    proof=check_audio(tmp)
    data={'file':final.name,'source':name,'sha256':sha(tmp),'bytes':tmp.stat().st_size,'stream':a[1],'timebase':a[0],
        'identical_h264_packets_and_timestamps':len(a[2]),'audio':proof}
    if tmp!=final:tmp.replace(final)
    return data
if __name__=='__main__':
    assert sha(O.parent/'Flashpoint 19 - English.srt')==sha(P/'Flashpoint 20 - English.srt')
    with ThreadPoolExecutor(max_workers=2) as pool:
        report=list(pool.map(export,films.items()))
    (P/'Verification.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report[0]['audio'],indent=2))

