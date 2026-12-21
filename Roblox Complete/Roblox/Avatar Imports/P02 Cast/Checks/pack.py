from pathlib import Path
import json, hashlib, zipfile, csv, re
root=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
checks=list((root/'Checks').glob('Verification *.json'))
assert len(checks)==2
verified=[json.loads(f.read_bytes()) for f in checks]
assert len(verified[0])==13
roster=json.loads((root/'Sources/Studio.json').read_bytes())
accounts={'Ijichi':'Ririho258','Utahime':'UtahimeIoriOfficial','Uraume':'UraumeSukunaLeftHand','Megumi':'MegumiFushiguroJJS1','YoungGojo':'satorugojo42236','Agito':'MergedBeast','DamagedMeguna':'meguna_89'}
report=json.loads((root/'Native verification.json').read_bytes())
assert sha(root/'P02 Cast.rbxm')==report['sha256']
ordered=[roster[i] for i in [0,11,6,5,1,2,3,4,7,8,9,10,12]]
lines=[]
with (root/'Sources/Index.csv').open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['Appearance','Origin','Creator or account','Source ID','URL','Native type','Blender file','Collection','Mesh groups','Triangles','SHA-256'])
 for j,d in enumerate(ordered):
  name=d['name'];id=d['asset'];ev=verified[0][name]
  path='Blender/'+ev['file']
  assert sha(root/path)==ev['sha256']==verified[1][name]['sha256']
  assert (root/path).with_suffix('.png').exists()
  if name in accounts:
   creator=accounts[name]
   detail={k:d[k] for k in ['name','asset','url','rig','shirt','pants','face','accessories']}
   detail.update({'account':creator,'record':'Studio HumanoidDescription retrieved using the public profile ID'})
   (root/'Sources/Records'/(name+' avatar.json')).write_text(json.dumps(detail,indent=2))
  else:
   creator=json.loads((root/'Sources/Records'/(name+' listing.json')).read_bytes())['creator']['name']
  rig='100 bones' if name=='Mahoraga' else d['rig']
  w.writerow([d['label'],d['kind'],creator,id,d['url'],rig,path,ev['collection'],ev['mesh_groups'],ev['triangles'],ev['sha256']])
  if j==10:lines+=['','## Supplemental files','','| Source | Blender | Roblox |','|---|---|---|']
  lines.append(f"| {d['label']} | [{name}]({path}) · [Preview]({path[:-6]}.png) | [@{creator} · {id}]({d['url']}) |")
text="""# P02 · Gojo vs Sukuna

**Roblox cast sources for Director · 18 December 2026**

[All Blender previews](Cast.jpg) · [Interactive source guide](Guide/index.html) · [Print guide](Director.pdf) · [Studio models](P02%20Cast.rbxm) · [Asset index](Sources/Index.csv)

These are exact snapshots of the listed Roblox sources. The links below identify which version was selected for comparison. The P02 casting decisions remain open. The two earlier user-supplied profile imports are unchanged.

## Ten requested appearances

| Source | Blender | Roblox |
|---|---|---|
"""+'\n'.join(lines)+"""

## Using the files

- **Blender** — Open a file directly or choose File → Append → the file → Collection and select the character name with its numeric ID. The other collection contains preview lights and a camera. The root is named **Source |** followed by the file name. All imports start at the origin, face −Y and use one Blender unit per stud. Use Material Preview to inspect the textures.
- **Rigging** — The Blender collections are static meshes. The character parts use the original Studio joint locations where available. There are no Blender armatures, animation clips or simulated clothing.
- **Roblox Studio** — Insert the local RBXM in an empty place and inspect each model’s SourceTitle and SourceId attributes. The models are spaced out for inspection. This selection retains the original R6 and R15 joints and Mahoraga’s 100 bones. Roblox may need a connection to resolve assets. All scripts were excluded from these copies. Rig performance has not been tested.
- **Exact sources** — Sources/Studio.json records the selected IDs, clothing and accessory data, transforms and source meshes. Sources/Records includes Store metadata and avatar descriptions captured in Studio. Three web outfit requests hit Roblox’s rate limit, so the Ijichi, Megumi and Agito item lists come from their live Studio descriptions. The guide includes alternate leads that are not part of the model selection.

## P02 differences to check

- **Sukuna in Megumi’s body** — The light-wrap R6 source includes the wheel. In Blender, the object **Meguna | Adaptation wheel** can be hidden for earlier appearances. The separately captured damaged profile has a gold wheel and different injuries. The earlier pink-haired Yuji version remains separate.
- **Megumi and Mahoraga** — Megumi is a separate standing model with no wheel. Mahoraga has the blade and a separate wheel mesh. The source guide lists the timing for the soul appearance and the wheel.
- **Agito** — The full avatar has a mane, antlers and waist cloth. The rear view confirms there is no snake-headed tail. The alternate catalog tail and six-part outfit are leads only. No paid items were bought or added.
- **Rooftop** — Ijichi wears a jacket. Utahime’s bow is present, but the ritual wrist bells are unconfirmed. Uraume’s panel is too distant to settle all costume details. The Gakuganji character retains the case on his back. The separate red guitar from the listing was excluded. The stylized biwa is an independent reference. Studio’s wood tint and inlays look different after OBJ export.
- **Rabbit Escape** — Roblox returned the swarm mesh and failed to load texture 130027714899453. Its native reference is retained. The Blender copy is geometry only. The separate OBJ contains Studio’s default surface maps, which are not treated as the original rabbit texture.

## Verification

Both Blender 4.2.3 LTS and 5.3.0 loaded all thirteen collections together. The ten core appearances preserved 127 mesh groups and 109,029 triangles. Mesh positions, UVs and packed PNG bytes were checked against Studio’s exports. Blender removed seven repeated biwa faces, 4,224 repeated swarm faces and 5,307 unreferenced swarm vertices. Both source exports are included. The Studio file was checked for the thirteen IDs and the absence of scripts.

Compare the sources against the P02 Director handoff, source register and cue sheet before casting. The credits and source links document the selected versions. No publication or usage clearance is implied.
"""
(root/'Start here.md').write_text(text,encoding='utf-8')
guide=(root/'Guide/index.html').read_text(encoding='utf8')
for src in re.findall(r'(?:src|href)="(Previews/[^"]+)"',guide): assert (root/'Guide'/src).exists(),src
files=[root/n for n in ['Start here.md','Director.pdf','Cast.jpg','P02 Cast.rbxm','Native verification.json','Guide/index.html']]+checks
for folder in ['Blender','Guide/Previews','Sources']:
 files.extend(sorted(p for p in (root/folder).rglob('*') if p.is_file() and p.suffix.lower() in ['.blend','.jpg','.json','.csv','.png','.obj','.mtl','.jpeg','.webp']))
assert len(files)==len(set(files))
out=root.parent/'P02 Cast - Director.zip'
with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for f in files:z.write(f,'P02 Cast/'+f.relative_to(root).as_posix())
with zipfile.ZipFile(out) as z:
 assert z.testzip() is None
 for f in files:assert z.read('P02 Cast/'+f.relative_to(root).as_posix())==f.read_bytes()
 print('Checked',len(files),'files',out.stat().st_size,'bytes',sha(out))
