"""Read only the eight user-requested, published @elderwicked Reels.
Keep the audio as posted, no video files or authenticated sessions.
"""
from pathlib import Path
import json,os,time,subprocess as sp,sys,hashlib
H=Path(__file__).resolve().parents[1]
R=H.parent
sys.path.insert(0,str(R/'New Animation Sample/Dragon/reference/video_tools'))
import yt_dlp
P=H/'References/Elderwicked'
ff=R/'Campus Animation/_Work/voice_clone/bin/ffmpeg.exe'
probe='C:/tools/krita/krita-x64-5.3.4.1/bin/ffprobe.exe'
reels=[["Dgr7uvmBhew",12.53333,"@halu_vfx"],["Dgp-G1KTYxr",10.96667,"@namutree_04"],["Dgg3mWktkNF",14.1,"@cephalopodSalad"],["Dgb3TH4RwCa",18.36667,"@3Kazo__ · @Aurezyn"],["DgaKbmxTtdS",10.96667,"@Shaw_wjl"],["Deq_UDrBucU",10.5,"@NaphatSuri87065 · @kungosAnimator"],["DeleofSRzqj",9.06667,"@elevelen"],["DecEVfkTuMO",10.4,"@PeidyDevy · Anime Guardians X"]]
results=[]
for j,(code,dur,credit) in enumerate(reels,1):
    url='https://www.instagram.com/elderwicked/reel/'+code+'/'
    out=P/f'{j:02d} - {code}.m4a'
    try:
        if not out.exists():
            with yt_dlp.YoutubeDL(dict(noplaylist=True,quiet=True,noprogress=True,socket_timeout=15,extractor_retries=1,retries=1,cachedir=False,format='bestaudio[acodec^=mp4a]/best')) as dl:
                info=dl.extract_info(url,download=False)
                assert info['id']==code and 'elderwick' in ((info.get('uploader') or '')+(info.get('uploader_id') or '')).lower()
                with dl.urlopen(info['url']) as fd:
                    b=fd.read(90000000)
                    assert 512<len(b)<90000000
                r=sp.run([ff,'-loglevel','error','-nostdin','-xerror','-f','mov','-i','pipe:0','-map','0:a:0','-vn','-map_metadata','-1','-c:a','copy','-metadata','artist=Elderwick','-metadata','comment='+url,'-movflags','+faststart','-n',out],input=b,capture_output=True)
                if r.returncode:raise ValueError(r.stderr.decode(errors='ignore')[-190:])
            time.sleep(2.6)
        stats=json.loads(sp.check_output([probe,'-loglevel','error','-show_entries','stream=codec_name,codec_type,duration,sample_rate,channels','-of','json',out]))['streams']
        assert len(stats)==1 and stats[0]['codec_type']=='audio' and abs(float(stats[0]['duration'])-dur)<.28,stats
        sp.run([ff,'-loglevel','error','-xerror','-i',out,'-f','null','-'],check=True)
        record=dict(path=out.name,source=url,bank='Elderwick',title=code,license='Reference only. Reuse permission unverified.',tags=['reference'],credit=credit,video_duration=dur,sha256=hashlib.sha256(out.read_bytes()).hexdigest(),**stats[0])
        results.append(record)
        print(j,code,stats[0],flush=True)
    except Exception as e:
        print(j,code,type(e).__name__,str(e).split('https://')[0][-145:],flush=True)
        if not results and j==2:break
if results:
    (P/'index.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
