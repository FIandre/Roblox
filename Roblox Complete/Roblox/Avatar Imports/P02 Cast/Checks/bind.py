from pathlib import Path
import math,json,re
base=Path(__file__).resolve().parents[1]
roster=json.loads((base/'Sources/Studio.json').read_bytes())
for d in roster:d['groups']={}
for src in ('Studio OBJ/Cast','Rabbit mesh/Rabbits'):
 obj=base/'Sources'/src
 mtls={}
 for m in obj.with_suffix('.mtl').read_text().split('newmtl ')[1:]:
  fields={r.split()[0]:r.split()[1:] for r in m.splitlines() if r}
  mtls[m.splitlines()[0].strip()]={'kd':[float(v) for v in fields['Kd']],'maps':{k:v[0] for k,v in fields.items() if k.startswith('map_')}}
 groups={}
 for line in obj.with_suffix('.obj').read_text().splitlines():
  if line.startswith('g '):key=line.split()[1];cur=groups[key]={'v':[],'f':0}
  elif line.startswith('v '):cur['v'].append([float(c) for c in line.split()[1:4]])
  elif line.startswith('usemtl '):cur['mat']=line.split()[1]
  elif line.startswith('f '):cur['f']+=1
 for k,group in groups.items():
  cs=[(min(q)+max(q))/2 for q in zip(*group['v'])]
  d=min(roster,key=lambda o:abs(o['x']-cs[0]))
  entry={'center':cs,'faces':group['f'],'vertices':len(group['v']),'material':group['mat'],**mtls[group['mat']]}
  if d['name']=='Rabbits':entry['maps']={}
  d['groups'][k]=entry
for d in roster:
 handles=[p for p in d['parts'] if p['name']=='Handle']
 parts=[p for p in d['parts'] if p['transparency']<1]
 assert len(parts)==len(d['groups']),(d['name'],len(parts),len(d['groups']))
 for key,g in d['groups'].items():
  candidates=[p for p in parts if (p['name']=='Handle')==(key.startswith('Handle'))]
  def dist(p):return math.dist(p['cf'][:3],g['center'])
  part=min(candidates,key=dist);parts.remove(part)
  g['part']=part['name'];g['parent']=part['parent']
  if dist(part)>.22:print('offset',key,part['name'],dist(part))
  if key.startswith('Handle'):
   g['tag']={'Handle1':'Face','Handle2':'Adaptation wheel','Handle3':'Hair','Handle20':'Waist','Handle21':'Antlers','Handle22':'Left shoulder','Handle23':'Right shoulder','Handle24':'Collar','Handle25':'Uniform','Handle26':'Ears','Handle27':'Hair','Handle28':'Face'}.get(key,part['parent'])
  else:g['tag']=part['name']
  if d['name']=='Gakuganji' and key.startswith('Meshpart'):g['tag']='Face' if key=='Meshpart1' else 'Case'
  if d['name']=='Mahoraga' and 'feilun' in key:g['tag']='Adaptation wheel'
  g['meshId']=part['mesh'];g['textureId']=part['texture']
 print(d['name'],len(d['groups']),sum(g['faces'] for g in d['groups'].values()))
(base/'Checks/Binding.json').write_text(json.dumps(roster,indent=2))
