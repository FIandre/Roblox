"""Render the supplied FBX models for inspection in a disposable Blender 4.2 session.

blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P asset-manager/preview_genshin.py -- [ID ...] [--force]
Omit IDs to process all complete source folders. See preview_genshin_sheet.ps1 for the index.
"""
import argparse
import json
import math
from pathlib import Path
import re
import sys

import bpy
from mathutils import Vector
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent / 'Asset Library' / 'Genshin Impact'
OUT = ROOT / 'Previews'
LISTINGS = json.loads((HERE / 'genshin.json').read_text(encoding='utf-8-sig'))['listings']

# Azimuth relative to -Y, elevation, and optional representative FBX stem.
VIEWS = {
    '606769': (41, 16, None),
    '519628': (36, 13, None),
    '328740': (31, 32, 'Stormterror'),
    '588322': (35, 19, 'AllDevouringNarwhal'),
    '612947': (29, 23, 'BambooOutdoorTeaTable1'),
    '611671': (3, 20, None),
    '609610': (51, 21, None),
}


def geometry(mesh, graph):
    ob = mesh.evaluated_get(graph)
    verts = ob.data.vertices
    pts = np.empty((len(verts), 3), dtype=np.float32)
    verts.foreach_get("co", pts.ravel())
    transform = np.array(ob.matrix_world)
    return pts @ transform[:3, :3].T + transform[:3, 3]


def preview_shader(mat, light):
    """Use the authored base texture and soft directional shading for consistent thumbnails."""
    if not mat.use_nodes:
        return
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    surface = next((n for n in nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not surface:
        return
    out = next(n for n in nodes if n.type == 'OUTPUT_MATERIAL')
    base = surface.inputs['Base Color']
    emission = nodes.new('ShaderNodeEmission')
    if base.is_linked:
        links.new(base.links[0].from_socket, emission.inputs[0])
    else:
        emission.inputs[0].default_value = base.default_value
    normal = nodes.new('ShaderNodeNewGeometry')
    dot = nodes.new('ShaderNodeVectorMath')
    dot.operation = 'DOT_PRODUCT'
    links.new(normal.outputs['Normal'], dot.inputs[0])
    dot.inputs[1].default_value = light
    gain = nodes.new('ShaderNodeMath')
    gain.operation = 'MULTIPLY_ADD'
    links.new(dot.outputs['Value'], gain.inputs[0])
    gain.inputs[1].default_value = .48
    gain.inputs[2].default_value = .96
    links.new(gain.outputs[0], emission.inputs[1])
    output = emission.outputs[0]
    alpha = surface.inputs['Alpha']
    if alpha.is_linked:
        upstream = alpha.links[0].from_node
        if upstream.type == 'TEX_IMAGE' and upstream.image and upstream.image.channels == 4:
            blend = nodes.new('ShaderNodeMixShader')
            links.new(upstream.outputs['Alpha'], blend.inputs[0])
            links.new(nodes.new('ShaderNodeBsdfTransparent').outputs[0], blend.inputs[1])
            links.new(output, blend.inputs[2])
            output = blend.outputs[0]
    links.new(output, out.inputs['Surface'])


def render(key, source, output, resolution):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    az, el, _ = VIEWS.get(key, (29, 21, None))
    print(f'PREVIEW {key} {source.name}', flush=True)
    bpy.ops.import_scene.fbx(filepath=str(source), use_image_search=False, use_anim=False)
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    meshes = [o for o in scene.objects if o.type == 'MESH' and o.data.vertices]
    points = []
    names = {o.name for o in meshes}
    for o in meshes:
        # Overlaying UV alternates occupy exactly the same space. Leave them in the original files.
        alternate = re.match(r'(.+)_UV[1-9]\d*$', o.name)
        # Scenery may contain opaque proxies that coincide with the actual painted surfaces.
        proxy = re.search(r'_(ShadowMesh|Ocl)(?:$|\.)', o.name, re.I)
        if proxy or (alternate and alternate.group(1) in names):
            o.hide_render = True
            continue
        points.append(geometry(o, graph))
    if not points:
        raise ValueError(f'No visible geometry in {source}')
    pts = np.concatenate(points, axis=0)
    theta, phi = map(math.radians, (az, el))
    eye = Vector((math.sin(theta) * math.cos(phi), -math.cos(theta) * math.cos(phi), math.sin(phi)))
    camera = bpy.data.objects.new('Preview camera', bpy.data.cameras.new('Preview camera'))
    scene.collection.objects.link(camera)
    scene.camera = camera
    camera.data.type = 'ORTHO'
    rotation = (-eye).to_track_quat('-Z', 'Y')
    camera.rotation_euler = rotation.to_euler()
    rotated = pts @ np.array(rotation.to_matrix())
    low, high = rotated.min(axis=0), rotated.max(axis=0)
    print('EXTENTS',source.stem,pts.min(axis=0).round(2),pts.max(axis=0).round(2))
    radius = float(max(high - low))
    camera.location = rotation @ Vector((low + high) / 2) + eye * (radius * 3)
    camera.data.ortho_scale = float(max((high - low)[:2])) * 1.115
    camera.data.clip_start, camera.data.clip_end = radius * .01, radius * 8
    light = rotation @ Vector((-.53, .68, .52)).normalized()
    for mat in bpy.data.materials:
        preview_shader(mat, light)
    for i in bpy.data.images:
        if i.source == 'FILE' and i.users and not i.packed_file and not Path(bpy.path.abspath(i.filepath)).exists():
            raise FileNotFoundError(i.filepath)
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 4
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 0
    scene.cycles.transparent_max_bounces = 24
    scene.render.resolution_x = scene.render.resolution_y = resolution
    scene.render.resolution_percentage = 100
    scene.view_settings.view_transform = 'Standard'
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.render.filepath = str(output)
    bpy.ops.render.render(write_still=True)
    print(f'RENDERED {key}', flush=True)


def main():
    if not bpy.app.background:
        raise RuntimeError('Only use this tool in a fresh background process.')
    parser = argparse.ArgumentParser()
    parser.add_argument('ids', nargs='*')
    parser.add_argument('--force', action='store_true')
    parser.add_argument('--size', type=int, default=640)
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    (OUT / 'Variants').mkdir(parents=True, exist_ok=True)
    failures = []
    for entry in LISTINGS:
        key = entry['url'].rstrip('/').split('/')[-1]
        if args.ids and key not in args.ids:
            continue
        source = ROOT / 'Sources' / entry['section'] / key
        output = OUT / f'{key}.png'
        if not source.is_dir() or sum(p.is_file() for p in source.rglob('*')) < entry['file_count']:
            print('PENDING', key)
            if args.ids:
                failures.append(key)
            continue
        options = sorted((f for f in source.rglob('*') if f.suffix.lower() == '.fbx'),
                         key=lambda f: (-f.stat().st_size, f.name))
        if not options:
            raise ValueError(f'No FBX in {source}')
        stem = VIEWS.get(key, (None, None, None))[2]
        main_fbx = options[0] if not stem else next(f for f in options if f.stem == stem)
        for model in options:
            dest = output if model == main_fbx else OUT / 'Variants' / f'{key}-{model.stem}.png'
            if dest.is_file() and not args.force:
                continue
            try:
                render(key, model, dest, args.size)
            except Exception as exc:
                print('PREVIEW ERROR', key, model.name, repr(exc))
                failures.append(key)
    if failures:
        raise RuntimeError(f'Previews incomplete for {failures}')


if __name__ == '__main__':
    main()
