"""Load both avatar collections in a new scene. Test packed image identity after Blender resolves any name collisions."""
from pathlib import Path
import bpy,hashlib,json,tempfile,shutil
bpy.ops.wm.read_factory_settings(use_empty=True)
home=Path(__file__).resolve().parents[2]
report={}
temp=tempfile.TemporaryDirectory()
work=Path(temp.name)
for uid in ('7600721691','10149751091'):
    base=home/uid
    data=json.loads((base/'Source/Studio.json').read_text(encoding='utf-8-sig'))
    key=data['name']
    title=key.split()[0]
    scratch=work/(uid+'.blend')
    shutil.copyfile(base/'Avatar.blend',scratch)
    with bpy.data.libraries.load(str(scratch),link=False) as (source,target):
        assert key in source.collections
        target.collections=[key]
    collection=target.collections[0]
    bpy.context.scene.collection.children.link(collection)
    objs=list(collection.all_objects)
    root=next(o for o in objs if o.name=='Avatar | '+title)
    assert all(o==root or o.parent in objs for o in objs)
    assert all(o.type in ['MESH','EMPTY'] for o in objs)
    assert len([o for o in objs if o.type=='MESH'])==(15 if title=='GOJO' else 16)
    root.location.x=(-3 if title=='GOJO' else 3)
    bpy.context.view_layer.update()
    hashes={}
    for o in objs:
        if o.type!='MESH':continue
        assert abs(o.matrix_world.translation.x-root.location.x)<3
        material=o.active_material
        png=material['Source material'].removesuffix('Mtl')+'_diff.png'
        sha=hashlib.sha256((base/'Source/OBJ'/png).read_bytes()).hexdigest()
        node=next(t for t in material.node_tree.nodes if t.type=='BSDF_PRINCIPLED')
        texture=node.inputs['Base Color'].links[0].from_node.image
        assert texture.packed_file and sha==hashlib.sha256(texture.packed_file.data).hexdigest()
        hashes[png]=sha
    report[key]={'meshes':sum(o.type=='MESH' for o in objs),'root':root.name,'diffuse':hashes}
print(len(bpy.context.scene.objects),'scene objects,', [(lib.filepath,lib.users) for lib in bpy.data.libraries])
assert len(bpy.context.scene.objects)==35
for blocks in (bpy.data.objects,bpy.data.meshes,bpy.data.images,bpy.data.materials,bpy.data.collections):
    assert all(item.library is None for item in blocks)
# The append operation retains transient source library metadata. Save, then
# reopen in isolation after the input copies are no longer available.
dest=work/'test.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
for uid in ('7600721691','10149751091'):
    (work/(uid+'.blend')).unlink()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath=str(dest),load_ui=False)
print('Libraries after reopen:',list(bpy.data.libraries))
assert len(bpy.context.scene.objects)==35
for key,entry in report.items():
    assert bpy.data.objects[entry['root']].library is None
    for obj in bpy.data.collections[key].all_objects:
        if obj.type!='MESH':continue
        mat=obj.active_material
        node=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        tex=node.inputs['Base Color'].links[0].from_node.image
        assert tex.packed_file and tex.size[0]>0 and tex.library is None
        assert hashlib.sha256(tex.packed_file.data).hexdigest()==entry['diffuse'][mat['Source material'].removesuffix('Mtl')+'_diff.png']
bpy.ops.wm.read_factory_settings(use_empty=True)
temp.cleanup()
version=bpy.app.version_string
print('Verified collection append in',version, list(report))
Path(__file__).with_name('Append '+version+'.json').write_text(json.dumps(report,indent=2))
