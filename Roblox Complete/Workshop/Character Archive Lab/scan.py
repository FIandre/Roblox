"""Read original exports without extracting or running their contents."""
from pathlib import Path
import datetime, json, hashlib, zipfile, re, tarfile, subprocess, sqlite3, os
from collections import Counter

lab=Path(__file__).resolve().parent
src=Path.home()/'Downloads'/'Roblox'
lib=Path.home()/'Documents/codex-recovery/Roblox-Crew-Library-20261221'
def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()
def write(name,x):
    (lab/name).write_text(json.dumps(x,indent=1,ensure_ascii=False),encoding='utf8')
def members(p):
    if p.name.endswith('.zip'):
        with zipfile.ZipFile(p) as z:
            bad=z.testzip()
            return 'CRC verified' if bad is None else 'CRC failure',[(k.filename,k.file_size) for k in z.infolist() if not k.is_dir()]
    if p.name.endswith('.tar.gz'):
        with tarfile.open(p,'r|gz') as t:
            return 'member list read',[(k.name,k.size) for k in t if k.isfile()]
    return 'fingerprint only',[]
def classify(p):
    x=p.as_posix()
    if x.startswith(('Audio Banks/','Three Earths/Source review/','Gaming Is For Everyone/Source/','The Glass Hero/incoming/','Red Tide Full/Living Harbour/','Red Tide Full/Flash Run/')) or 'Meme cuts' in x:return 'Source packs'
    if 'Avatar Imports' in x:return 'Import Chara'
    if x.startswith('Campus Animation'):return 'Campus'
    if 'Glass' in x or 'GLASS' in x:return 'Glass'
    if 'Pagoda' in x or 'pagoda' in x:return 'Pagoda'
    if 'Red Tide' in x or 'Rescue Flow' in x:return 'Red Tide'
    if 'Gojo' in x:return 'Flashpoint'
    if 'Promo' in x or 'Gaming' in x:return 'Art and editorial'
    if 'Episode 2' in x:return 'Episode 2'
    if 'Director review' in x:return 'Aerial'
    return 'Crew and kits'
def main():
    cmd=['rg','--files','--no-ignore','--hidden','-g','!**/.git/**','-g','!**/node_modules/**','-g','!**/.venv/**']
    for ext in ['.zip','.rar','.7z','.tar','.tar.gz','.tgz','.tar.xz','.tar.bz2']:
        cmd+=['--iglob','*'+ext]
    paths=[Path(s) for s in subprocess.check_output(cmd,cwd=src,encoding='utf8').splitlines()]
    records=[]
    cat=json.loads((lib/'catalog.json').read_text('utf8'))
    for base,rel in [(src,r) for r in sorted(paths)]+[(lib,Path(name+'.zip')) for name in cat['packs']]:
        p=base/rel
        if not p.resolve().is_relative_to(base.resolve()): continue
        digest=sha(p)
        status,files=members(p)
        if base==lib:
            assert cat['packs'][p.stem]['sha256']==digest
            status+=' and SHA matched'
        counts=Counter(Path(x).suffix.lower() for x,n in files)
        notes=[x for x,n in files if Path(x).suffix.lower() in ('.md','.txt','.rst') and not re.search(r'node_modules/|vendor/|__MACOSX',x)]
        notes.sort(key=lambda x:(not re.search('start|readme|handoff|guide|notes|memory|brief|studio|director',x,re.I),len(x)))
        r=dict(source='Roblox' if base==src else 'Crew Library',path=rel.as_posix(),topic=classify(rel) if base==src else 'Private recovery',size=p.stat().st_size,sha256=digest,status=status,entries=len(files),unpacked=sum(n for x,n in files),docs=len(notes),code=sum(counts[e] for e in ('.js','.mjs','.py','.ps1','.luau','.lua','.ffgraph','.ts','.cmd','.sh')),notes=notes,extensions=dict(counts))
        records.append(r)
        print(len(records),rel,status,len(files),len(notes),flush=True)
    write('inventory.json',records)
    db=sqlite3.connect((lib/'index.sqlite').as_uri()+'?mode=ro&immutable=1',uri=True)
    print(db.execute('pragma quick_check').fetchone(),db.execute('select kind,count(*) from entry group by kind').fetchall())
    print('Workspace archives',len(paths),'Total with recovery',len(records),'Bytes',sum(r['size'] for r in records))
if __name__=='__main__':main()
