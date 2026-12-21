"""Build a portable crew archive and local source index from verified snapshots."""
from pathlib import Path
import hashlib, json, re, zipfile, os, tarfile, subprocess, csv, io
from collections import Counter
from urllib.parse import unquote, quote
from datetime import datetime
lab=Path(__file__).resolve().parent
out=lab.parent
rb=Path.home()/'Downloads'/'Roblox'
lib=Path.home()/'Documents/codex-recovery/Roblox-Crew-Library-20261221'
master=lab/'roblox-production-archive'
ref=master/'references'
tk=ref/'Toolkit'
im=lab/'import-chara'
hm=out/'Humanoid Motion Lab/humanoid-motion'
roles=['Director','Asset Manager','World Builder','Animator','Lighting','Audio','Reviewer']
def read(p):return p.read_text('utf-8-sig')
def write(p,t):
    p.parent.mkdir(exist_ok=True,parents=True)
    p.write_text(t.rstrip()+'\n',encoding='utf8',newline='\n')
def sha(b):return hashlib.sha256(b).hexdigest()
def files(d):
    return [p for p in sorted(d.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.suffix not in {'.pyc','.tmp'}]
def extract(d):
    return {p.relative_to(d).as_posix():p.read_bytes() for p in files(d)}
def manifest(d):
    data=extract(d)
    data.pop('files.json',None)
    write(d/'files.json',json.dumps({k:sha(v) for k,v in data.items()},indent=1))
def unlinks(t):
    return re.sub(r'!?\[([^\]\n]+)\]\((?:<[^>]*>|[^)\n]+)\)',r'\1',t)
def scrub(t):
    # Preserve instructions and evidence, suppress old private targets and inaccessible file links.
    t=re.sub(r'!?\[([^\]\n]+)\]\((?:<[^>]*>|[^)\n]+)\)',lambda m:m[0] if re.match(r'^\[.*?\]\(https://(?:www\.)?(?:youtu\.be|youtube\.com|docs\.blender\.org|create\.roblox\.com/docs|openstax\.org)/',m[0]) else m[1],t)
    t=re.sub(r'codex://threads/[\w-]+','[local session]',t)
    t=re.sub(r'(?i)\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b','[local reference]',t)
    t=re.sub(r'(?i)[A-Z]:[\\/]Users[\\/][^\\/\s]+[\\/]Downloads[\\/]Roblox','<Roblox>',t)
    t=re.sub(r'(?i)[A-Z]:[\\/]Users[\\/][^\\/\s]+','<home>',t)
    return t
def transfer(p,d):
    if p.suffix=='.md':
        t=read(p)
        if t.startswith('---'): t=t.split('---',2)[-1].strip()
        tag='Department snapshot. Read Decisions.md first. This is a reference, with no session activation or delegated authority.' if 'Departments' in d.parts else 'Archived reference. Original project paths, data and applications may be required. Apply the current brief and review status.'
        if 'Reviewer' in d.parts:tag='Historical review methods only. The owner stopped the former Reviewer and took over Three Earths review. No new assignment is implied.'
        write(d,'> '+tag+'\n\n'+scrub(t))
    else:
        d.parent.mkdir(parents=True,exist_ok=True)
        d.write_bytes(p.read_bytes())
for role in roles:
    transfer(rb/'Departments'/role/'Memory.md',ref/'Departments'/role/'Memory.md')
for r in ['Director/Department Coordination.md','Director/Production Standards.md','Director/Taste Calibration.md','Director/Templates/Assignment.md','Reviewer/Taste Calibration.md','Reviewer/Recurring Defects.md']:
    transfer(rb/'Departments'/r,ref/'Departments'/r)
for n in ['3D Asset Memory.md','World Builder/Memory.md','Audio Banks/Guide.md','asset-manager/WORKFLOW.md','asset-manager/3D source guide.md','AssetTools.ps1','WorldTools.ps1']:
    if n=='asset-manager/3D source guide.md':
        write(tk/n,"""# Source guide for the private registry

The source register has 177 documented items with previews. It remains in the original asset-manager workspace. Look up the role and film there, test the binding against the current production, and inspect the actual source preview. Names alone cannot distinguish placeholders, revisions and approved performers.

Preserve the creator and license, source path, hash, cut, representation, companion files, rig type, comparison and reason for each HOLD or REUSE. The portable copy intentionally omits personal inventory entries. The full registry and scene data are required for local catalog commands.""")
        continue
    transfer(rb/n,tk/n)
for p in (rb/'asset-manager').glob('*.py'):
    if p.name in ['catalog.py','changes.py','inventory.py','library_index.py','manage.py','render_catalog.py']:
        transfer(p,tk/'asset-manager'/p.name)
for name in ['animation-sound-design','game-asset-workflow','promo-video-editing','r6-film-director','roblox-animation-direction','uv-guided-texturing','blender-asset-library','world-builder']:
    for p in files(rb/name):
        if p.suffix in ['.md','.ffgraph','.json','.csv','.py','.js','.mjs'] or p.name in ['board.html','sheet.template.html']:
            if p.name=='test_world.py':continue
            transfer(p,tk/name/'Guide.md' if p.name=='SKILL.md' else tk/p.relative_to(rb))
for p in (lab/'Studies').glob('*.md'):
    write(ref/'Studies'/p.name,read(p))
# Pack only scrubbed titles and counts. The owner's index keeps actual locations.
arc=[r for r in json.loads(read(lab/'inventory.json')) if 'site-packages' not in r['path']]
def topic(r):
    n=r['path'].lower()
    if any(x in n for x in ['clothing-templates','curtain_bangs','meme cuts']):return 'Source packs'
    if 'pagoda' in n:return 'Pagoda'
    return r['topic']
for r in arc:
    r['topic']=topic(r)
    if r['path'].lower().endswith('.rar'):
        listing=subprocess.check_output(['tar','-tf',str(rb/r['path'])])
        r.update(entries=len(listing.splitlines()),status='member list read')
    if r['source']=='Roblox':assert (rb/r['path']).stat().st_size==r['size']
assert len(arc)==74
sort=sorted(arc,key=lambda x:(x['topic'],x['path']))
lines=['# Production archive inventory','','72 Roblox workspace containers and two private recovery packs. These are source records, not bundled assets. A ZIP check reads and checksums the entries. TAR and RAR checks list the members. SHA-256 fingerprints identify the containers. No result here establishes usage rights, visual quality or approval. The aerial recovery pack may duplicate the workspace archive. Count containers separately from unique content.','']
private=['# Roblox archive · local source shelf','','Local references only. Keep this file and the original media private. The portable edition contains techniques and tools. Click a title to locate its original archive. Never execute historical snippets by default.','','## Working sources','']
def loc(p,label):
    assert p.is_file(),str(p)
    return '['+label+'](<'+p.as_posix()+'>)'
for p,label in [(lib/'Browse.html','Read recovered conversations'),(rb/'.agents/skills/roblox-crew-library/SKILL.md','Private lookup and record numbers'),(rb/'AGENTS.md','Live workspace rules'),(rb/'Reusable Work.md','Production index'),(rb/'Departments/Crew.md','Crew mapping'),(rb/'Avatar Imports/hutao 3142718223/Director.md','Original profile import'),(rb/'Avatar Imports/Pair 2026-12-18/Cast check.md','Pair and alternate costume'),(rb/'Avatar Imports/P02 Cast/Start here.md','P02 cast'),(rb/'Avatar Imports/Sukuna face review/Review/Director.md','Face alternatives'),(rb/'Gojo vs Sukuna/Flashpoint 10/Film notes.md','Face integration'),(rb/'Gojo vs Sukuna/Flashpoint 20/Film notes.md','Later clock'),(rb/'Three Earths/Redo/Episode/Cut.md','Owner-led Episode A review')]:
    private.append('- '+loc(p,label))
private.extend(['- [Import Chara · five exchanges](codex://threads/01a27e9d-95ed-7400-8a04-09796edbefa4)',''])
for role in roles:
    private.append('- '+loc(rb/'Departments'/role/'Memory.md',role+' · live notes'))
private+=['','## Find a project tool','','Use the adjacent Private source tools.csv for indexed code, notes and skills in original ZIPs. Search by script, extension or production. The private Crew Library already indexes the recovery packs. Its 23 main groups, 369 linked sessions and 3,415 messages are separate from Import Chara and the newer role files. Three linked sessions lack stored dialogue. Do not start, resume, route messages to or restore historical sessions from this index.','']
data=[]
buffer=io.StringIO(newline='')
writer=csv.writer(buffer)
writer.writerow(['Archive','Location relative to original root','Member','Bytes','CRC32'])
prior=None
for i,r in enumerate(sort,1):
    p=(rb if r['source']=='Roblox' else lib)/r['path']
    n=p.name
    if r['source']=='Crew Library':n='Crew library · '+n
    if n.startswith('hutao'):n='Original avatar snapshot · Director.zip'
    if r['topic']!=prior:
        lines+=['','## '+r['topic'],'','| No. | Source | Entries | Check | SHA-256 prefix |','|---|---|---:|---|---|']
        private+=['','## '+r['topic'],'']
        prior=r['topic']
    key=f'A{i:02d}'
    lines.append(f"| {key} | {n} | {r['entries']} | {r['status']} | "+chr(96)+r['sha256'][:12]+chr(96)+" |")
    private.append(f"- {key} · {loc(p,r['path'])} · {r['status']} · {r['entries']} entries · {r['size']/2**20:.1f} MiB")
    data.append(dict(id=key,title=n,**{k:r[k] for k in ('topic','sha256','entries','size','status')}))
    if r['source']=='Roblox' and p.suffix.lower()=='.zip':
        with zipfile.ZipFile(p) as z:
            for f in z.infolist():
                if Path(f.filename).suffix.lower() in {'.py','.mjs','.js','.jsx','.ts','.ps1','.ffgraph','.cmd','.sh','.lua','.luau','.md','.rst','.txt','.yaml','.csv'}:
                    s=f.filename
                    writer.writerow([key,r['path'],("'"+s if s.lstrip().startswith(('=','+','-','@')) else s),f.file_size,f'{f.CRC:08x}'])
write(ref/'Archives.md','\n'.join(lines))
write(ref/'archives.json',json.dumps(data,indent=1,ensure_ascii=False))
write(lab/'Private sources.md','\n'.join(private))
(lab/'Private source tools.csv').write_bytes(buffer.getvalue().encode('utf-8-sig'))
print('Archives',len(data),'distinct',len({d['sha256'] for d in data}),'docs and tools',len(buffer.getvalue().splitlines())-1)
for key,p in [('archive',master),('motion',hm),('import',im)]:
    fileset=extract(p)
    for name,b in fileset.items():
        s=b.decode('utf-8-sig')
        for l in s.splitlines():
            if re.search(r'(?i)(codex://|janss|users[/\\]|[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}|password\s*=|private key|api_key\s*=|3142718223|[a-z0-9]@[a-z0-9])',l):
                print('REVIEW',name,l[:105])
    print(key,len(fileset))
manifest(master)
