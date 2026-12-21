"""Measure retiming, visual continuity and actual burned-in caption boundaries on both decodes."""
from release import *
from PIL import Image,ImageDraw,ImageFont
report={}
def reduceImage(path):
    return np.asarray(Image.open(path).resize((270,480),Image.Resampling.LANCZOS)).astype(float)
def small(film,t,count):
    buf=sp.check_output([*FF,'-v','error','-ss',str(t),'-i',film,'-an','-frames:v',str(count),'-vf',
        'scale=270:480:flags=area','-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-'])
    return np.frombuffer(buf,np.uint8).reshape(count,480,270,3).astype('i2')
if '--print' not in sys.argv:
    for movie in [OUT,ROOT/'Flashpoint 10 - Phone.mp4']:
        stats={}
        for s,n in [(27.75,60),(58,60),(80,150)]:
            arr=small(movie,s,n)
            change=np.abs(np.diff(arr,axis=0)).mean((1,2,3))
            assert change.min()>.01,(s,change.min())
            stats[f'{s}s_min_motion']=round(float(change.min()),4)
        # f1941 starts 77.5 seconds in. Compare the decoded text zone with
        # the same image without titles. No timing offsets are tolerated.
        movieframes=small(movie,77.5,240)
        below=[]
        for k,m in enumerate(movieframes):
            n=1941+k
            clean=reduceImage(FRAMES/f'{n:04}.jpg')
            diff=np.abs(m[355:405]-clean[355:405]).mean(2)
            below.append(int((diff>65).sum()))
        present=[1941+i for i,x in enumerate(below) if x>240]
        expected=[*range(1956,2064),*range(2070,2163)]
        assert present==expected, (list(set(present)^set(expected)),min(below[15:123]),max(below[:15]))
        stats['return_caption_frames_inclusive']=[[1956,2063],[2070,2162]]
        stats['caption_frames']=len(present)
        # Correlate the 20:32 take itself with the delivered mono mix.
        from scipy.signal import correlate
        take=next((ROOT/'Audio').glob('*20-32*.mp3'))
        def samples(p,args=[]):
            return np.frombuffer(sp.check_output([*FF,'-v','error',*args,'-i',p,'-vn','-ar','48000','-ac','1','-f','f32le','-']),np.float32)
        x=samples(take)
        y=samples(movie,['-ss','77.5','-t','8.5'])
        offset=int(np.argmax(correlate(y,x,mode='valid')))-24000
        assert offset==0,offset
        stats['source_mp3_lag_samples']=offset
        report[movie.name]=stats
    (ROOT/'Build'/'Revision checks.json').write_text(json.dumps(report,indent=2))
print(report)
