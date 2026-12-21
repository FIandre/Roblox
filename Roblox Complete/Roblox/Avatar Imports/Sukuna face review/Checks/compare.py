"""Static material studies on separate copies of the verified R6 source."""
import bpy,sys,struct,math,json,hashlib,shutil
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
source=root.parent/'P02 Cast'/'Blender'/'Meguna.blend'
def sha(b):return hashlib.sha256(b).hexdigest()
assert sha(source.read_bytes()).upper()=='D802B75B80646955172E2D512BC3627CC962CFDD40965D16C236890316B63E87'
out=root/'Review'
maps=out/'Textures';maps.mkdir(exist_ok=True)
packed=root.parent/'P02 Cast'/'Sources'/'Studio OBJ'/'Cast.obj'
mesh=(root/'Search/15543958530.mesh').read_bytes()
assert mesh[:13]==b'version 4.01\n'
offset=13+struct.unpack_from('<H',mesh,13)[0]
n=struct.unpack_from('<I',mesh,17)[0]
assert n==1828
native=[struct.unpack_from('<8f',mesh,offset+40*i) for i in range(n)]
g=packed.read_text().split('g Handle1\n',1)[1].split('\ng ')[0].splitlines()
uv=[tuple(map(float,line.split()[1:])) for line in g if line.startswith('vt ')]
corners=[int(atom.split('/')[1])-1 for line in g if line.startswith('f ') for atom in line.split()[1:]]
assert len(uv)==n
err=max(max(abs(1024*u-774-116*vert[6]),abs(512*(1-v)-136-112*vert[7])) for vert,(u,v) in zip(native,uv))
assert err<.0006,err
def render(s,cam,loc,target,f,dim):
 cam.location=loc
 cam.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
 cam.data.type='ORTHO'
 cam.data.ortho_scale=dim
 s.render.filepath=str(f)
 bpy.ops.render.render(write_still=True)
variants=[('Current',None,None),('Original HD',15543957823,None),('Blue smirk',18629735636,'Smirk'),('Red smirk',118145260045296,'Red'),('Red glare',89095470452180,'Sharp')]
report={}
for name,asset,key in variants:
 if '--' in sys.argv and name not in sys.argv[sys.argv.index('--')+1:]:continue
 bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False)
 bpy.context.preferences.filepaths.save_version=0
 scene=bpy.context.scene
 obj=bpy.data.objects['Meguna | Face']
 assert obj['OBJ group']=='Handle1'
 layer=obj.data.uv_layers.active
 assert len(corners)==len(layer.data)==4752
 assert len(obj.data.vertices)==1828
 assert all((Vector(uv[i])-v.uv).length<1e-6 for i,v in zip(corners,layer.data))
 if asset:
  # Retain the original sheet UVs on a second channel. First channel is active for export.
  saved=obj.data.uv_layers.new(name='P02 packed atlas',do_init=True)
  layer=obj.data.uv_layers[0]
  layer.name='Roblox native face'
  for i,p in zip(corners,layer.data):p.uv=(native[i][6],1-native[i][7])
  obj.data.uv_layers.active_index=0
  layer.active_render=True
  assert all((Vector(uv[i])-v.uv).length<1e-6 for i,v in zip(corners,saved.data))
  texsrc=root/'Search'/('15543957823.png' if key is None else 'Near/'+key+'1_diff.png')
  file=maps/(str(asset)+'.png')
  shutil.copyfile(texsrc,file)
  image=bpy.data.images.load(str(file),check_existing=False)
  image.pack()
  assert sha(image.packed_file.data)==sha(file.read_bytes())
  image.filepath='//Textures/'+file.name
  mat=obj.active_material.copy()
  obj.material_slots[0].material=mat
  mat.name='Sukuna | '+name
  tex=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
  tex.image=image
  tex.extension='EXTEND'
  tex.interpolation='Linear'
  for o in bpy.context.scene.objects:
   if o.type=='MESH' and o!=obj:assert all(v.material!=mat for v in o.material_slots)
  obj['Review face image ID']=str(asset)
  obj['Review only']='Source face 15543957823. Original saved sheet UVs on second channel.'
  obj['Source texture']='rbxassetid://'+str(asset)
  scene.name='Meguna | '+name
  bpy.context.view_layer.update()
  for area in bpy.context.screen.areas:
   if area.type=='VIEW_3D':
    sp=area.spaces.active
    sp.region_3d.view_distance=3.36
    sp.region_3d.view_location=Vector((0,0,4.56))
    sp.region_3d.view_rotation=(Vector((0,0,4.56))-Vector((1.2,-10,5.0))).to_track_quat('-Z','Y')
    sp.region_3d.view_perspective='ORTHO'
    sp.overlay.show_overlays=False
    sp.shading.type='MATERIAL'
    sp.shading.use_scene_lights=True
    sp.shading.use_scene_world=True
  fileblend=out/('Meguna - '+name+'.blend')
  bpy.ops.wm.save_as_mainfile(filepath=str(fileblend),compress=True,relative_remap=False)
  report[name]={'image':file.name,'dimensions':list(image.size),'sha256':sha(file.read_bytes()),'blend':fileblend.name,'original_uv_fit_error_pixels':err}
 s=scene
 s.render.resolution_x=750;s.render.resolution_y=750;s.render.resolution_percentage=100
 s.cycles.samples=5;s.cycles.use_denoising=True
 cam=s.camera
 render(s,cam,(1.25,-12,5.4),(0,0,4.58),out/(name+'.png'),1.94)
 s.render.resolution_x=540;s.render.resolution_y=540
 render(s,cam,(-6.75,-10,5.5),(0,0,4.63),root/'Checks/Work'/(name+' 3q.png'),2.03)
 print('REVIEWED',name,flush=True)
(root/'Checks/Variants.json').write_text(json.dumps(report,indent=2))
