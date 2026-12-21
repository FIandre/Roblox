"""Blender 4.2 background catalog renderer. No writes to source files or preferences.
Pass -- [batch numbers] [--size 960] [--force]. Stage 30 uses existing shot proofs.
"""
import bpy, sys, math, json, argparse, hashlib
from pathlib import Path
from mathutils import Vector
import numpy as np

HOME=Path(__file__).resolve().parent
ROOT=HOME.parent
DEST=ROOT/'Asset Library'/'Previews'/'v01'
VIEWS={1:(20,10),2:(18,10),3:(18,10),4:(18,10),5:(18,10),6:(18,10),
       7:(28,27),8:(24,22),9:(36,32),10:(76,8),11:(-4,1),12:(9,4),
       13:(28,45),14:(28,45),15:(26,19),16:(37,23),17:(20,31),18:(0,73),
       19:(12,13),20:(8,12),21:(9,11),22:(-29,21),23:(22,27),24:(22,27),
       25:(-12,14),26:(16,22),27:(17,25),28:(17,25),29:(17,25),31:(26,32),
       32:(180,48),33:(170,16),34:(23,19),35:(23,19),43:(24,12),44:(8,4)}
ROOMS={7:((0,-19,8),(0,8,5),20),17:((-5.85,-74,10),(-5.85,-28,3),23),
       25:((-3,8,5),(0,-3,4),20),26:((1.7,4,5.8),(-.5,13,2.4),19),
       **{j:((1.5,3.4,5.9),(1.5,12.5,2.4),18) for j in (27,28,29)}}

def load_source(p):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if p.suffix=='.glb':
        bpy.ops.import_scene.gltf(filepath=str(p))
    elif p.suffix=='.obj':
        bpy.ops.wm.obj_import(filepath=str(p),forward_axis='NEGATIVE_Z',up_axis='Y')
        mat=bpy.data.materials.new('Catalog texture')
        mat.use_nodes=True
        bsdf=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        tex=mat.node_tree.nodes.new('ShaderNodeTexImage')
        tex.image=bpy.data.images.load(str(p.with_suffix('.png')))
        mat.node_tree.links.new(tex.outputs[0],bsdf.inputs['Base Color'])
        for ob in bpy.context.scene.objects:
            if ob.type=='MESH':
                ob.data.materials.clear()
                ob.data.materials.append(mat)
    elif p.suffix=='.fbx':
        bpy.ops.import_scene.fbx(filepath=str(p),use_anim=False)
    else:
        raise ValueError(p)

