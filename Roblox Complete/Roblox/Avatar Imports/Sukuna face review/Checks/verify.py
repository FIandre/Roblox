"""Reopen the portable review files and compare against the P02 cast."""
from pathlib import Path
import bpy,hashlib,json
here=Path(__file__).resolve().parent
out=here.parent/'Review'
source=here.parents[1]/'P02 Cast/Blender/Meguna.blend'
def sha(b):return hashlib.sha256(b).hexdigest()
assert sha(source.read_bytes()).upper()=='D802B75B80646955172E2D512BC3627CC962CFDD40965D16C236890316B63E87'
def open_model(path):
 bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
 objects={}
 for o in bpy.context.scene.objects:
  if o.type!='MESH':continue
  m=o.data
  records=[(tuple(v.co) for v in m.vertices),(v.vertex_index for v in m.loops),((p.loop_start,p.loop_total) for p in m.polygons)]
  geom=[sha(repr(tuple(r)).encode()) for r in records]
  geometry=(o.parent.name if o.parent else None,tuple(tuple(r) for r in o.matrix_world),geom)
  uvs=[tuple(tuple(v.uv) for v in l.data) for l in m.uv_layers]
  mats=[(slot.material.name,[(t.image.name,sha(t.image.packed_file.data)) for t in slot.material.node_tree.nodes if t.type=='TEX_IMAGE' and t.image]) for slot in o.material_slots if slot.material and slot.material.use_nodes]
  objects[o.name]=(geometry,uvs,mats)
 return objects
original=open_model(source)
face='Meguna | Face'
print('Source meshes',list(original))
report={}
for name,variant in json.loads((here/'Variants.json').read_bytes()).items():
 p=out/variant['blend']
 checked=open_model(p)
 assert set(checked)==set(original)
 for o,rec in original.items():
  assert rec[0]==checked[o][0],o
  if o!=face:assert rec==checked[o],o
 assert checked[face][1][1]==original[face][1][0]
 o=bpy.data.objects[face]
 assert o.data.uv_layers.active_index==0 and o.data.uv_layers[0].active_render
 assert o.data.uv_layers[0].name=='Roblox native face'
 error=max(max(abs(1024*u-774-116*U),abs(512*(1-v)-136-112*(1-V))) for (u,v),(U,V) in zip(checked[face][1][1],checked[face][1][0]))
 assert error < .001,error
 mat=o.active_material
 assert mat.users==1 and mat.name=='Sukuna | '+name
 tex=next(t for t in mat.node_tree.nodes if t.type=='TEX_IMAGE')
 assert tex.outputs['Color'].is_linked
 im=tex.image
 assert im.packed_file and sha(im.packed_file.data)==variant['sha256']==sha((out/'Textures'/variant['image']).read_bytes())
 assert im.colorspace_settings.name=='sRGB'
 assert list(im.size)==variant['dimensions']
 report[name]={'verified_in':bpy.app.version_string,'meshes_checked':len(original),'all_geometry_and_transforms_match':True,'all_nonface_maps_and_uvs_match':True,'source_uvs_retained':True,'max_atlas_pixel_error':error,'embedded_image':im.name,'dimensions':list(im.size),'blend_sha256':sha(p.read_bytes())}
 print('OK',name,list(im.size))
(here/('Verified '+bpy.app.version_string+'.json')).write_text(json.dumps(report,indent=2))
