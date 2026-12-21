"""Inspect the saved file in Blender in a new process and render a front and back comparison."""
import bpy,os,json,sys,hashlib
from pathlib import Path
from mathutils import Vector
base=Path(bpy.data.filepath).resolve().parent
src=base/'Source'
gojo=base.name=='7600721691'
info=json.loads((src/'Studio.json').read_text(encoding='utf-8-sig'))
dx=info['root'][0]
s=bpy.context.scene
col=bpy.data.collections[info['name']]
meshes={o['Studio OBJ group']:o for o in col.all_objects if o.type=='MESH'}
source={}
uv=[]
corners={}
for line in (src/'OBJ/Avatar.obj').read_text().splitlines():
    if line.startswith('g '):
        g=line.split()[1]
        source[g]=[]
        corners[g]=[]
    elif line.startswith('v '):
        x,y,z=map(float,line.split()[1:4])
        source[g].append((dx-x,z,y))
    elif line.startswith('vt '):
        uv.append(tuple(map(float,line.split()[1:3])))
    elif line.startswith('f '):
        corners[g].extend(uv[int(a.split('/')[1])-1] for a in line.split()[1:])
assert set(meshes)==set(source) and len(source)==(15 if gojo else 16)
def sha(b): return hashlib.sha256(b).hexdigest()
bpy.context.view_layer.update()
stats={}
for n,o in meshes.items():
    assert len(o.data.vertices)==len(source[n])
    v=[o.matrix_world @ vert.co for vert in o.data.vertices]
    err=max((a-Vector(b)).length for a,b in zip(v,source[n]))
    if err>1e-4:
        # OBJ import can change the indexing. Check both complete point sets.
        from mathutils.kdtree import KDTree
        tree=KDTree(len(v))
        for k,p in enumerate(v): tree.insert(p,k)
        tree.balance()
        err=max(tree.find(p)[2] for p in source[n])
        assert err<1e-4,(n,err)
    assert o.data.uv_layers.active and len(o.data.uv_layers.active.data)==len(o.data.loops)
    assert len(corners[n])==len(o.data.loops)
    uv_error=max((item.uv-Vector(q)).length for item,q in zip(o.data.uv_layers.active.data,corners[n]))
    assert uv_error<1e-6,(n,uv_error)
    stats[n]={'name':o.name,'parent':o.parent.name,'max_vertex_error':err,'triangles':len(o.data.polygons),'vertices':len(v),'material':o.active_material.name,'UV corners':len(o.data.loops)}
textures={}
for im in bpy.data.images:
    if im.type!='IMAGE':continue
    assert im.packed_file and im.size[0]>0 and im.size[1]>0
    expected=sha((src/'OBJ'/im.name).read_bytes())
    assert sha(im.packed_file.data)==expected
    textures[im.name]=expected
assert len(textures)==(6 if gojo else 2)
assert len([o for o in col.all_objects if 'Studio joint' in o])==15
assert len([o for o in col.all_objects if 'Attachment' in o])==(2 if gojo else 1)
for o in col.all_objects:
    if 'Studio joint' in o:
        x,y,z=info['joints'][o['Studio name']]['position']
        assert (o.matrix_world.translation-Vector((dx-x,z,y))).length<1e-5
for n,o in meshes.items():
    expected_id=n if n.startswith('Handle') else ('Gojo' if gojo else 'Sukuna')+base.name+'1'
    assert o.active_material['Source material']==expected_id+'Mtl'
    node=next(n for n in o.active_material.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    assert node.inputs['Base Color'].links[0].from_node.image.name==expected_id+'_diff.png'
summary={'profile':info['profile'],'blender':bpy.app.version_string,'blend_sha256':sha((base/'Avatar.blend').read_bytes()),'meshes':stats,'packed_originals':textures,'max_error':max(a['max_vertex_error'] for a in stats.values()),'UV corners checked against Studio OBJ':sum(len(c) for c in corners.values())}
print('Verification',len(stats),'groups;',len(textures),'matching texture hashes. Max position difference',summary['max_error'])
(src/'Verification.json').write_text(json.dumps(summary,indent=2))
if '--render-pair' in sys.argv:
    s.render.filepath=str(base/'Preview.png')
    bpy.ops.render.render(write_still=True)
    cam=s.camera
    cam.location=(-5.75,16.5,6.6)
    cam.rotation_euler=(Vector((0,0,3.05 if gojo else 2.90))-cam.location).to_track_quat('-Z','Y').to_euler()
    s.render.filepath=str(base/'Back.png')
    bpy.ops.render.render(write_still=True)
