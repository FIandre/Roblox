"""Verify the recommendation set from local browser downloads without executing or altering sources."""
from pathlib import Path, PureWindowsPath
from collections import Counter
from hashlib import sha256
import re, json, zipfile, os, argparse, tempfile, stat

HERE = Path(__file__).resolve().parent
LIB = HERE.parent / 'Asset Library' / 'Genshin Impact'
BOOK = json.loads((HERE/'genshin.json').read_text(encoding='utf-8'))
DOWNLOADS = Path.home()/'Downloads'

def slug(text):
    return re.sub('[^a-z0-9]', '', text.lower())

def ident(item):
    return item['url'].rstrip('/').split('/')[-1]

def locate(item):
    key=slug('PC Computer Genshin Impact '+item['section']+item['name'])
    choices=[f for f in DOWNLOADS.glob('PC*Genshin Impact*.zip') if slug(re.sub(r' \(\d+\)$','',f.stem))==key]
    if len(choices)>1 and len({sha256(f.read_bytes()).hexdigest() for f in choices})!=1:
        raise ValueError(f"Different archives match {item['name']}. Specify the correct path.")
    return min(choices,key=lambda f:len(f.name),default=None)

def record_json(path,obj):
    raw=(json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode()
    if path.exists() and path.read_bytes()==raw: return
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix('.partial')
    tmp.write_bytes(raw)
    tmp.replace(path)

def extract(item, archive):
    code=ident(item)
    target=LIB/'Sources'/item['section']/code
    receipt=LIB/'Intake'/(code+'.json')
    if target.exists() and not receipt.exists():
        raise ValueError(f'Untracked existing directory {target}')
    ah=sha256(archive.read_bytes()).hexdigest()
    if receipt.exists() and json.loads(receipt.read_text(encoding='utf-8'))['archive_sha256']!=ah:
        raise ValueError(f'New version of {item["name"]} needs comparison')
    with zipfile.ZipFile(archive) as z:
        files=[f for f in z.infolist() if not f.is_dir()]
        if len(files)!=item['file_count'] or sum(f.file_size for f in files)>2_000_000_000:
            raise ValueError(f'Unexpected file count or size {len(files)} for {item["name"]}')
        names=set()
        inventory=[]
        for f in files:
            rel=PureWindowsPath(f.filename)
            if (rel.anchor or '..' in rel.parts or stat.S_ISLNK(f.external_attr>>16) or
                any(os.path.isreserved(p) for p in rel.parts) or rel.suffix.lower() not in ('.dae','.fbx','.png') or
                rel.as_posix().casefold() in names or rel.as_posix()!=f.filename):
                raise ValueError(f'Unexpected archive path {f.filename}')
            names.add(rel.as_posix().casefold())
            data=z.read(f)  # zipfile validates CRC on a complete read
            kind=rel.suffix[1:].lower()
            if not {'fbx':data.startswith((b'Kaydara FBX Binary',b'; FBX')), 'dae':b'COLLADA' in data[:2048],
                    'png':data.startswith(b'\x89PNG\r\n\x1a\n')}[kind]:
                raise ValueError('Unexpected signature '+f.filename)
            inventory.append(dict(path=f.filename,bytes=f.file_size,sha256=sha256(data).hexdigest()))
        counts=Counter(Path(r['path']).suffix.lower()[1:] for r in inventory)
        if not counts['fbx'] or not counts['dae']: raise ValueError('Model formats missing')
        target.parent.mkdir(exist_ok=True,parents=True)
        if not target.exists():
            with tempfile.TemporaryDirectory(dir=target.parent,prefix='.intake-') as tmp:
                folder=Path(tmp)/code
                for f in files:
                    dest=folder/f.filename
                    dest.parent.mkdir(exist_ok=True,parents=True)
                    with dest.open('xb') as out: out.write(z.read(f))
                folder.rename(target)
        for entry in inventory:
            if sha256((target/entry['path']).read_bytes()).hexdigest()!=entry['sha256']:
                raise ValueError(f'Local file differs from archive {entry["path"]}')
        record_json(receipt,dict(id=code,**item,archive=archive.name,archive_sha256=ah,
              source_dir=target.relative_to(LIB).as_posix(),provider=BOOK['provider'],terms=BOOK['terms'],
              counts=counts,files=inventory))
        print(code,item['name'],dict(counts),flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ids',nargs='*')
    parser.add_argument('--file',type=Path)
    args=parser.parse_args()
    if args.file and len(args.ids)!=1: parser.error('give one listing ID for --file')
    for item in BOOK['listings']:
        code=ident(item)
        if args.ids and code not in args.ids: continue
        archive=args.file or locate(item)
        if not archive: print(code,'pending',item['name']); continue
        extract(item,archive)
