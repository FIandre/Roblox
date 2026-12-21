"""Prepare a Blender 4.2 file for manual retopology in a background process."""

import argparse
import os
from pathlib import Path
import sys
import tempfile

import bpy
from mathutils import Matrix, Vector
import numpy as np


def read_surface(path, name):
    if path.suffix.lower() == ".blend":
        bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    elif path.suffix.lower() in {".glb", ".gltf"}:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=str(path))
    else:
        raise ValueError("Use a .blend, .glb or .gltf reference.")

    candidates = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    matches = [o for o in candidates if name is None or o.name == name]
    if len(matches) != 1:
        names = ", ".join(repr(o.name) for o in candidates) or "(no mesh objects)"
        raise ValueError(f"Choose one mesh with --object. Available meshes include {names}")

    obj = matches[0].evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = obj.data
    if not mesh.polygons:
        raise ValueError("The reference needs a surface with faces.")

    # Keep only the evaluated geometry. No source scripts, materials or rigs are copied.
    points = np.empty((len(mesh.vertices), 3), np.float32)
    corners = np.empty(len(mesh.loops), np.int32)
    starts = np.empty(len(mesh.polygons), np.int32)
    mesh.vertices.foreach_get("co", points.ravel())
    mesh.loops.foreach_get("vertex_index", corners)
    mesh.polygons.foreach_get("loop_start", starts)

    # Bake scale and any shear before setting a fresh origin for both meshes.
    world = obj.matrix_world.copy()
    rotation = world.to_quaternion().to_matrix()
    linear = rotation.transposed() @ world.to_3x3()
    points = points @ np.asarray(linear, dtype=np.float32).T
    if not np.isfinite(points).all():
        raise ValueError("The reference contains non-finite coordinates.")
    center = Vector((points.min(axis=0) + points.max(axis=0)) * 0.5)
    points -= np.asarray(center)
    placement = Matrix.Translation(world.translation + rotation @ center) @ rotation.to_4x4()
    return points, corners, starts, placement, linear.determinant() < 0


def new_mesh(name, placement):
    obj = bpy.data.objects.new(name, bpy.data.meshes.new(name))
    bpy.context.scene.collection.objects.link(obj)
    obj.matrix_world = placement
    return obj


def visible_seed(ref, size, span):
    # Try the front, top and side. A hole through all three views needs a face-based ray.
    point = Vector((size.x * 0.13, 0, 0))
    for axis in ((0, 1, 0), (0, 0, -1), (-1, 0, 0)):
        direction = Vector(axis)
        hit, seed, _, _ = ref.ray_cast(point - direction * (2 * span), direction)
        if hit:
            return seed, direction
    ref.data.calc_loop_triangles()
    tri = max(ref.data.loop_triangles, key=lambda t: t.area)
    if tri.area <= 0:
        raise ValueError("The reference contains only degenerate faces.")
    point = sum((ref.data.vertices[i].co for i in tri.vertices), Vector()) / 3
    direction = -tri.normal
    hit, seed, _, _ = ref.ray_cast(point - direction * (2 * span), direction)
    if not hit:
        raise ValueError("Could not locate a visible point on the reference.")
    return seed, direction


def prepare(points, corners, starts, placement, reflected, mirror):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ref = new_mesh("Reference", placement)
    mesh = ref.data
    mesh.vertices.add(len(points))
    mesh.loops.add(len(corners))
    mesh.polygons.add(len(starts))
    mesh.vertices.foreach_set("co", points.ravel())
    mesh.loops.foreach_set("vertex_index", corners)
    mesh.polygons.foreach_set("loop_start", starts)
    mesh.update(calc_edges=True)
    if reflected:
        mesh.flip_normals()
    ref.hide_select = True
    ref.hide_render = True
    bpy.context.view_layer.update()
    size = Vector(np.ptp(points, axis=0))
    span = size.length
    if span <= 0 or (mirror and size.x == 0):
        raise ValueError("Check the reference dimensions and the local X mirror axis.")
    seed, direction = visible_seed(ref, size, span)
    cage = new_mesh("Retopo", placement)
    cage.data.from_pydata([seed], [], [])
    cage.data.vertices[0].select = True
    wrap = cage.modifiers.new("Fit to reference", "SHRINKWRAP")
    wrap.target = ref
    wrap.wrap_method = "NEAREST_SURFACEPOINT"
    wrap.show_in_editmode = True
    wrap.show_on_cage = True
    if mirror:
        symmetry = cage.modifiers.new("Mirror local X", "MIRROR")
        symmetry.use_clip = True
        symmetry.use_mirror_merge = True
        symmetry.merge_threshold = size.x * 0.0001

    settings = bpy.context.scene.tool_settings
    settings.mesh_select_mode = (True, False, False)
    settings.use_snap = True
    settings.snap_elements = {"FACE_PROJECT"}
    settings.use_snap_self = False
    settings.use_snap_nonedit = True
    settings.use_snap_selectable = False
    for area in bpy.context.screen.areas:
        if area.type != "VIEW_3D":
            continue
        space = area.spaces.active
        space.overlay.show_retopology = True
        space.overlay.retopology_offset = span * 0.005
        space.overlay.show_cursor = False
        space.clip_start = max(0.000001, span * 0.0001)
        space.clip_end = max(1000, span * 100)
        view = space.region_3d
        view.view_perspective = "ORTHO"
        view.view_location = placement.translation
        view.view_distance = span * 1.5
        view.view_rotation = placement.to_quaternion() @ direction.to_track_quat("-Z", "Y")
    bpy.context.view_layer.objects.active = cage
    cage.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")


def main():
    if not bpy.app.background:
        raise RuntimeError("Use a separate background Blender process.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--object", help="Exact source mesh object name")
    parser.add_argument("--mirror", action="store_true", help="Mirror across local X = 0")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    source = args.input.resolve(strict=True)
    output = args.output.absolute()
    if output.suffix.lower() != ".blend" or os.path.lexists(output):
        parser.error("Choose a new .blend output path. Existing files are never replaced.")
    prepare(*read_surface(source, args.object), mirror=args.mirror)
    output.parent.mkdir(parents=True, exist_ok=True)
    # Publish without replacing a file even if it appeared while processing the reference.
    with tempfile.TemporaryDirectory(dir=output.parent) as folder:
        staged = Path(folder) / "starter.blend"
        result = bpy.ops.wm.save_as_mainfile(filepath=str(staged), copy=True)
        if "FINISHED" not in result:
            raise RuntimeError("Blender did not save the starter.")
        if os.name == "nt":
            staged.rename(output)
        else:
            os.link(staged, output)
    print(f"Saved manual retopology starter at {output}")


if __name__ == "__main__":
    main()
