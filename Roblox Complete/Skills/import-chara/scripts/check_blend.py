"""Read one Blender collection, compare source counts and packed maps. No save or render."""
from pathlib import Path
import argparse
import bpy
import hashlib
import json
import sys

def maps(tree, visited):
    if not tree or tree.as_pointer() in visited:
        return
    visited.add(tree.as_pointer())
    for n in tree.nodes:
        if n.type == 'TEX_IMAGE':
            yield n.image
        if n.type == 'GROUP':
            yield from maps(n.node_tree, visited)

def describe(objects, reference=None):
    arms = {o.name:len(o.data.bones) for o in objects if o.type=='ARMATURE'}
    meshes = {}
    textures = {}
    issues = []
    roots = [o.name for o in objects if o.parent not in objects]
    seen = set()
    for o in objects:
        if o.type!='MESH':
            continue
        m = o.data
        m.calc_loop_triangles()
        attached = o.find_armature()
        meshes[o.name] = dict(parent=o.parent.name if o.parent else None,
            armature=attached.name if attached else None, triangles=len(m.loop_triangles),
            vertices=len(m.vertices), faces=len(m.polygons), corners=len(m.loops),
            uv_layers=[l.name for l in m.uv_layers],
            active_uv_corners=len(m.uv_layers.active.data) if m.uv_layers.active else 0,
            materials=[s.material.name if s.material else None for s in o.material_slots])
        if not m.uv_layers.active or not m.polygons:
            issues.append(o.name+' missing active UV or faces')
        if not o.material_slots or any(s.material is None for s in o.material_slots):
            issues.append(o.name+' missing material')
        for sl in o.material_slots:
            if not sl.material: continue
            for im in maps(sl.material.node_tree, seen):
                if im is None:
                    issues.append(o.name+' image node has no image')
                    continue
                if im.name in textures: continue
                fp = im.packed_file
                size = list(im.size)
                textures[im.name] = dict(size=size,packed_sha256=hashlib.sha256(fp.data).hexdigest() if fp else None)
                if not fp or min(size)<=0:
                    issues.append(im.name+' missing packed data or dimensions')
    totals = {k:sum(m[k] for m in meshes.values()) for k in ('vertices','faces','triangles','corners','active_uv_corners')}
    if not meshes: issues.append('No meshes in scope')
    if len(roots)!=1: issues.append('Check root count and collection boundary')
    if reference is not None:
        if reference['status']!='checked':
            issues.append('Source OBJ has open issues')
        for s,b in [('corners','corners'),('faces','faces'),('uv_corners','active_uv_corners')]:
            if reference[s]!=totals[b]:
                issues.append(f'Source {s} {reference[s]} vs Blender {totals[b]}')
        packed = {d['packed_sha256'] for d in textures.values()}
        for p,h in reference['maps'].items():
            if h not in packed: issues.append('Source map bytes unmatched: '+p)
        if len(reference['groups'])!=len(meshes):
            issues.append('OBJ group count differs from Blender mesh count')
    return dict(blender=bpy.app.version_string, structural_status='review' if issues else 'checked',
                issues=issues, source_compared=reference is not None, armatures=arms,
                finding='Armature present, animation unverified' if arms else 'No armature in scope, inspect object hierarchy',
                roots=roots, mesh_count=len(meshes), totals=totals, textures=textures, meshes=meshes)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--collection', help='Exact collection name. Default is the current scene.')
    ap.add_argument('--obj-report',type=Path)
    ap.add_argument('--out',type=Path,required=True)
    a=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
    objects = bpy.data.collections[a.collection].all_objects if a.collection else bpy.context.scene.objects
    source = json.loads(a.obj_report.read_text(encoding='utf-8-sig')) if a.obj_report else None
    data=describe(list(objects),source)
    with a.out.open('x',encoding='utf-8') as f:
        json.dump(data,f,indent=2)
    print('IMPORT CHARA',data['structural_status'],data['finding'],data['totals'],data['issues'])

if __name__=='__main__':main()
