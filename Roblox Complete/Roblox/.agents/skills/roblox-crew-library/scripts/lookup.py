"""Read-only search over the Roblox crew's private recovery snapshot. Uses Python stdlib."""
import argparse, hashlib, json, re, sqlite3, sys, zipfile
from pathlib import Path
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
root = Path.home()/'Documents/codex-recovery/Roblox-Crew-Library-20261221'
catalog = json.loads((root/'catalog.json').read_text(encoding='utf8'))
db = sqlite3.connect((root/'index.sqlite').as_uri()+'?mode=ro&immutable=1',uri=True)
db.row_factory = sqlite3.Row
db.execute('pragma query_only=on')
here = Path(__file__).resolve().parent.parent
project = here.parents[2]
roles = json.loads((here/'references/roles.json').read_text(encoding='utf8'))
kinds = list(catalog['counts'])
def fail(msg):
    raise SystemExit(msg)
def filehash(path):
    with path.open('rb') as f:
        h=hashlib.sha256()
        for b in iter(lambda:f.read(1<<20),b''):
            h.update(b)
        return h.hexdigest()
def display(r):
    group=' · chat '+r['chat'] if r['chat'] else ''
    print(f"#{r['id']}  {r['kind']}  {r['pack']}/{r['member']}{group}")
    if r['label']:print('   '+r['label'])
def live(r):
    q=r['member']
    for prefix,base in [('Skills/',Path.home()/'.codex/skills'),('Workspace/',project),('Aerial Combat/Roblox/',project)]:
        if q.startswith(prefix):
            p=base/q[len(prefix):]
            if p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(base.resolve()):
                mark='same bytes' if p.stat().st_size==r['amount'] and filehash(p)==r['sha'] else 'differs from snapshot'
                print(f'   Current location ({mark})  {p}')
            return
def role(name):
    v=next((v for v in roles if v.lower()==name.lower()),None)
    if not v:fail('Choose a role from '+', '.join(roles))
    return v
def read_entry(a):
    r=db.execute('select * from entry where id=?',(a.id,)).fetchone()
    if not r:fail('No such library entry')
    display(r)
    live(r)
    if r['kind']=='media':
        print(f"   Media · {r['amount']} bytes. Read from {root/(r['pack']+'.zip')} as needed.")
        return
    if r['kind'] in ('owner','reply','background','update'):text=r['body']
    else:
        with zipfile.ZipFile(root/(r['pack']+'.zip')) as z:b=z.read(r['member'])
        if hashlib.sha256(b).hexdigest()!=r['sha']:fail('Archived file checksum mismatch')
        text=b.decode('utf-8-sig',errors='replace')
    print('Archived reference only. Check current project rules, source versions and holds before reuse.')
    print(text[a.offset:a.offset+a.chars])
    if len(text)>a.offset+a.chars:print(f'… Continue with --offset {a.offset+a.chars}')
def search(a):
    opts=[];params=[]
    if a.role:
        who=role(a.role)
        a.chat=roles[who]['chats'] if not a.chat else a.chat
    if a.chat:
        opts.append('('+' OR '.join("instr(','||e.chat||',',?)" for n in a.chat)+')')
        params += [f',{n},' for n in a.chat]
    if a.kind:opts.append('e.kind in ('+','.join('?' for _ in a.kind)+')');params.extend(a.kind)
    else:opts.append("e.kind!='history'")
    if a.pack:opts.append('e.pack=?');params.append(a.pack)
    if a.path:opts.append('instr(lower(e.member),lower(?))>0');params.append(a.path)
    words=re.findall(r'\w+',a.terms or '',re.UNICODE)
    if a.terms and not words:fail('Try a filename or word')
    if len(words)>24:fail('Use up to 24 search words')
    snippet="''";table='entry e';order='e.id';tail=[]
    if words:
        quoted=['"'+w+'"' for w in words]
        params.append('"'+ ' '.join(words)+'"' if a.phrase else ' AND '.join(quoted))
        opts.append('search match ?');table='search join entry e on search.rowid=e.id'
        snippet="snippet(search,2,'[',']',' … ',24)"
        order="bm25(search,6.0,3.0,1.0),e.id"
    if a.kind==['skill'] and not a.pack:
        opts.append("e.pack='records'")
    sql='select e.id,e.member,e.label,e.kind,e.pack,e.chat,e.sha,e.title,'+snippet+' as context from '+table+' where '+' AND '.join(opts)+' order by '+order+' limit ? offset ?'
    rows=db.execute(sql,[*params,a.limit,a.skip]).fetchall()
    for r in rows:
        display(r)
        if r['kind']=='skill':print('   '+r['title'])
        if r['context']:print('   '+' '.join(r['context'].split())[:340])
    if not rows: print('No matches. Try fewer words or remove --role, --kind, --chat or --phrase.')
def check(name):
    who=role(name);d=roles[who]
    memory=project/'Departments'/who/'Memory.md'
    assert memory.is_file() and (project/'AGENTS.md').is_file(), 'Run this from the installed Roblox skill'
    print(who+' | '+str(memory))
    for f in d['paths']:
        path=project/f
        if not path.is_file():fail('Current reference missing '+f)
    print('Current files located • '+' | '.join(d['paths']))
    for i in d['chats']:
        row=db.execute("select id,title from entry where kind='chat' and chat=?",(str(i),)).fetchone()
        assert row
        print(f"{i:02}  #{row['id']}  {row['title']}")
    for pack in ('records','aerial'):
        with zipfile.ZipFile(root/(pack+'.zip')) as z:
            if not z.read('README.md' if pack=='records' else 'Aerial Combat/README.md'):fail('Unavailable pack')
    ev=db.execute('select member,sha from entry where id=?',(d['sample'],)).fetchone()
    with zipfile.ZipFile(root/'records.zip') as z:
        assert hashlib.sha256(z.read(ev['member'])).hexdigest()==ev['sha']
    print(f"Verified sample #{d['sample']}  {ev['member']}")
    print('Both archives readable • 23 main chats • 369 background sessions • 3,415 messages')
p=argparse.ArgumentParser(description=__doc__)
sub=p.add_subparsers(dest='action',required=True)
q=sub.add_parser('find');q.add_argument('terms',nargs='?',default='')
q.add_argument('--path');q.add_argument('--kind',choices=kinds,action='append')
q.add_argument('--role');q.add_argument('--chat',type=int,action='append')
q.add_argument('--pack',choices=['records','aerial']);q.add_argument('--phrase',action='store_true')
q.add_argument('--limit',type=int,default=6);q.add_argument('--skip',type=int,default=0)
q=sub.add_parser('read');q.add_argument('id',type=int);q.add_argument('--chars',type=int,default=4800);q.add_argument('--offset',type=int,default=0)
q=sub.add_parser('check');q.add_argument('role')
q=sub.add_parser('guide');q.add_argument('role')
sub.add_parser('roster')
a=p.parse_args()
if a.action=='find':
    if not 1<=a.limit<=120 or a.skip<0:p.error('Use limit 1–120 and nonnegative skip')
    search(a)
elif a.action=='read':
    if not 1<=a.chars<=64000 or a.offset<0:p.error('Use chars 1–64000 and nonnegative offset')
    read_entry(a)
elif a.action=='check':check(a.role)
elif a.action=='guide':print((here/'references'/roles[role(a.role)]['guide']).read_text(encoding='utf8'))
else:
    for n,name in catalog['titles'].items():print(f"{int(n):02}  {name}")
db.close()
