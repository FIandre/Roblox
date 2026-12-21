"""Separate the original Studio OBJ into independent static source collections and pack the original maps. Blender 4.2."""
import bpy,json,sys,hashlib
from mathutils import Vector,Matrix
from pathlib import Path
assert bpy.app.background
home=Path(__file__).resolve().parents[1]
def make(item):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    name=item['name']
    export=home/'Blender'/(name+'.blend')
    groups=item['groups']
    src=home/'Sources'/('Studio OBJ/Cast.obj' if name!='Rabbits' else 'Rabbit mesh/Rabbits.obj')
    scene=bpy.context.scene
    scene.name=item['label']
    bpy.ops.wm.obj_import(filepath=str(src),use_split_groups=True,use_split_objects=True)
    pieces=[o for o in scene.objects if o.name in groups]
    assert len(pieces)==len(groups),(name,len(pieces),len(groups))
    for o in list(scene.objects):
        if o not in pieces:bpy.data.objects.remove(o,do_unlink=True)
    bpy.data.orphans_purge(do_recursive=True)
    bpy.context.view_layer.update()
    collection=bpy.data.collections.new(name+' '+item['asset'])
    scene.collection.children.link(collection)
    root=bpy.data.objects.new('Source | '+name,None)
    root.empty_display_size=.3
    collection.objects.link(root)
    root['Roblox']=item['url']
    root['Label']=item['label']
    root['Studio']=item['rig']
    root['Use']='Static source review | 18 December 2026 | 1 unit per stud'
    if name=='Rabbits':root['Texture']='Unavailable from Studio. Geometry only.'
    axis=Matrix.Diagonal((-1.0,-1.0,1.0,1.0)) @ Matrix.Translation((-item['x'],item['z'],0))
    def rebased(v):return Vector((item['x']-v[0],v[2]-item['z'],v[1]))
    joint={j[2]:j for j in item['joints']}
    body={'HumanoidRootPart':root,'RootPart':root}
    pos={root:Vector((0,0,0))}
    binds={}
    matrices={o:axis @ o.matrix_world for o in pieces}
    want={}
    mapped={}
    for o in pieces:
        key=o.name
        g=groups[key]
        # The OBJ importer drops repeated triangles in two supplementary props.
        repeats={'Biwa1':7,'Rabbitescapegeometry1':4224}.get(key,0)
        # Only vertices referenced by faces are retained. Studio includes
        # 5,307 loose source vertices in Rabbit Escape.
        loose=5307 if key=='Rabbitescapegeometry1' else 0
        assert len(o.data.polygons)==g['faces']-repeats and len(o.data.vertices)==g['vertices']-loose,key
        assert o.active_material.name==g['material']
        mapped[o.active_material]=g
        assert o.data.uv_layers.active
        o['OBJ group']=key
        o['Studio name']=g['part']
        o['Studio parent']=g['parent']
        o['Source mesh']=g['meshId']
        o['Source texture']=g['textureId']
        mat=matrices[o]
        center=mat @ (sum((Vector(b) for b in o.bound_box),Vector())/8.0)
        assert (center-rebased(g['center'])).length<.002,(o.name,center,g['center'])
        want[o]=center
        origin=center
        parent='HumanoidRootPart'
        if g['part'] in joint:
            code,parent,part,q=joint[g['part']]
            body[part]=o
            origin=rebased(q)
            o['Studio joint']=code
        elif g['part']=='Handle':
            parent='Head'
            if key in ('Handle15','Handle18','Handle24','Handle25'):parent='UpperTorso' if item['rig']=='R15' else 'Torso'
            if key in ('Handle20',):parent='LowerTorso'
            if key in ('Handle22','Handle23'):parent='LeftUpperArm' if key=='Handle22' else 'RightUpperArm'
        elif name=='Gakuganji':parent='Torso' if key=='Meshpart2' else 'Head'
        pos[o]=origin
        binds[o]=parent
        for c in list(o.users_collection):c.objects.unlink(o)
        collection.objects.link(o)
        o.name=name+' | '+g['tag']
        o.data.name=o.name
        o.data.transform(Matrix.Translation(-origin) @ mat)
        o.data.update()
    for o in pieces:
        o.parent=body[binds[o]]
        o.matrix_parent_inverse=Matrix.Identity(4)
        o.matrix_basis=Matrix.Translation(pos[o]-pos[o.parent])
    bpy.context.view_layer.update()
    for o in pieces:
        assert (o.matrix_world @ (sum((Vector(b) for b in o.bound_box),Vector())/8.0)-want[o]).length<.002
        o.select_set(False)
    bpy.context.view_layer.objects.active=root
    root.select_set(True)
    for mat,g in mapped.items():
        raw=mat.name
        nt=mat.node_tree
        nt.nodes.clear()
        out=nt.nodes.new('ShaderNodeOutputMaterial')
        out.location=(390,150)
        bs=nt.nodes.new('ShaderNodeBsdfPrincipled')
        bs.location=(20,150)
        bs.inputs['Roughness'].default_value=.86
        bs.inputs['Specular IOR Level'].default_value=.05
        nt.links.new(bs.outputs[0],out.inputs['Surface'])
        filename=g['maps'].get('map_Kd')
        if filename:
            tex=nt.nodes.new('ShaderNodeTexImage')
            tex.location=(-410,190)
            tex.width=300
            im=bpy.data.images[filename]
            im.colorspace_settings.name='sRGB'
            tex.image=im
            nt.nodes.active=tex
            nt.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
            if name=='Biwa':
                # The Studio union exports an untinted tiled wood texture.
                # Respect the diffuse coefficient in its MTL.
                factor=nt.nodes.new('ShaderNodeMixRGB')
                factor.blend_type='MULTIPLY'
                factor.inputs[0].default_value=1
                factor.inputs[2].default_value=tuple(g['kd'])+(1.0,)
                factor.location=(-200,180)
                tex.location=(-610,240)
                nt.links.new(tex.outputs['Color'],factor.inputs[1])
                nt.links.new(factor.outputs[0],bs.inputs['Base Color'])
            if filename in ('Handle19_diff.png','Handle20_diff.png'):nt.links.new(tex.outputs['Alpha'],bs.inputs['Alpha'])
            if 'map_Bump' in g['maps']:
                bump=nt.nodes.new('ShaderNodeTexImage')
                bump.location=(-700,-160)
                bump.image=bpy.data.images[g['maps']['map_Bump']]
                bump.image.colorspace_settings.name='Non-Color'
                normal=nt.nodes.new('ShaderNodeNormalMap')
                normal.location=(-340,-180)
                nt.links.new(bump.outputs[0],normal.inputs['Color'])
                nt.links.new(normal.outputs[0],bs.inputs['Normal'])
        else:
            col=tuple(g['kd'])+(1.0,) if name!='Rabbits' else (.36,.36,.36,1.0)
            bs.inputs['Base Color'].default_value=col
            mat.diffuse_color=col
        if not raw.startswith('Handle') and item['rig'] in ('R6','R15'):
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


        mat['Source material']=raw
        mat.name=name+' | '+raw
    bpy.data.orphans_purge(do_recursive=True)
    for image in list(bpy.data.images):
        if image.type!='IMAGE':continue
        image.pack()
        assert image.packed_file and image.packed_file.data==(src.parent/image.name).read_bytes()
        image.filepath='//../Sources/'+src.parent.name+'/'+image.name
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
    bounds=[o.matrix_world @ v.co for o in pieces for v in o.data.vertices]
    lo=Vector([min(v[k] for v in bounds) for k in range(3)])
    hi=Vector([max(v[k] for v in bounds) for k in range(3)])
    aim=(lo+hi)/2
    span=max(hi.z-lo.z,1.14*(hi.x-lo.x))
    scale=max(.35,span/6)
    if name=='Rabbits':scale=7.9
    if name=='Mahoraga':aim.y=-4.1
    if name=='Biwa':aim=Vector((0,0,2.65))
    cam=place('Portrait',bpy.data.cameras.new('Portrait'),aim+Vector((5.25,-16.8,3.25 if name!="Rabbits" else 10.0))*scale,aim)
    cam.data.lens=87
    scene.camera=cam
    for lightname,loc,power,size,color in [('Key',(4.5,-7,9.6),720,5,(1,.9,.84)),('Fill',(-5,-6,5.7),320,6,(.77,.86,1)),('Edge',(1.5,5,8.5),540,4,(1,.87,.78))]:
        l=bpy.data.lights.new(lightname,'AREA')
        l.energy=power*scale*scale
        l.shape='DISK'
        l.size=size*scale
        l.color=color
        place(lightname,l,aim+(Vector(loc)-Vector((0,0,3)))*scale,aim)
    scene.world=bpy.data.worlds.new('Neutral')
    scene.world.use_nodes=True
    bg=next(n for n in scene.world.node_tree.nodes if n.type=='BACKGROUND')
    bg.inputs[0].default_value=(.85,.88,.98,1)
    bg.inputs[1].default_value=.47
    scene.view_settings.view_transform='Standard'
    scene.render.engine='CYCLES'
    scene.cycles.samples=8
    scene.cycles.use_denoising=True
    scene.cycles.max_bounces=4
    scene.render.film_transparent=True
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA'
    scene.render.resolution_x=640
    scene.render.resolution_y=760
    scene.render.resolution_percentage=100
    scene.render.filepath="//"+name+".png"
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active
            sp.overlay.show_overlays=False
            sp.shading.type='MATERIAL'
            sp.shading.use_scene_lights=True
            sp.shading.use_scene_world=True
            sp.shading.studiolight_background_alpha=0
            sp.region_3d.view_distance=10.7*scale
            sp.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
            sp.region_3d.view_location=aim
            sp.region_3d.view_perspective='ORTHO'
    bpy.context.view_layer.update()
    print('Loaded',len(pieces),'parts |',sum(len(o.data.vertices) for o in pieces),'vertices |',sum(len(o.data.polygons) for o in pieces),'triangles')
    print('Ground',min((o.matrix_world @ v.co).z for o in pieces for v in o.data.vertices))
    bpy.ops.wm.save_as_mainfile(filepath=str(export),compress=True,relative_remap=False)
    print('SAVED',name,flush=True)
roster=json.loads((home/'Checks/Binding.json').read_bytes())
for item in roster:
    if '--' not in sys.argv or item['name'] in sys.argv[sys.argv.index('--')+1:]:make(item)
