"""Build offline discovery views. The registry and Genshin manifest own the bindings."""
from pathlib import Path
from urllib.parse import quote
import hashlib
import json
import re
import struct

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
LIB=ROOT/'Asset Library'
GI=LIB/'Genshin Impact'
PRE=LIB/'Previews'/'v01'
CATEGORIES='Characters Costumes Hair Faces Weapons Props Creatures Architecture Environments Vehicles Materials Textures Rigs Effects'.split()
PROJECTS={'red-tide':'Red Tide','harbour':'Harbour','campus':'Campus'}
SPECIAL={
    8:'Isolated light panels. The building is a separate production asset.',
    27:'This source contains a desk apron. Check the shot for companion furniture.',
    28:'This source contains a desk pedestal. Check the shot for companion furniture.',
    29:'This source contains a side trestle. Check the shot for companion furniture.',
    30:'Finals Week v5 · NF_02v5_drone. Original Blender camera proofs at frames 34, 78 and 146.',
    31:'Central street detail. The source includes a much wider ground plane.',
    32:'Reading order · burger_full, burger_bite1, burger_bite2, burger_bite3. Spaced for comparison.',
    43:'Geometry view of the segmented FBX template. Attachment and outer cage helpers hidden. Head rendered opaque. Rig fit remains unverified.',
    44:'James · homa · Equip_Pole_Homa_01_Tex_Diffuse. Red Tide production binding only.'}
for i in (18,19,21):
    SPECIAL[i]='Default Cube excluded from this preview. It remains in the GLB.'
for i in (33,35):
    SPECIAL[i]='Catalog OBJ with matching part0.png. V flipped in the preview session to align the artwork.'

def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))

def digest(p):
    with p.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()

def relative(p):
    return p.relative_to(ROOT).as_posix()

def identifier(project,kind,name):
    return re.sub('[^a-z0-9]+','-',f'{project}-{kind}-{name}'.lower()).strip('-')

def categories(r):
    name=r['name']
    if name in ('Jade','Homa'): return ['Weapons']
    if name in ('Delivery truck','Catamaran','Diandong Scooter'): return ['Vehicles']
    if name.startswith('Vorath'): return ['Creatures','Rigs']
    if name in ('Full moon','Moon','Roblox default sky'): return ['Textures','Environments']
    if name in ('Campus windows','ZIBS door landing'): return ['Architecture','Props']
    if name=='Pagoda shore': return ['Environments','Props']
    if r['kind']=='set':
        if name in ('Town map','Maple Street','Campus Lake View','Lakeside Lawn','Finals Week v5 stage'):
            return ['Environments']
        return ['Architecture','Environments']
    return {'character':['Characters'],'clothing':['Costumes'],'hair':['Hair'],'face':['Faces'],
        'prop':['Props'],'creature':['Creatures'],'material':['Materials','Textures'],'rig':['Rigs']}[r['kind']]

def genshin_categories(asset):
    if asset['section'] in ('Animals','Bosses'): return ['Creatures']
    if asset['name']=='Alcor': return ['Vehicles']
    if asset['section']=='Points of Interest' or 'Gate' in asset['name']: return ['Architecture','Environments']
    if 'Bamboo' in asset['name'] and 'Tea' not in asset['name']: return ['Environments']
    return ['Props']

def measure(path):
    if path.suffix!='.glb': return {}
    with path.open('rb') as f:
        f.seek(12)
        size,kind=struct.unpack('<I4s',f.read(8))
        if kind!=b'JSON': raise ValueError(path)
        g=json.loads(f.read(size))
    return {k:len(g.get(k,[])) for k in ('meshes','materials','images','skins','animations')}

