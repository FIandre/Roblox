"""Inspect imported mesh data in a disposable background Blender process."""

import argparse
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
import re
import sys

import bpy
import numpy as np


def load(path):
    if path.suffix.lower() == ".blend":
        status = bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        suffix = path.suffix.lower()
        if suffix == ".fbx":
            status = bpy.ops.import_scene.fbx(filepath=str(path), use_image_search=False)
        elif suffix in {".glb", ".gltf"}:
            status = bpy.ops.import_scene.gltf(filepath=str(path))
        elif suffix == ".dae":
            status = bpy.ops.wm.collada_import(filepath=str(path))
        else:
            raise ValueError("Use FBX, DAE, GLB, glTF or BLEND")
    if "FINISHED" not in status:
        raise RuntimeError("Blender could not load the model")
    bpy.context.view_layer.update()


def read(items, attr, width, dtype=np.int32):
    values = np.empty((len(items), width), dtype=dtype)
    if len(items):
        items.foreach_get(attr, values.ravel())
    return values


def fingerprint(*arrays):
    digest = hashlib.sha256()
    for data in arrays:
        digest.update(str(data.shape).encode())
        digest.update(data)
    return digest.hexdigest()


def uv_report(layer, corners):
    uv = read(layer.data, "uv", 2, np.float32)
    valid = np.isfinite(uv).all(axis=1)
    outside = ((uv < -1e-6) | (uv > 1 + 1e-6)).any(axis=1)
    # Exclude non-finite faces from area arithmetic and report them separately.
    triangles = corners[valid[corners].all(axis=1)]
    a, b, c = uv[triangles].astype(np.float64).transpose(1, 0, 2)
    u, v = b - a, c - a
    twice_area = u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]
    return {
        "name": layer.name, "uv_sha256": fingerprint(uv),
        "nonfinite_corners": int((~valid).sum()),
        "outside_0_1_corners": int((outside & valid).sum()),
        "collapsed_triangles": int((np.abs(twice_area) <= 1e-12).sum()),
    }


def images(tree, seen):
    if tree is None or tree in seen:
        return
    seen.add(tree)
    for node in tree.nodes:
        if node.type == "GROUP":
            yield from images(node.node_tree, seen)
        image = getattr(node, "image", None)
        if image is None:
            continue
        if image.packed_file:
            state = "packed"
        elif image.source == "FILE" and image.filepath:
            path = Path(bpy.path.abspath(image.filepath, library=image.library))
            state = "on_disk" if path.is_file() else "missing"
        else:
            state = "unchecked"
        yield {"image": image.name, "path": image.filepath, "state": state,
               "source": image.source, "color_space": image.colorspace_settings.name}


def placement(obj, points, args):
    matrix = np.asarray(obj.matrix_world, dtype=np.float64)
    origin = matrix[:3, 3]
    world = points @ matrix[:3, :3].T + origin
    if not len(world) or not np.isfinite(world).all():
        return {"unavailable": "Empty mesh or non-finite coordinates"}
    lo, hi = world.min(axis=0), world.max(axis=0)
    span = hi - lo
    result = {"min": lo.tolist(), "max": hi.tolist(), "dimensions": span.tolist(),
              "origin": origin.tolist()}
    if args.grid is not None:
        def check(vector):
            checks = {}
            for axis in args.axes:
                value = float(vector["XYZ".index(axis)])
                delta = math.remainder(value, args.grid)
                checks[axis] = {"offset": delta, "on_grid": abs(delta) <= args.grid * 1e-5}
            return checks
        result["grid"] = {"dimensions": check(span), "origin": check(origin)}
    if args.pivot:
        center = (lo + hi) / 2
        target = center if args.pivot == "bottom-center" else np.where(origin <= center, lo, hi)
        target[2] = lo[2]
        delta = origin - target
        result["pivot"] = {"offset": delta.tolist(), "matches": bool(np.max(np.abs(delta)) <= 1e-5)}
    return result


def inspect(obj, args, materials, rigs):
    mesh = obj.data
    points = read(mesh.vertices, "co", 3, np.float32)
    triangles = read(mesh.loop_triangles, "vertices", 3)
    corners = read(mesh.loop_triangles, "loops", 3)
    armature = obj.find_armature()
    if armature:
        rigs[armature.name] = {"bones": len(armature.data.bones),
                               "deform_bones": sum(b.use_deform for b in armature.data.bones)}
    slots = [slot.material for slot in obj.material_slots]
    for mat in slots:
        if mat and mat.name_full not in materials:
            materials[mat.name_full] = list(images(mat.node_tree, set()))
    return {
        "object": obj.name, "mesh": mesh.name, "vertices": len(points),
        "faces": len(mesh.polygons), "triangles": len(triangles),
        "geometry_sha256": fingerprint(points, triangles),
        "bounds": placement(obj, points, args),
        "uv_missing": not len(mesh.uv_layers),
        "uv_layers": [uv_report(layer, corners) for layer in mesh.uv_layers],
        "active_uv": mesh.uv_layers.active.name if mesh.uv_layers.active else None,
        "materials": [mat.name_full if mat else None for mat in slots],
        "armature": armature.name if armature else None,
        "vertex_groups": len(obj.vertex_groups),
        "modifiers": [mod.type for mod in obj.modifiers],
    }


