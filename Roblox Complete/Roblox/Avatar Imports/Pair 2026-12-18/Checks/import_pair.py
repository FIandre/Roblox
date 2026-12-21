"""In a fresh Blender 4.2 background process, run --python import_pair.py -- <ID>."""
import bpy, json, math, sys
from mathutils import Matrix,Vector
from pathlib import Path
assert bpy.app.background
uid=sys.argv[-1]
assert uid in ('7600721691','10149751091')
base=Path(__file__).resolve().parents[2]/uid
src=base/'Source'
info=json.loads((src/'Studio.json').read_text(encoding='utf-8-sig'))
name=info['name'].split()[0]
x=info['root'][0]
gojo=name=='GOJO'
links=info['attachments']
export=base/'Avatar.blend'
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name=name+' | R15'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.obj_import(filepath=str(src/'OBJ/Avatar.obj'),use_split_groups=True,use_split_objects=True)
pieces=list(scene.objects)
assert len(pieces)==(15 if gojo else 16) and sum(len(o.data.polygons) for o in pieces)==(11966 if gojo else 9002)
ids='Head RightUpperLeg LowerTorso RightLowerLeg RightFoot LeftUpperLeg UpperTorso LeftLowerLeg LeftFoot'.split()
if not gojo:ids+=['RightUpperArm','LeftUpperArm']
ids+='RightLowerArm LeftLowerArm RightHand LeftHand'.split()
acc=(['Accessory (dakiapoco)','Accessory (Generated Accessory)'] if gojo else ['Accessory (Meshes/sukwina ultimate head VECTOR neww)'])
labels=(['Gojo | hair and face','Gojo Haori'] if gojo else ['Sukuna | hair, face and scarf'])
catalog=([110686884087484,94429574434499] if gojo else [140386239203240])
names={f'{name.title()}{uid}{i+1}':n for i,n in enumerate(ids)}
names.update({f'Handle{i+1}':n for i,n in enumerate(acc)})
def pivot(p):return Vector((x-p[0],p[2],p[1]))
joint={k:(v['joint'],v['parent'],pivot(v['position'])) for k,v in info['joints'].items()}
parts=info['parts']
avatar=bpy.data.collections.new(info['name'])
scene.collection.children.link(avatar)
root=bpy.data.objects.new("Avatar | "+name,None)
avatar.objects.link(root)
root.empty_display_size=.32
root['Profile']=info['profile']
root['Appearance']='R15 | 18 December 2026 | static Studio export with object pivots'
root['Scale']='1 Blender unit per stud'
root['Space']=f'Studio (x, y, z) to Blender ({x} - x, z, y)'
if gojo:root['Haori']='Keep the wrapped jacket on. Studio removes covered geometry. Use native RBXM for changes.'
group={'HumanoidRootPart':root}
for o in pieces:
    raw=o.name
    tag=names[raw]
    group[tag]=o
    p=parts[tag]
    for coll in list(o.users_collection):
        coll.objects.unlink(o)
    avatar.objects.link(o)
    o['Studio OBJ group']=raw
    o['Studio name']=tag
    o['Mesh ID']=p['mesh']
    if p['texture']:o['Texture ID']=p['texture']
    if tag in acc:
        idx=acc.index(tag)
        o.name=labels[idx]
        o['Catalog ID']=str(catalog[idx])
    else:o.name=tag
    o.data.name=o.name

# Preserve the pose, localize the origin and align the front with Blender -Y.
bpy.context.view_layer.update()
axis=Matrix.Diagonal((-1.0,-1.0,1.0,1.0)) @ Matrix.Translation((-x,0,0))
world={key:axis @ obj.matrix_world for key,obj in group.items() if obj!=root}
centers={tag:world[tag] @ (sum((Vector(b) for b in o.bound_box),Vector())/8.0) for tag,o in group.items() if o!=root}
origins={'HumanoidRootPart':Vector((0,0,0))}
origins.update({key:item[2] for key,item in joint.items()})
origins.update({tag:centers[tag] for tag in acc})
for tag in set(joint)-set(group):
    assert gojo and tag in ('RightUpperArm','LeftUpperArm')
    o=bpy.data.objects.new(tag,None)
    avatar.objects.link(o)
    group[tag]=o
    o.empty_display_size=.1
    o['Studio name']=tag
    o['Export']='Pivot only. Full upper arm is covered by the layered haori.'
for tag,o in group.items():
    if o==root:continue
    if tag in joint:
        key,parent,loc=joint[tag]
        o['Studio joint']=key
    else:
        parent=links[tag]['parent']
        o['Attachment']=links[tag]['attachment']
        o['Layered']=links[tag]['layered']
    if o.type=='MESH':
        o.data.transform(Matrix.Translation(-origins[tag]) @ world[tag])
        o.data.update()
    o.parent=group[parent]
    o.matrix_parent_inverse=Matrix.Identity(4)
    o.matrix_basis=Matrix.Translation(origins[tag]-origins[parent])
bpy.context.view_layer.update()
for obj in pieces:
    mid=obj.matrix_world @ (sum((Vector(b) for b in obj.bound_box),Vector())/8.0)
    assert (mid-centers[obj['Studio name']]).length<1e-4
for path in (src/'OBJ').glob('*.png'):
    im=bpy.data.images.get(path.name) or bpy.data.images.load(str(path))
    im.colorspace_settings.name='sRGB' if '_diff' in path.name else 'Non-Color'
    assert im.size[0]>0
    im.use_fake_user=True