def render(row,args):
    i=row['i']
    p=ROOT/row['path']
    out=DEST/f'{i:02}.png'
    if i==30 or (out.exists() and not args.force):
        return
    load_source(p)
    sc=bpy.context.scene
    hidden=[]
    if i in (18,19,21):
        hidden=['Cube']
    if i==43:
        hidden=[o.name for o in sc.objects if o.name.endswith(('_Att','_OuterCage'))]
    if i in (33,35):
        for o in sc.objects:
            if o.type=='MESH':
                for uv in o.data.uv_layers.active.data:
                    uv.uv.y=1-uv.uv.y
    if i==32:
        for ob in sc.objects:
            j=['burger_full','burger_bite1','burger_bite2','burger_bite3'].index(ob.name)
            ob.location=Vector((.77-1.54*(j%2),-.88+1.76*(j//2),0))
    for name in hidden:
        sc.objects[name].hide_render=True
    bpy.context.view_layer.update()
    meshes=[o for o in sc.objects if o.type=='MESH' and not o.hide_render and o.data.vertices]
    points=[]
    for ob in meshes:
        verts=np.empty((len(ob.data.vertices),3),np.float32)
        ob.data.vertices.foreach_get('co',verts.ravel())
        mat=np.array(ob.matrix_world)
        points.append(verts@mat[:3,:3].T+mat[:3,3])
    pts=np.concatenate(points)
    az,el=VIEWS.get(i,(160,16))
    if i==43:
        head=sc.objects['Head_Geo'].active_material
        alpha=next(n for n in head.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Alpha']
        for link in list(alpha.links):
            head.node_tree.links.remove(link)
        alpha.default_value=1
    a,e=map(math.radians,(az,el))
    direction=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
    cam=bpy.data.objects.new('Preview camera',bpy.data.cameras.new('Orthographic'))
    sc.collection.objects.link(cam)
    sc.camera=cam
    cam.data.type='ORTHO'
    rot=direction.to_track_quat('Z','Y')
    cam.rotation_euler=rot.to_euler()
    view=pts@np.array(rot.to_matrix())
    lo,hi=view.min(axis=0),view.max(axis=0)
    scale=max((hi-lo)[:2])*1.15
    cam.data.ortho_scale=scale
    cam.location=rot@Vector((lo+hi)*.5)+direction*(scale+hi[2]-lo[2])
    cam.data.clip_start=scale*.0001
    cam.data.clip_end=scale*5+(hi[2]-lo[2])*3
    if i in ROOMS:
        pos,target,lens=ROOMS[i]
        cam.data.type='PERSP'
        cam.location=pos
        cam.data.lens=lens
        cam.data.clip_start=.03
        rot=(Vector(pos)-Vector(target)).to_track_quat('Z','Y')
        cam.rotation_euler=rot.to_euler()
        for k,f in enumerate((.21,.79)):
            lamp=bpy.data.lights.new('Interior softbox','POINT')
            lamp.energy={17:3400,7:2800,25:430,27:1050}.get(i,620)
            lamp.shadow_soft_size=2.1
            lamp.color=(1,.94,.86) if k==0 else (.84,.92,1)
            obj=bpy.data.objects.new(lamp.name,lamp)
            sc.collection.objects.link(obj)
            obj.location=Vector(pos).lerp(Vector(target),f)
            obj.location.z={17:12,7:11}.get(i,6.75)
    if i==31:
        cam.data.ortho_scale=220
    if i==10:
        cam.data.ortho_scale=39
    if i==44:
        cam.rotation_euler.rotate_axis('Z',-.68)
        cam.data.ortho_scale=6.0
    sc.world=bpy.data.worlds.new('Ambient')
    sc.world.color=(.65,.71,.84)
    for vec,power,col in [((-.7,.95,1),2.15,(1,.92,.8)),((1,.8,-1),1.55,(.77,.88,1))]:
        light=bpy.data.lights.new('Soft sun','SUN')
        light.energy=power
        light.angle=.32
        light.color=col
        obj=bpy.data.objects.new(light.name,light)
        sc.collection.objects.link(obj)
        obj.rotation_euler=(rot@Vector(vec)).to_track_quat('Z','Y').to_euler()
    sc.render.engine='CYCLES'
    sc.cycles.samples=3 if args.size<600 else 6
    sc.cycles.max_bounces=3
    sc.cycles.use_denoising=True
    sc.render.resolution_x=sc.render.resolution_y=args.size
    sc.render.resolution_percentage=100
    sc.render.film_transparent=True
    if i==8:
        sc.world.color=(.023,.053,.105)
        sc.render.film_transparent=False
    if i in ROOMS and args.size>=600:
        sc.cycles.samples=10
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='Standard'
    sc.render.filepath=str(out)
    print('RENDER',i,row['name'],len(meshes),pts.min(axis=0),pts.max(axis=0),flush=True)
    bpy.ops.render.render(write_still=True)
    stats=dict(row,source_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
               preview_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),
               meshes=len(meshes),triangles=sum(len(o.data.loop_triangles) for o in meshes),
               materials=len(bpy.data.materials),images=[im.name for im in bpy.data.images if im.source=='FILE'],
               hidden=hidden,view=ROOMS.get(i,[az,el]),size=args.size,renderer=bpy.app.version_string)
    out.with_suffix('.json').write_text(json.dumps(stats,indent=2),encoding='utf8')

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('ids',type=int,nargs='*')
    ap.add_argument('--size',type=int,default=960)
    ap.add_argument('--force',action='store_true')
    args=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
    DEST.mkdir(exist_ok=True,parents=True)
    for r in json.loads((HOME/'preview-batch-01.json').read_text(encoding='utf8')):
        if not args.ids or r['i'] in args.ids:
            render(r,args)
