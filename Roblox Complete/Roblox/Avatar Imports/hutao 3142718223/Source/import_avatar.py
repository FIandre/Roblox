"""Run with Blender 4.2 --background --factory-startup --python-exit-code 1 --python import_avatar.py in its own process."""
import bpy, json, math, sys, os
from mathutils import Matrix, Vector, Quaternion
from pathlib import Path
assert bpy.app.background, "Use a new background process"
src=Path(__file__).resolve().parent
base=src.parent
info=json.loads((src/'Studio.json').read_text())
links=json.loads((src/'Attachments.json').read_text())
export=base/'Avatar.blend'
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name='hutao | R15'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.obj_import(filepath=str(src/'OBJ/Avatar.obj'),use_split_groups=True,use_split_objects=True)
pieces=list(scene.objects)
assert len(pieces)==20 and sum(len(o.data.polygons) for o in pieces)==16853
assert len(bpy.data.images)==6 and all(im.size[0] for im in bpy.data.images)
ids=['LeftHand','LeftLowerArm','LeftUpperArm','Head','RightHand','RightLowerArm','RightUpperArm','LowerTorso','UpperTorso','RightUpperLeg','RightLowerLeg','RightFoot','LeftUpperLeg','LeftLowerLeg','LeftFoot']
acc=['Walnut Hair','Accessory (Anime Girl Hat)','Accessory (Red Ghost)','Funeral Director Coat Tail','Plum Blossom Eyes']
labels=['Walnut Hair','Hutao Hat','Red Ghost','Funeral Director Coat Tail','Plum Blossom Eyes']
catalog=[14659882943,15667103032,15222447515,14722368837,14624765427]
names={f'Hutao3142718223{i+1}':n for i,n in enumerate(ids)}
names.update({f'Handle{i+1}':n for i,n in enumerate(acc)})
joint={v[0]:(k,v[1],Vector((-v[2],v[4]+15,v[3]))) for k,v in info['finalPlacement']['joints'].items()}
parts={p['name']:p for p in info['beforePlacement']['parts']}
avatar=bpy.data.collections.new('hutao 3142718223')
scene.collection.children.link(avatar)
root=bpy.data.objects.new("Avatar | hutao",None)
avatar.objects.link(root)
root.empty_display_size=.32
root['Profile']=info['profile']
root['Appearance']='R15 | 16 December 2026 | static Studio OBJ with object pivots'
root['Scale']='1 Blender unit per stud'
root['Space']='Studio (x, y, z) to Blender (-x, z + 15, y)'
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
# Leave all meshes in the exact pose authored by Studio. Rebase origins only.
bpy.context.view_layer.update()
world={key: Matrix.Rotation(math.pi,4,'Z') @ Matrix.Translation((0,-15,0)) @ obj.matrix_world for key,obj in group.items() if obj!=root}
centers={tag:world[tag] @ (sum((Vector(b) for b in o.bound_box),Vector())/8.0) for tag,o in group.items() if o!=root}
origins={'HumanoidRootPart':Vector((0,0,0))}
for tag,pos in centers.items():
    origins[tag]=joint[tag][2] if tag in joint else pos
for tag,pos in centers.items():
    o=group[tag]
    if tag in joint:
        name,parent,piv=joint[tag]
        o['Studio joint']=name
    else:
        parent=links[tag]['target'][0]
        o['Attachment']=links[tag]['attachment']
    o.data.transform(Matrix.Translation(-origins[tag]) @ world[tag])
    o.data.update()
    o.parent=group[parent]
    o.matrix_parent_inverse=Matrix.Identity(4)
    o.matrix_basis=Matrix.Translation(origins[tag]-origins[parent])
bpy.context.view_layer.update()
for obj in pieces:
    mid=obj.matrix_world @ (sum((Vector(b) for b in obj.bound_box),Vector())/8.0)
    assert (mid-centers[obj['Studio name']]).length<1e-4
for mat in list(bpy.data.materials):
    if not mat.use_nodes:continue
    tag=mat.name.removesuffix('Mtl')
    im=next((n.image for n in mat.node_tree.nodes if n.type=='TEX_IMAGE'),None)
    skin=tuple(((v/255+.055)/1.055)**2.4 for v in (234,184,146))+(1.,)
    nt=mat.node_tree
    nt.nodes.clear()
    out=nt.nodes.new('ShaderNodeOutputMaterial')
    out.location=(390,200)
    bs=nt.nodes.new('ShaderNodeBsdfPrincipled')
    bs.location=(10,200)
    bs.inputs['Roughness'].default_value=.82
    bs.inputs['Specular IOR Level'].default_value=.09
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
            nt.links.new(tex.outputs['Alpha'],bs.inputs['Alpha'])
        if tag=='Handle3':
            # The original ghost is almost uniformly bright against the character.
            light=nt.nodes.new('ShaderNodeEmission')
            light.location=(10,420)
            nt.links.new(tex.outputs['Color'],light.inputs['Color'])
            nt.links.new(light.outputs[0],out.inputs['Surface'])
            nt.nodes.remove(bs)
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
    else:
        assert tag=='Hutao31427182234'
        mat.name='Head | skin 125'
        bs.inputs['Base Color'].default_value=skin
        mat.diffuse_color=skin
    mat['Source material']=tag+'Mtl'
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
aim=Vector((-.42,.36,3.6))
cam=place('Portrait',bpy.data.cameras.new('Portrait'),(5.6,-15.8,7.25),aim)
cam.data.lens=78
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
scene.cycles.samples=12
scene.cycles.use_denoising=True
scene.cycles.max_bounces=4
scene.render.film_transparent=True
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGBA'
scene.render.resolution_x=900
scene.render.resolution_y=1320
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
        sp.region_3d.view_distance=11.7
        sp.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
        sp.region_3d.view_location=aim
        sp.region_3d.view_perspective='ORTHO'
bpy.context.view_layer.update()
print('Loaded',len(pieces),'parts |',sum(len(o.data.vertices) for o in pieces),'vertices |',sum(len(o.data.polygons) for o in pieces),'triangles')
print('Ground',min((o.matrix_world @ v.co).z for o in pieces for v in o.data.vertices))
bpy.ops.wm.save_as_mainfile(filepath=str(export),compress=True,relative_remap=False)
