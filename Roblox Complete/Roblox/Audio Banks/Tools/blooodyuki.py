"""Index public audio from the 31 Reels displayed on Yuki's profile. No cookies."""
from pathlib import Path
import json,time,subprocess as sp,sys,hashlib, tempfile
H=Path(__file__).resolve().parents[1]
R=H.parent
sys.path.insert(0,str(R/'New Animation Sample/Dragon/reference/video_tools'))
import yt_dlp
P=H/'References/Blooodyuki'
P.mkdir(exist_ok=True)
ff=R/'Campus Animation/_Work/voice_clone/bin/ffmpeg.exe'
probe='C:/tools/krita/krita-x64-5.3.4.1/bin/ffprobe.exe'
reels='DbsRWl1tDbg DWnSqrzDEFw DXeodOHjKGc DgH9VaxtWB4 Dfr56JHOcxE DfUBUFdNcfg DfSKm_ktq3X De9CxdtN0o9 DeryzA1tQSY DegUTTrNRXy Dd9Fu3vsLqp DdyoLjxMGIn Dcv8QGCtsNs Dcs841Atm0X DcjW1JzNru2 DcBJ7FhMF7B Db-7gOZMUsk Dbks3dSMVRl DbFZpr-NlRz DbA1m4itkSg Dakr1l5s2Tj DaI5URysyWn DYxssrOPfuh DYAFqV2soys DXmn6Z7kfTj DXgzUf7DcyX DXcAbe6jL4w DXZXsf_DGGD DW50ZdxDMIk DW1IGOEDLVw DWyzRoRDPAy'.split()
names={5:'tmtamstudio',23:'kradier_',25:'santianimates',26:'hrwl.studio'}
index=P/'index.json'
records={r['title']:r for r in json.loads(index.read_text('utf8'))} if index.exists() else {}
for j,code in enumerate(reels,1):
    if j==1: continue  # Public extractor reported audience restrictions. Link only.
    owner=names.get(j,'blooodyuki')
    url=f'https://www.instagram.com/{owner}/reel/{code}/'
    out=P/f'{j:02d} - {code}.m4a'
    if code in records and out.exists():
        assert hashlib.sha256(out.read_bytes()).hexdigest()==records[code]['sha256']
        continue
    try:
        with yt_dlp.YoutubeDL(dict(quiet=True,no_warnings=True,noplaylist=True,socket_timeout=45,extractor_retries=1,retries=1,cachedir=False,format='bestaudio[acodec^=mp4a]/best')) as dl:
            info=dl.extract_info(url,download=False)
            acc=str(info.get('uploader_id') or '').lower()
            assert info['id']==code and (acc==owner or (owner=='blooodyuki' and acc=='69102738709' and info.get('uploader')=='Yuki') or (j in names and owner in url)),(acc,info.get('uploader'))
            print(j,ascii((info.get('description') or '')[:100]),flush=True)
            with dl.urlopen(info['url']) as fd:
                buf=fd.read(90000000)
                assert 512<len(buf)<90000000
            with tempfile.TemporaryDirectory(dir=P) as d:
                src=Path(d)/'stream.mp4'
                src.write_bytes(buf)
                dst=Path(d)/out.name
                sp.run([ff,'-loglevel','error','-nostdin','-xerror','-i',src,'-map','0:a:0','-vn','-map_metadata','-1','-c:a','copy','-metadata','artist=@'+owner,'-metadata','comment='+url,'-movflags','+faststart','-n',dst],check=True)
                stats=json.loads(sp.check_output([probe,'-loglevel','error','-show_entries','stream=codec_name,codec_type,duration,sample_rate,channels','-of','json',dst]))['streams']
                assert len(stats)==1 and stats[0]['codec_type']=='audio' and float(stats[0]['duration'])>0
                sp.run([ff,'-loglevel','error','-xerror','-i',dst,'-f','null','-'],check=True)
                dst.rename(out)
            records[code]=dict(path=out.name,source=url,bank='Blooodyuki',title=code,license='Reference only. Reuse permission unverified.',tags=['reference'],credit='@'+owner,sha256=hashlib.sha256(out.read_bytes()).hexdigest(),**stats[0])
            index.write_text(json.dumps([records[c] for c in reels if c in records],indent=2),encoding='utf8')
            print(j,code,stats[0]['duration'],flush=True)
    except Exception as e:
        print(j,code,type(e).__name__,ascii(str(e).split('https://')[0][-145:]),flush=True)
        if '429' in str(e) or (not records and j>=2):break
    time.sleep(1.4)