def compare(rows, objects):
    duplicates = defaultdict(list)
    pairs = defaultdict(lambda: {"high": [], "low": []})
    for row in rows:
        if row["triangles"]:
            duplicates[row["geometry_sha256"]].append(row)
        match = re.fullmatch(r"(.+)[ _.\-](high|low)(?:\.\d{3,})?", row["object"], re.I)
        if match:
            pairs[match[1]][match[2].lower()].append(row["object"])
    candidates = []
    for group in duplicates.values():
        if len(group) < 2:
            continue
        names = [r["object"] for r in group]
        transforms = {tuple(np.asarray(objects[n].matrix_world).ravel()) for n in names}
        uvs = {tuple(layer["uv_sha256"] for layer in row["uv_layers"]) for row in group}
        candidates.append({"objects": names, "same_world_matrix": len(transforms) == 1,
                           "same_uv_coordinates": len(uvs) == 1})
    for pair in pairs.values():
        pair["one_of_each"] = len(pair["high"]) == len(pair["low"]) == 1
    return candidates, pairs


def main():
    if not bpy.app.background:
        raise RuntimeError("Use a separate Blender background process")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--collection", help="Exact collection name in a .blend file")
    parser.add_argument("--object", action="append")
    parser.add_argument("--grid", type=float)
    parser.add_argument("--axes", type=str.upper)
    parser.add_argument("--pivot", choices=["bottom-center", "bottom-corner"])
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    path, output = args.input.resolve(), args.report.absolute()
    if not path.is_file():
        parser.error("Input file does not exist")
    if args.collection is not None and path.suffix.lower() != ".blend":
        parser.error("Use --collection with .blend files")
    if output.suffix.lower() != ".json" or output.exists() or not output.parent.is_dir():
        parser.error("Choose an unused .json path under an existing directory")
    if args.grid is not None and not (math.isfinite(args.grid) and args.grid > 0):
        parser.error("Choose a positive finite grid size")
    if args.axes is not None and (args.grid is None or not re.fullmatch("[XYZ]+", args.axes)):
        parser.error("Use --axes with --grid and specify axes from XYZ")
    args.axes = args.axes or "XYZ"
    load(path)
    scene = bpy.context.scene
    scope = scene.objects
    if args.collection is not None:
        collection = bpy.data.collections.get(args.collection)
        if collection is None:
            parser.error(f"Available collections are {sorted(bpy.data.collections.keys())}")
        # Resolve transforms for detached assets only in this unsaved process.
        if collection not in list(scene.collection.children_recursive):
            scene.collection.children.link(collection)
            bpy.context.view_layer.update()
        scope = collection.all_objects
    objects = {o.name: o for o in scope if o.type == "MESH"}
    names = sorted(set(args.object) if args.object else objects.keys())
    if not names or set(names).difference(objects):
        parser.error(f"Select existing mesh objects. Available names are {sorted(objects)}")
    materials, rigs = {}, {}
    rows = [inspect(objects[name], args, materials, rigs) for name in names]
    duplicates, pairs = compare(rows, objects)
    data = {
        "input": str(path), "blender": bpy.app.version_string, "scene": scene.name,
        "collection": args.collection,
        "frame": scene.frame_current, "unit_scale": scene.unit_settings.scale_length,
        "grid": args.grid, "axes": args.axes if args.grid else None, "pivot": args.pivot,
        "mesh_objects": len(rows), "mesh_datablocks": len({objects[n].data for n in names}),
        "triangles": sum(r["triangles"] for r in rows), "objects": rows,
        "materials": materials, "armatures": rigs, "file_actions": sorted(a.name for a in bpy.data.actions),
        "duplicate_candidates": duplicates, "high_low_pairs": pairs,
    }
    payload = json.dumps(data, indent=2, allow_nan=False, ensure_ascii=False)
    with output.open("x", encoding="utf-8") as stream:
        stream.write(payload + "\n")
    print(f"Wrote {output} with {len(rows)} mesh objects and {data['triangles']} raw triangles")


if __name__ == "__main__":
    main()
