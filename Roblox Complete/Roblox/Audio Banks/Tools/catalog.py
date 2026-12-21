"""Rebuild the local sound index without changing any audio. Run under Blender 4.2 Python."""
from pathlib import Path
import sys,json,csv,os,re,hashlib,subprocess as sp,collections
H=Path(__file__).resolve().parents[1]
test=H.parent/'Campus Animation/_Work/voice_clone'
sys.path.insert(0,str(test/'.venv/Lib/site-packages'))
import numpy as np, soundfile as sf
dest=H/'Catalog'
dest.mkdir(exist_ok=True)
def load(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def dump(p,obj): p.write_text(json.dumps(obj,indent=1,ensure_ascii=False),'utf8')
def sha(data):return hashlib.sha256(data).hexdigest()
def category(title,tags,bank):
    t=title.lower()+' '+(' '.join(tags)).lower()
    if bank=='Some sounds 2':return 'Retro FM'
    if re.search(r'\b(?:dragon|monster|creature|growl|roar)\b',title.lower()):return 'Creatures'
    if 'voiceover' in bank.lower() or 'announcer' in t:return 'Voice'
    fields=[
       ('Power & elements',r'lighting strike|lightning|thunder|wind spell|fireball|magic|power up|elemental|charge up|heal|spell|powerup|power down|summon|ice attack|electri|sparkle|plasma|magma'),
       ('Blades',r'sword|blade|shuriken|slash|machete|katana|knife|cut with|stab|dagger|dagg|sabre|kunai'),
       ('Guard',r'shield|block|parry|defend|defense|force field|forcefield|reflection|armor|armour|clash'),
       ('Movement',r'swish|evade|dodge|warp|dimension|whoosh|whip|vanish|dash|air cut|teleport|swing|swoosh|takeoff|jump|ascend|flyby'),
       ('Hand to hand',r'punch|kick|fist|slap|karate|smack|jab|knock out|thwack|knockout|martial|melee|brawl|damaged|hurt|uppercut'),
       ('Blasts',r'blast|explosion|destruction|explode|detona|burst|bomb|boom|rumble|shockwave|rocket'),
       ('Shots & beams',r'arrow|laser|beam|zap|projectile|lazer|blaster|shot|shoot|gun|missile|rays?|fireball|energy wave'),
       ('Debris & metal',r'glass|broke|break|shatter|metal|stone|rock|slate|crack|wood|shard|plank|brick|debris|crash|smash|drop|rubble|rattle'),
       ('Steps & gear',r'foot|step|run|walk|cloth|leather|footfall|jingle|fabric|zipper|chain|belt|coin|bag|gear|boots'),
       ('Impacts',r'impact|hit|slam|fall|knock|landing|bounce|clank|strike|whack')]
    for x in (title.lower(),t,bank.lower()):
        for c,pattern in fields:
            if re.search(r'\b(?:'+pattern+r')',x):return c
    return 'Other textures'
def pcm(p):
    try:
        dat,r=sf.read(p,dtype='float32',always_2d=True)
    except Exception:
        ff=test/'bin/ffmpeg.exe'
        probe='C:/tools/krita/krita-x64-5.3.4.1/bin/ffprobe.exe'
        r=json.loads(sp.check_output([probe,'-v','error','-show_entries','stream=sample_rate,channels','-of','json',p]))['streams'][0]
        dat=np.frombuffer(sp.check_output([ff,'-v','error','-xerror','-nostdin','-i',p,'-f','f32le','pipe:1']),'<f4').reshape(-1,r['channels'])
        r=int(r['sample_rate'])
    assert len(dat)>0 and np.isfinite(dat).all() and abs(dat).max()>1e-7,p
    return np.ascontiguousarray(dat),int(r)
def source(p):
    u=p['source']
    assert u.startswith(('https://','http://'))
    return u
def identity(folder,entry):
    if folder=='Elemental':
        for f in (H/'Collections/Elemental/_sources').glob('*.json'):
            item=load(f)
            if isinstance(item,dict) and item.get('bank')==entry['bank']:return item['author']
    return {'Fantasy':'Taira Komori','Elderwicked':'Elderwick','Blooodyuki':'@blooodyuki','Kenney':'Kenney'}.get(folder) or entry.get('creator') or ('Taira Komori' if 'komori' in entry['source'] else folder)
def build():
    entries=[];dups=[];keys={}
    paths=sorted((H/'Collections').glob('*/index.json'))+sorted((H/'References').glob('*/index.json'))
    for path in paths:
        recs=load(path)
        folder=path.parent.name
        ref=path.parent.parent==H/'References'
        if ref:
            moments=load(path.parent/'Moments.json')
            assert len(moments)==len(recs)
        for j,e in enumerate(recs):
            p=(path.parent/e['path']).resolve()
            assert p.is_relative_to(path.parent.resolve()) and p.is_file()
            rel=p.relative_to(H).as_posix()
            filehash=sha(p.read_bytes())
            if e.get('sha256'):assert e['sha256'].lower()==filehash,(p,e['sha256'])
            samples,sr=pcm(p)
            uid=sha(f'{sr},{samples.shape[1]}:'.encode()+samples.tobytes())
            if uid in keys and not ref:
                dups.append([rel,keys[uid],source(e)])
                continue
            keys[uid]=rel
            pk=np.max(np.abs(samples),axis=1)
            chunk=max(1,int(np.ceil(len(pk)/168)))
            viz=np.pad(pk,(0,168*chunk-len(pk))).reshape(168,-1).max(axis=1)
            curve=np.rint((viz/viz.max())**.62*100).astype(int).tolist()
            title=e['title'].strip()
            tags=e.get('tags',[])
            assert isinstance(tags,list)
            who=identity(folder,e)
            if ref:
                title,marks=moments[e['title']] if isinstance(moments,dict) else moments[j];cat=e['bank']
                assert len(samples)/sr+0.01>marks[-1][1],p
                tags=['reference']+[q[2] for q in marks]
            else:
                cat=category(title,tags,e['bank']);marks=[]
                if cat=='Retro FM':
                    # Measured descriptors, without inventing a source or what was recorded.
                    t=len(samples)/sr
                    v=samples.mean(axis=1)
                    pow2=(abs(np.fft.rfft(v[:sr*4]))**2)
                    hz=np.fft.rfftfreq(min(len(v),sr*4),1/sr)
                    midpoint=hz[np.searchsorted(np.cumsum(pow2),pow2.sum()*.5)]
                    tags=tags+['low' if midpoint<300 else 'bright' if midpoint>1850 else 'mid','short' if t<.35 else 'sustained' if t>=1.25 else 'medium']
                    title+=' · '+tags[-2].title()+' / '+tags[-1]
            entry=dict(title=title,bank=e['bank'],artist=who,group=folder,cat=cat,tags=tags,license=e['license'],cc0=('cc0' in e['license'].lower()),ref=ref,path=rel,format=p.suffix[1:].upper(),sample_rate=sr,channels=samples.shape[1],duration=round(len(samples)/sr,5),source=source(e),sha256=filehash,peak_dbfs=round(float(20*np.log10(pk.max())),2),wave=curve,marks=marks,credit=e.get('credit',''))
            entries.append(entry)
        print(folder,len(recs),flush=True)
    fx=[e for e in entries if not e['ref']]
    refs=[e for e in entries if e['ref']]
    assert sum(x['group']=='Elderwicked' for x in refs)==8
    by=collections.Counter(e['bank'] for e in fx)
    counts=dict(reference_groups=dict(collections.Counter(e['group'] for e in refs)),effects=len(fx),banks=len(by),cc0=sum(e['cc0'] for e in fx),other=sum(not e['cc0'] for e in fx),references=len(refs),reference_time_s=round(sum(e['duration'] for e in refs),3),markers=sum(len(e['marks']) for e in refs),duplicates=len(dups),categories=dict(collections.Counter(e['cat'] for e in fx)),packs=dict(by))
    dump(dest/'Checks.json',counts);dump(dest/'Duplicates.json',dups)
    data=dict(checks=counts,entries=entries)
    (dest/'sounds.js').write_text('const BANK = '+json.dumps(data,separators=(',',':'),ensure_ascii=False)+';','utf8')
    export=[{k:(', '.join(v) if type(v)==list else v) for k,v in x.items() if k not in ['wave','marks']} for x in entries]
    dump(dest/'Sounds.json',export)
    with (dest/'Sounds.csv').open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.DictWriter(f,fieldnames=list(export[0]));out.writeheader();out.writerows(export)
    for group in counts['reference_groups']:
        with (H/'References'/group/'Bookmarks.csv').open('w',encoding='utf-8-sig',newline='') as f:
            wr=csv.writer(f);wr.writerow(['Source file','In seconds','Out seconds','Heard','Creator profile','Source','Use'])
            for x in refs:
                if x['group']!=group: continue
                for a,b,label in x['marks']:
                    assert 0<=a<b<=x['duration']
                    wr.writerow([Path(x['path']).name,a,b,label,x['artist'],x['source'],x['license']])
    print({k:v for k,v in counts.items() if k!='packs'})
if __name__=='__main__':build()
