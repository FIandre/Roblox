"""Verify delivered WAV or pass a finished movie to check its audio against the current print."""
from pathlib import Path
import os,re,json,sys,tempfile,hashlib,subprocess
import imageio_ffmpeg as ff
import numpy as np
from scipy.io import wavfile
from scipy.signal import correlate
import pass09 as rev
P=Path(__file__).resolve().parent
F=ff.get_ffmpeg_exe()
R=48000
N=93*R
BRIDGE=68*R
START=64*R
D=67*R
T=D+9600
STAR=round(67.6*R)
END=N-19200
S=json.loads((P/'Sources.json').read_text(encoding='utf8'))
def checksum(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pcm(p):
    sr,data=wavfile.read(p)
    assert sr==R and data.dtype==np.int32 and np.max(abs(data%256))==0
    return data//256
def call(a):
    return subprocess.run([F,'-nostdin','-hide_banner',*map(str,a)],capture_output=True,check=True)
def loudness(p):
    raw=call(['-i',p,'-vn','-af','ebur128=peak=true:framelog=verbose','-f','null','-']).stderr.split(b'Summary:')[-1]
    return {'lufs':float(re.search(rb'I:\s*([-\d.]+)',raw)[1]),'dBTP':float(re.search(rb'Peak:\s*([-\d.]+)',raw)[1]),'lra':float(re.search(rb'LRA:\s*([-\d.]+)',raw)[1])}
def db(x):return round(float(10*np.log10(np.mean(x**2)+1e-18)),3)
def corr(a,b):return float(np.mean(a*b)/np.sqrt(np.mean(a*a)*np.mean(b*b)))
def lag(a,b):
    y=correlate(a,b,mode='full',method='fft')
    return int(np.argmax(y)-(len(b)-1))
def decode(p,f='anull'):
    return np.frombuffer(call(['-v','error','-i',p,'-vn','-af',f,'-ar',48000,'-ac',2,'-f','f32le','-']).stdout,'<f4').reshape(-1,2)
def white_test(a,ref):
    before=db(a[D-9600:D]);after=db(a[T:T+9600]);active=db(a[D:T])
    hz=np.fft.rfftfreq(T-D,1/R)
    power=np.abs(np.fft.rfft(a[D:T].mean(axis=1)))**2
    ring=float(hz[np.argmax(power)])
    delay=lag(a[T:T+R].mean(1),ref[T:T+R].mean(1))
    assert -44<active<-34 and min(before,after)>active+12 and 2640<ring<2800
    assert delay==0
    return dict(frames=[1626,1632],sample_range=[D,T],samples=T-D,before_rms_db=before,white_rms_db=active,after_rms_db=after,ring_hz=ring,post_white_lag=delay)
def narration_check(sample,voice):
    voice=voice.astype('f')
    bed=sample-voice
    margins=[]
    for a,b in [(78.1,79.2),(79.2,80),(80,80.9),(80.9,81.5),(81.82,82.54),(82.55,83.2),(83.22,84),(84,84.67)]:
        w=slice(round(a*R),round(b*R))
        margins.append(round(db(voice[w])-db(bed[w]),2))
    new=rev.read_take(F)
    start=R*78
    duration=len(new)
    delta=lag(sample[start:start+duration],new)
    assert min(margins)>4 and delta==0,(margins,delta)
    return dict(mono_over_bed_db=margins,source_lag_samples=delta,start_sample=start,samples=duration)
def codec(p,mix):
    packets=call(['-v','error','-i',p,'-map','0:a:0','-c:a','copy','-f','framecrc','-']).stdout.decode().splitlines()
    assert '#tb 0: 1/48000' in packets
    spans=[tuple(map(int,line.split(',')[2:4])) for line in packets if line.startswith('0,')]
    assert all(a[0]+a[1]==b[0] for a,b in zip(spans,spans[1:]))
    presented=sum(spans[-1])
    assert presented==N, (presented,N)
    raw=decode(p)
    assert N<=len(raw)<N+1024
    cod=raw[:presented]
    n=min(len(cod),len(mix))
    corrs=[]; lags=[]
    for i in range(0,N,10*R):
        a=cod[i:i+10*R];b=mix[i:i+len(a)];a=a[:len(b)]
        lags.append(lag(a.mean(axis=1),b.mean(axis=1)))
        corrs.append(corr(a,b))
    result=dict(meter=loudness(p),decoded_frames=len(cod),duration_error_samples=len(cod)-N,correlation=corr(cod[:n],mix[:n]),min_corr_10s=min(corrs),mono_change_db=db(cod.mean(axis=1))-db(cod),lags_10s=lags)
    result['white']=white_test(cod,mix)
    # Two-rate frame clock, with 250 ms of handles on each side. Test both
    # sides of the 24 -> 30 fps change and each of the revised camera beats.
    result['sync_09_lag_samples']={}
    for f in [291,360,456,504,528,576,600,613,621,644,662,667,677,704,840,1104,1392,1512,1527,1536,1560,1626,1632,1866,1956,2071,2076,2106,2148,2163,2166]:
        centre=f*2000 if f<1536 else START+(f-1536)*1600
        win=slice(centre-R//4,centre+R//4)
        result['sync_09_lag_samples'][f]=lag(cod[win].mean(1),mix[win].mean(1))
    assert not any(result['sync_09_lag_samples'].values()),result['sync_09_lag_samples']
    result.update(raw_decoded_samples=len(raw),aac_padding_samples=len(raw)-presented,presented_samples=presented)
    result['old_cut_68s_db_rms']=db(cod[BRIDGE:BRIDGE+19200])
    result['final_black_db_rms']=db(cod[END:])
    result['final_black_music_corr']=corr(cod[END+1024:],mix[END+1024:])
    result['coda_lag_samples']=lag(cod[START:START+R].mean(1),mix[START:START+R].mean(1))
    assert result['final_black_db_rms']>-40 and result['final_black_music_corr']>.98
    assert result['duration_error_samples']==0 and result['correlation']>=.99 and all(i==0 for i in lags) and result['old_cut_68s_db_rms']>-40 and result['coda_lag_samples']==0,result
    narr=pcm(P/'Stems/Narrator.wav').mean(axis=1)/8388608.
    rem=cod.mean(axis=1)-narr
    result['decoded_narrator_mono_over_bed_db']=[]
    for start,stop in [(5.09,6.4),(6.45,7.87),(8,8.41),(8.91,10.22),(10.36,11.26),(11.34,11.87)]:
        sx=slice(round(start*R),round(stop*R))
        result['decoded_narrator_mono_over_bed_db'].append(round(db(narr[sx])-db(rem[sx]),2))
    assert min(result['decoded_narrator_mono_over_bed_db'])>3 and result['meter']['dBTP']<-1
    result['second_narrator']=narration_check(cod.mean(1),narr)
    result['blast_mono_rms_100ms_db_63p5_to_64p5']=[db(cod[i:i+4800].mean(1)) for i in range(round(63.5*R),round(64.5*R),4800)]
    return result
M=P/'mix.wav'
mix=pcm(M)
assert mix.shape==(N,2)

if len(sys.argv)>1:
    result=codec(Path(sys.argv[1]),mix.astype('f')/8388608.)
    print(json.dumps(result,indent=2))
    (P/('Phone check.json' if 'phone' in sys.argv[1].lower() else 'Export check.json')).write_text(json.dumps(result,indent=2))
    raise SystemExit
from mix import song,at,PRIOR,narrate
assert checksum(M)==S['mix_sha256']
src=song().mean(axis=1)
music=pcm(P/'Stems/Music.wav')
assert music.shape==mix.shape
assert np.array_equal(music[END:],mix[END:])
assert not np.any(music[D:T])
assert np.max(abs(music[D-2700:D]))>10000 and np.max(abs(music[T:T+2700]))>10000
orig=pcm(rev.EIGHT/'mix.wav')
for a,b in [(0,23.8),(704/24,62.58),(66.32,77.65),(85.74,93.)]:
    assert np.array_equal(orig[at(a):at(b)],mix[at(a):at(b)])
newvoice=rev.read_take(F)
assert checksum(rev.take)==S['second_narrator']['sha256']
for key in ['Gojo','Narrator']:
    old=pcm(rev.EIGHT/('Stems/'+key+'.wav'))
    new=pcm(P/('Stems/'+key+'.wav'))
    for a,b in [(0,78),(78+len(newvoice)/R,93)] if key=='Narrator' else [(0,93)]:
        assert np.array_equal(old[at(a):at(b)],new[at(a):at(b)])
for k in ['Ritual','Camera','Reflections','Air','Contact']:
    old=pcm(rev.EIGHT/('Stems/'+k+'.wav'))
    new=pcm(P/('Stems/'+k+'.wav'))
    assert np.array_equal(old[672*2000:687*2000],new[662*2000:677*2000])
musmono=music.mean(axis=1)/8388608.
corrs=[]
lags=[]
for i in range(93):
    k=slice(i*R,(i+1)*R) if i!=67 else slice(T+1200,68*R)
    lags.append(lag(musmono[k],src[k]))
    corrs.append(corr(musmono[k],src[k]))
assert max(abs(i) for i in lags)==0
q=music.astype(np.int64)
for file in ['Air','Ritual','Camera','Contact','Reflections','Gojo','Narrator']:
    stem=pcm(P/f'Stems/{file}.wav')
    assert not stem[END:].any()
    if file not in ['Air','Ritual']:assert not np.any(stem[D:T])
    q+=stem
err=np.max(abs(mix-q))
assert err==0
a=mix.astype('f')/8388608.
windows=np.sqrt(np.mean(a.reshape(-1,4800,2)**2,axis=(1,2)))
music_windows=np.sqrt(np.mean(musmono.reshape(-1,4800)**2,axis=1))
assert np.array_equal(np.flatnonzero(music_windows<1.e-4),np.array([670,671]))
music_windows=np.delete(music_windows,[670,671])
print('Low 1s correlations',[(i,v) for i,v in enumerate(corrs) if v<.94])
# Closing-line duck and release exceed 10 dB within a single second.
# Measure phase in 100 ms slices over both gain ramps.
detail=[slice(i*4800,(i+1)*4800) for i in range(900,930)]
finecorr=[corr(musmono[k],src[k]) for k in detail]
finelag=[lag(musmono[k],src[k]) for k in detail]
assert max(abs(i) for i in finelag)==0
assert music_windows.min()>1.e-4 and min(corrs[:90])>.9 and min(finecorr[:-1])>.94,(min(finecorr),min(corrs[:90]))
assert windows.min()>1.e-5
result=dict(sample_rate=48000,samples_per_channel=N,channels=2,frames=2406,rates=[dict(first=0,frames=1536,fps=24),dict(first=1536,frames=870,fps=30)],sha256=checksum(M),music_source_start=at(34),music_source_end=at(127),music_windows_checked=len(lags),max_music_lag_samples=max(abs(i) for i in lags),minimum_music_corr_1s_excluding_final_fade=min(corrs[:-1]),music_corr_last_1s=corrs[-1],stem_sum_error_lsb=int(err),quietest_active_100ms_db=round(float(20*np.log10(windows.min())),3),mono_change_db=round(db(a.mean(axis=1))-db(a),3),mix=loudness(M))
result.update(music_quietest_100ms_db=round(float(20*np.log10(music_windows.min())),3),final_black_db=db(a[END:]),music_only_samples_at_end=N-END)
result.update(white=white_test(a,a),unchanged_opening_s=23.8,score_resume_lag_samples=lags[67],key_cue_rms_100ms_db={str(s):db(a[at(s):at(s)+4800]) for s in [8.58,8.875,25,25.55,28,64,64.8,65.35,66,67,67.2,67.6,68.1,68.2,68.4,69.4,70.05,71.4,92.6,92.9]})
vo=pcm(P/'Stems/Gojo.wav').mean(axis=1)/8388608.
bed=a.mean(axis=1)-vo
def margin(t1,t2):
    part=slice(at(t1),at(t2))
    return round(db(vo[part])-db(bed[part]),2)
result['closing_music_min_corr_100ms_before_fade']=min(finecorr[:-1])
result['closing_music_final_fade_corr_100ms']=finecorr[-1]
result['closing_music_max_lag_100ms_samples']=max(abs(i) for i in finelag)
result['closing_line_mono_over_bed_db']=[margin(90.53,91.03),margin(91.10,91.67),margin(91.67,92.23)]
print(result['closing_line_mono_over_bed_db']);assert np.min(result['closing_line_mono_over_bed_db'])>3
assert not np.any(vo[at(4.12):at(90.4)]) and not np.any(vo[at(92.6):])
vo=pcm(P/'Stems/Narrator.wav').mean(axis=1)/8388608.
bed=a.mean(axis=1)-vo
line=narrate()
assert not np.any(vo[:at(5)]) and not np.any(vo[at(5)+len(line):at(78)]) and not np.any(vo[at(78)+len(newvoice):])
assert lag(vo[at(5):at(5)+len(line)],line)==0
result['narrator_source_lag_samples']=0
tail=[db(vo[i*2000:(i+1)*2000]) for i in range(287,293)]
result['today_tail_dbfs_f287_to_292']=tail
result['today_first_clear_frame']=291
assert tail[0]>-50 and max(tail[1:])<-50 and max(tail[4:])<-80
result['narrator_over_bed_mono_db']=[margin(s,e) for s,e in [(5.09,6.4),(6.45,7.87),(8,8.41),(8.91,10.22),(10.36,11.26),(11.34,11.87)]]
result['unchanged_both_gojo_lines']=True
assert min(result['narrator_over_bed_mono_db'])>3,result['narrator_over_bed_mono_db']
assert result['mix']['dBTP']<-1
result['unchanged_opening_narrator']=True
result['second_narrator']=narration_check(a.mean(1),vo)
result['shutter_stem_copy_frames']=[662,677]
result['shutter_peak_frame']=667
result['street_reveal_source_frame']=240
result['main_blast_sample']=64*R
result['unchanged_ring_interval']=True
result['minimum_music_corr_one_second_before_closing']=min(corrs[:90])
result['camera_65_35_rms_db']=db(pcm(P/'Stems/Camera.wav')[at(65.35):at(65.47)].astype(float)/8388608.)
result['old_camera_67_35_rms_db']=db(pcm(PRIOR/'Stems/Camera.wav')[at(67.35):at(67.47)].astype(float)/8388608.)
assert result['camera_65_35_rms_db']<result['old_camera_67_35_rms_db']-12
print(result,flush=True)
(P/'Checks.json').write_text(json.dumps(result,indent=2))
with tempfile.TemporaryDirectory(dir=P) as scratch:
    f=Path(scratch)/'proof.m4a'
    call(['-v','error','-i',M,'-c:a','aac','-b:a','256k',f])
    result['AAC256']=codec(f,a)
print(result['AAC256'],flush=True)
(P/'Checks.json').write_text(json.dumps(result,indent=2))
