from pathlib import Path
import bpy,hashlib,json,math
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()
def data(f):
 uv=[];pts=[]
 groups={}
 for line in f.read_text().splitlines():
  if line.startswith('g '):
   k=line.split()[1]
   groups[k]={'pts':{},'faces':{},'count':0}
  elif line.startswith('vt '):uv.append(tuple(map(float,line.split()[1:3])))
  elif line.startswith('v '):pts.append(tuple(map(float,line.split()[1:4])))
  elif line.startswith('f '):
   g=groups[k];ids=[];tri={}
   for pair in line.split()[1:]:
    i,j,*_=map(int,pair.split('/'))
    g['pts'][i]=pts[i-1]
    tri[i]=uv[j-1]
    ids.append(i)
   g['count']+=1
   g['faces'].setdefault(tuple(sorted(ids)),[]).append(tri)
 return groups
sources=data(root/'Sources/Studio OBJ/Cast.obj')
sources.update(data(root/'Sources/Rabbit mesh/Rabbits.obj'))
roles=json.loads((root/'Checks/Binding.json').read_bytes())
rep={}
bpy.ops.wm.read_factory_settings(use_empty=True)
for d in roles:
 name=d['name']
 f=root/'Blender'/(name+'.blend')
 sel=name+' '+d['asset']
 with bpy.data.libraries.load(str(f),link=False) as (a,b):
  assert sel in a.collections
  b.collections=[sel]
 col=b.collections[0]
 bpy.context.scene.collection.children.link(col)
 bpy.context.view_layer.update()
 objs={o['OBJ group']:o for o in col.all_objects if o.type=='MESH'}
 assert set(objs)==set(d['groups'])
 tex={};me=0.;ue=0.;nv=0;nf=0;reps=0
 for k,o in objs.items():
  item=d['groups'][k]
  mat=o.active_material
  assert mat['Source material']==item['material']
  for n in mat.node_tree.nodes:
   if n.type=='TEX_IMAGE':
    t=n.image
    assert t.library is None and t.packed_file and t.size[0]
    png=Path(t.filepath).name
    assert sha(t.packed_file.data)==sha((root/'Sources/Studio OBJ'/png).read_bytes())
    tex[png]=sha(t.packed_file.data)
  g=sources[k]
  idx=sorted(g['pts'])
  assert len(g['pts'])==len(o.data.vertices)
  assert len(g['faces'])==len(o.data.polygons)
  reps+=g['count']-len(g['faces'])
  assert o.library is None
  nv+=len(idx);nf+=len(g['faces'])
  coords=[o.matrix_world @ p.co for p in o.data.vertices]
  for i,w in enumerate(coords):
   x,y,z=g['pts'][idx[i]];q=Vector((d['x']-x,z-80,y))
   e=(w-q).length
   assert e<.0001,(name,k,i,e)
   me=max(e,me)
  uv=o.data.uv_layers.active.data
  for tri in o.data.polygons:
   ids=[idx[v] for v in tri.vertices]
   matches=g['faces'][tuple(sorted(ids))]
   err=min(max((uv[h].uv-Vector(candidate[vi])).length for vi,h in zip(ids,tri.loop_indices)) for candidate in matches)
   assert err<1e-5,(k,err)
   ue=max(ue,err)
 for g in d['groups'].values():
  if 'map_Kd' in g['maps']:assert g['maps']['map_Kd'] in tex
 assert name in ('Biwa','Rabbits') or reps==0
 assert all(o.library==None for o in col.all_objects)
 report={'file':f.name,'collection':sel,'sha256':sha(f.read_bytes()),'mesh_groups':len(objs),'vertices':nv,'triangles':nf,'repeated_faces_removed':reps,'max_position_difference_studs':me,'max_uv_difference':ue,'packed_png_sha256':tex}
 print('PASS',name,len(objs),nv,nf,reps,len(tex),me,ue,flush=True)
 rep[name]=report
assert len(rep)==13
print('Loaded all collections simultaneously')
(root/'Checks'/('Verification '+bpy.app.version_string+'.json')).write_text(json.dumps(rep,indent=2))