for mat in list(bpy.data.materials):
    if not mat.use_nodes:continue
    tag=mat.name.removesuffix('Mtl')
    im=bpy.data.images[tag+'_diff.png']
    nt=mat.node_tree
    nt.nodes.clear()
    out=nt.nodes.new('ShaderNodeOutputMaterial')
    out.location=(390,200)
    bs=nt.nodes.new('ShaderNodeBsdfPrincipled')
    bs.location=(10,200)
    bs.inputs['Roughness'].default_value=.86
    bs.inputs['Specular IOR Level'].default_value=.05
    nt.links.new(bs.outputs[0],out.inputs['Surface'])
    if im:
        mat.name=(labels[int(tag[-1])-1] if tag.startswith('Handle') else 'Outfit and skin')
        tex=nt.nodes.new('ShaderNodeTexImage')
        tex.image=im
        tex.location=(-420,225)
        tex.width=325
        tex.interpolation='Linear'
        nt.nodes.active=tex
        nt.links.new(tex.outputs['Color'],bs.inputs['Base Color'])

        if tag=='Handle2':
            normal=nt.nodes.new('ShaderNodeTexImage')
            normal.image=bpy.data.images['Handle2_nmap.png']
            normal.location=(-660,-120)
            convert=nt.nodes.new('ShaderNodeNormalMap')
            convert.location=(-305,-120)
            nt.links.new(normal.outputs['Color'],convert.inputs['Color'])
            nt.links.new(convert.outputs['Normal'],bs.inputs['Normal'])
        if mat.name=='Outfit and skin':
            # Let light past surfaces coincident within a small fraction of one stud.
            path=nt.nodes.new('ShaderNodeLightPath')
            path.location=(-720,-210)
            near=nt.nodes.new('ShaderNodeMath')
            near.operation='LESS_THAN'
            near.inputs[1].default_value=.003
            near.location=(-470,-250)
            nt.links.new(path.outputs['Ray Length'],near.inputs[0])
            mask=nt.nodes.new('ShaderNodeMath')
            mask.operation='GREATER_THAN'
            mask.location=(-230,-220)
            nt.links.new(near.outputs[0],mask.inputs[0])
            nt.links.new(path.outputs['Is Camera Ray'],mask.inputs[1])
            clear=nt.nodes.new('ShaderNodeBsdfTransparent')
            clear.location=(370,-140)
            mix=nt.nodes.new('ShaderNodeMixShader')
            mix.location=(620,220)
            nt.links.new(mask.outputs[0],mix.inputs[0])
            nt.links.new(bs.outputs[0],mix.inputs[1])
            nt.links.new(clear.outputs[0],mix.inputs[2])
            out.location=(860,220)
            nt.links.new(mix.outputs[0],out.inputs[0])

    mat['Source material']=tag+'Mtl'
    mat.name=name+' | '+mat.name
for im in bpy.data.images:
    im.pack()
    im.filepath='//Source/OBJ/'+im.name
    assert im.packed_file
for obj in bpy.context.selected_objects: obj.select_set(False)
bpy.context.view_layer.objects.active=root
root.select_set(True)
# Separate optional inspection camera and lighting from the reusable collection.
stage=bpy.data.collections.new('Preview | camera and lights')
scene.collection.children.link(stage)
def place(name,data,loc,look):
    o=bpy.data.objects.new(name,data)
    stage.objects.link(o)
    o.location=loc
    o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    o.hide_set(True)
    return o
aim=Vector((0,0,3.05 if gojo else 2.90))
cam=place('Portrait',bpy.data.cameras.new('Portrait'),(5.75,-16.5,6.6),aim)
cam.data.lens=87
scene.camera=cam
for name,loc,power,size,color in [('Key',(4.5,-7,9.6),720,5,(1,.9,.84)),('Fill',(-5,-6,5.7),320,6,(.77,.86,1)),('Edge',(1.5,5,8.5),540,4,(1,.87,.78))]:
    l=bpy.data.lights.new(name,'AREA')
    l.energy=power
    l.shape='DISK'
    l.size=size
    l.color=color
    place(name,l,loc,(0,0,3.8))
scene.world=bpy.data.worlds.new('Neutral')
scene.world.use_nodes=True
bg=next(n for n in scene.world.node_tree.nodes if n.type=='BACKGROUND')
bg.inputs[0].default_value=(.85,.88,.98,1)
bg.inputs[1].default_value=.47
scene.view_settings.view_transform='Standard'
scene.render.engine='CYCLES'
scene.cycles.samples=10
scene.cycles.use_denoising=True
scene.cycles.max_bounces=4
scene.render.film_transparent=True
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGBA'
scene.render.resolution_x=960
scene.render.resolution_y=1160
scene.render.resolution_percentage=100
scene.render.filepath='//Portrait.png'
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        sp=area.spaces.active
        sp.overlay.show_overlays=False
        sp.shading.type='MATERIAL'
        sp.shading.use_scene_lights=True
        sp.shading.use_scene_world=True
        sp.shading.studiolight_background_alpha=0
        sp.region_3d.view_distance=10.0
        sp.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
        sp.region_3d.view_location=aim
        sp.region_3d.view_perspective='ORTHO'
bpy.context.view_layer.update()
print('Loaded',len(pieces),'parts |',sum(len(o.data.vertices) for o in pieces),'vertices |',sum(len(o.data.polygons) for o in pieces),'triangles')
print('Ground',min((o.matrix_world @ v.co).z for o in pieces for v in o.data.vertices))
bpy.ops.wm.save_as_mainfile(filepath=str(export),compress=True,relative_remap=False)