def production(data):
    batch={(a['profile'],a['name'],a['path']):a for a in read(HERE/'preview-batch-01.json')}
    for r in data['assets']:
        key=(r['profile'],r['name'],r['path'])
        row=dict(r,id=identifier(r['profile'],r['kind'],r['name']),project=PROJECTS.get(r['profile'],r['profile']),
                 categories=categories(r),technical=measure(ROOT/r['path']),preview_type='Existing reference',
                 usage='Check project credits and terms before release.',creator='',companions=r.get('companions',[]))
        meta=(ROOT/r['path']).with_name('meta.json')
        if 'roblox_catalog/' in r['path'] and meta.is_file():
            item=read(meta)
            row['creator']=item.get('creator','')
            if item.get('assetId'):row['catalog_id']=str(item['assetId'])
        if key in batch:
            n=batch[key]['i']
            expected=PRE/f'{n:02}.png'
            if row['preview']==relative(expected):
                row.update(batch=n,preview_type='Camera proofs' if n==30 else 'Model render',
                           preview_note=SPECIAL.get(n,''))
                report=expected.with_suffix('.json')
                stats=read(report)
                if (stats['path']!=r['path'] or digest(ROOT/r['path'])!=stats['source_sha256']
                    or digest(expected)!=stats['preview_sha256']):
                    raise ValueError(f"Preview or source changed. Recheck {r['name']}")
                row['report']=relative(report)
                if n!=30:
                    row['technical']['visible triangles']=stats['triangles']
                    row['technical']['visible meshes']=stats['meshes']
                    if 'materials' not in row['technical']:row['technical']['materials']=stats['materials']
                else:
                    if [digest(ROOT/s) for s in stats['frames']]!=stats['frame_sha256']:
                        raise ValueError('Stage proofs changed. Recheck the v5 strip.')
                    row['companions']=[*row['companions'],*stats['frames']]
        yield row

def genshin():
    for a in read(GI/'manifest.json')['assets']:
        for v in a['variants']:
            n=v['collection']
            yield dict(id=identifier('gi',a['id'],n),name=n,project='Genshin Impact',profile='genshin',
                categories=genshin_categories(a),kind=a['section'],status=a['status'],preview_type='Collection render',
                aliases=[a['name'],*a['aliases'],a['section'],str(a['id'])],
                path=relative(GI/a['blend']),preview=relative(GI/v['preview']),selector=n,
                evidence=relative(GI/a['intake']),report=relative(GI/a['report']),
                companions=[relative(GI/f) for f in (v['fbx'],v['dae'],a['source_dir'])],
                technical={k:v[k] for k in ('meshes','triangles','bones')},url=a['url'],
                uploader=a['submitter'],catalog_id=a['id'],note='Append the named collection with its dependencies. Check the Blender report for hidden meshes, UV variants and rig checks.',
                usage='Private review only. See the Genshin library terms and source attribution.')

def records(data):
    items=[*production(data),*genshin()]
    if len(set(r['id'] for r in items))!=len(items): raise ValueError('Duplicate catalog ID')
    for r in items:
        for p in [r['path'],r['preview'],r['evidence'],r.get('report',r['evidence']),*r['companions']]:
            if not (ROOT/p).resolve().is_relative_to(ROOT) or not (ROOT/p).exists(): raise FileNotFoundError(p)
        r['format']=Path(r['path']).suffix[1:].upper()
    return items

def write(data):
    items=records(data)
    doc={'categories':CATEGORIES,'assets':items}
    template=(HERE/'library_template.html').read_text(encoding='utf8')
    payload=json.dumps(doc,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    html=template.replace('/*CATALOG_DATA*/',payload)
    (LIB/'index.html').write_text(html,encoding='utf8')
    (LIB/'catalog.json').write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    for cat in CATEGORIES:
        folder=LIB/cat
        folder.mkdir(exist_ok=True)
        group=sorted([r for r in items if cat in r['categories']],key=lambda r:(r['project'],r['name'].casefold()))
        lines=['# '+cat,'',f'[Browse {cat.lower()}](../index.html#{cat}) · [All categories](../README.md)','',
               'Generated from the registry and collection manifest. Production paths and approval scopes stay with each source.','']
        if not group:lines.append('No standalone assets registered in this category yet.')
        for project in dict.fromkeys(r['project'] for r in group):
            lines+=['## '+project,'','| Preview | Asset | Status | Reference |','| --- | --- | --- | --- |']
            for r in group:
                if r['project']!=project:
                    continue
                prev,path,ref=['../../'+quote(r[k],safe='/') for k in ('preview','path','evidence')]
                lines.append(f"| ![{r['name']}\\|120]({prev}) | [{r['name']}]({path}) | {r['status']} | [Evidence]({ref}) · [Record](../index.html#{r['id']}) |")
            lines+=['']
        (folder/'Index.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
    print(f"{len(items)} searchable records · {len(CATEGORIES)} categories · {LIB/'index.html'}")

if __name__=='__main__':
    write(read(HERE/'registry.json'))
