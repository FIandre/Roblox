from scout import *
import csv
records={}
for f in raw.glob('*.models.json'):
    for result in json.loads(f.read_text(encoding='utf-8')).get('details',{}).get('data',[]):
        a=result['asset']
        owner=result['creator']
        records[a['id']]=dict(name=a['name'],creator=owner['name'],creatorId=owner['id'],source='Creator Store',url=f"https://create.roblox.com/store/asset/{a['id']}",scripts=a.get('scriptCount',0),evidence=str(f.as_posix()))
for f in [raw/'Utahime.catalog30.json',raw/'Ijichi.clothes.json']:
    for a in json.loads(f.read_text(encoding='utf-8')).get('data',[]):
        records[a['id']]=dict(name=a['name'],creator=a['creatorName'],creatorId=a['creatorTargetId'],source='Avatar Marketplace',url=f"https://www.roblox.com/catalog/{a['id']}",evidence=str(f.as_posix()))
thumbs={p['targetId']:p['imageUrl'] for f in raw.glob('*.thumbs.json') for p in json.loads(f.read_text())['data'] if p.get('imageUrl')}
def item(id,seen):
    file=pic/f'{id}.png'
    assert file.is_file()
    return dict(id=id,**records[id],preview=str(file.as_posix()),thumbnail=thumbs[id],observed=seen)
manga=Path('../../../../Gojo vs Sukuna/P02')
with (manga/'Reference/Manga index.csv').open(encoding='utf-8-sig') as inp:
    refs={r['id']:r['path'] for r in csv.DictReader(inp)}
report={
'project':'Gojo vs Sukuna/P02',
'date':'2026-12-18',
'status':'HOLD for every listing. Thumbnail and metadata review only. No assets imported. Uploader names are Roblox listing credits. Usage rights, rig, scale and production approval remain unverified.',
'panelPaths':{k:v for k,v in refs.items() if k in ['223.01','223.02','223.07','223.08','223.09','223.11','223.12','223.13','223.14']},
'roles':{
'Ijichi':{
'cue':'A01',
'finding':'Parts only. 223.01, 223.07 and 223.08 show a dark suit, then white rolled sleeves, tie, dark side-parted hair and rectangular glasses. No complete Kiyotaka Ijichi model identified in the reviewed results. Nijika Ijichi and other Kiyotaka names are unrelated.',
'leads':[item(128072143057111,'Angular rectangular frames with visible temples. Grey preview. No head.'),item(81916131802189,'Narrow dark tie only. No shirt or avatar.')],
'rejected':[item(6664428888,'Correct character name but a printed portrait spanning a blank torso and legs. No wearable suit or likeness mesh.')]},
'Utahime':{
'cue':'A01',
'finding':'Individual Marketplace items only. 223.01 and 223.08-09 show a large bow, long dark hair, scar across the face, wide white sleeves and dark lower garment. Fit and complete outfit unverified.',
'leads':[item(112070920351609,'Brown eyes and wide facial scar across the nose.'),item(91934109035543,'Dark hair, bangs and large white bow.'),item(89372398912985,'White cross-front top with red skirt and sash. Back accessory with no arms visible. Separate sleeves unverified.')],
'rejected':[item(17050389151,'Unscarred head only. Does not match the adult face.')]},
'Gakuganji':{
'cue':'A01',
'finding':'Full figure lead. 223.01 and 223.09 show a bald elder with long brows and beard, pale robe and dark lower garment. Instrument is a dark lute-like silhouette with lateral pegs. The red V guitar does not match. Creator Store reports one script. Do not execute it.',
'leads':[item(124379706739677,'Elder, white crossover robe, purple trousers, pale beard and brows, case and separate red V guitar.')],
'instrumentHold':[item(10248473645,'Independent biwa listing. Dark pear-shaped body, strings and crossed pegs. Crescent inlays and longer neck are not confirmed in the reference. Separate design, unapproved.')]},
'Uraume':{
'cue':'A03',
'finding':'Full figure lead. The named source pages establish the opposing roof but do not give a clear full costume in the reviewed panels. Do not infer a full-body match from the page index.',
'leads':[item(129697913528039,'Front view. Pale bob with red marking, asymmetric black drape, pale crossing collar and purple hem. Creator Store reports seven mesh parts, one decal and no scripts.')],
'otherListings':[item(137746083266516,'Rear view from a different listing. White bob with broad red band and similar robe. Shared design or geometry unverified.')]}}}
save(Path('Ritual.json'),report)
for role,group in report['roles'].items():
    print(role,[v['name'] for v in group['leads']])
