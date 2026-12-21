"""Read one Blender texture sheet and export registered UV, fold and coverage PNGs."""
import argparse
import collections
import json
import math
import struct
import sys
import zlib
from pathlib import Path

import bmesh
import bpy
import numpy as np


def parse():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path, help="New directory")
    p.add_argument("--object", action="append", dest="objects")
    p.add_argument("--material", help="Exact material name for a single sheet")
    p.add_argument("--uv", help="Exact UV layer name, defaults to active")
    p.add_argument("--size", type=int, default=1024)
    p.add_argument("--angle", type=float, default=20, help="Fold threshold in degrees")
    p.add_argument("--width", type=int, default=3, help="Fold stroke width in pixels")
    p.add_argument("--diagnostic", action="store_true",
                   help="Write marked guides even for overlapping or collapsed UVs")
    a = p.parse_args(sys.argv[sys.argv.index("--") + 1:])
    a.input = a.input.expanduser().resolve(strict=True)
    a.out = a.out.expanduser().resolve()
    if a.out.exists():
        p.error("Choose a new output directory.")
    if not 64 <= a.size <= 4096 or not 0 < a.angle < 180 or not 1 <= a.width <= 32:
        p.error("Use 64–4096 px, angle between 0 and 180, width 1–32.")
    return a


def load(a):
    path, ext = str(a.input), a.input.suffix.lower()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if ext == ".blend":
        status = bpy.ops.wm.open_mainfile(filepath=path, load_ui=False, use_scripts=False)
    elif ext == ".fbx":
        status = bpy.ops.import_scene.fbx(filepath=path, use_image_search=False)
    elif ext in (".gltf", ".glb"):
        status = bpy.ops.import_scene.gltf(filepath=path)
    elif ext == ".dae":
        status = bpy.ops.wm.collada_import(filepath=path)
    else:
        raise ValueError("Expected FBX, DAE, glTF, GLB or .blend")
    if "FINISHED" not in status:
        raise RuntimeError("Import failed")
    available = {o.name: o for o in bpy.data.objects if o.type == "MESH"}
    if not a.objects:
        if len(available) != 1:
            raise ValueError("Choose --object from " + repr(list(available)))
        a.objects = list(available)
    if len(set(a.objects)) != len(a.objects) or set(a.objects) - available.keys():
        raise ValueError("Use distinct --object names from " + repr(list(available)))
    return [available[name] for name in a.objects]


def png(path, pixels):
    """Serialize RGB data directly so scene color management cannot shift mask values."""
    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data +
                struct.pack(">I", zlib.crc32(kind + data)))
    height, width, _ = pixels.shape
    head = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    rows = b"".join(b"\x00" + row.tobytes() for row in pixels)
    with path.open("xb") as f:
        f.write(b"\x89PNG\r\n\x1a\n")
        f.write(chunk(b"IHDR", head))
        f.write(chunk(b"IDAT", zlib.compress(rows, 5)))
        f.write(chunk(b"IEND", b""))


def raster_triangle(buf, tri):
    """Count coverage at pixel centers. Half-open spans assign shared edges once."""
    (x, y), (u, v), (s, t) = tri
    if abs((u-x)*(t-y) - (s-x)*(v-y)) < 1e-10:
        return None
    spans = collections.defaultdict(list)
    for (x, y), (u, v) in zip(tri, tri[1:] + tri[:1]):
        if y > v:
            x, y, u, v = u, v, x, y
        for row in range(math.ceil(y - .5), math.ceil(v - .5)):
            spans[row].append(x + (u-x) * ((row + .5 - y) / (v-y)))
    seen = False
    for row, ends in spans.items():
        left, right = sorted(math.ceil(end - .5 - 1e-9) for end in ends)
        if right > left:
            buf[row, left:right] += 1
            seen = True
    return seen


def trace(img, groups, colors, width):
    n = img.shape[0]
    for group, rgb in colors.items():
        coords = []
        for a, b in groups[group]:
            x0, y0 = a
            dx, dy = b[0] - x0, b[1] - y0
            steps = max(1, math.ceil(max(abs(dx), abs(dy))))
            coords.extend((int(x0 + dx*j/steps), int(y0 + dy*j/steps))
                          for j in range(steps+1))
            if len(coords) > 200000:
                stroke(img, coords, rgb, width, n)
                coords.clear()
        if coords:
            stroke(img, coords, rgb, width, n)


def stroke(img, coords, rgb, width, n):
    x, y = np.array(coords, dtype=np.int32).T
    half = width//2
    for i in range(-half, width-half):
        for j in range(-half, width-half):
            if (i + half - (width-1)/2)**2 + (j + half - (width-1)/2)**2 <= (width/2)**2:
                img[(y+j).clip(0, n-1), (x+i).clip(0, n-1)] = rgb


def gather(obj, a, counts, lines, sheets):
    if obj.mode == "EDIT":
        obj.update_from_editmode()
    bm = bmesh.new()
    try:
        bm.from_mesh(obj.data)
        bm.normal_update()
        layers = bm.loops.layers.uv
        uv = layers.get(a.uv) if a.uv else layers.active
        if uv is None:
            raise ValueError(f"{obj.name} needs a UV map. Available layers {layers.keys()}")
        def material(f):
            slot = f.material_index
            return obj.material_slots[slot].name if slot < len(obj.material_slots) else ""

        faces = {f for f in bm.faces if a.material is None or material(f) == a.material}
        if not faces:
            raise ValueError(f"No matching faces in {obj.name}. Materials {set(map(material,bm.faces))}")
        sheets.update(map(material, faces))
        if len(sheets) > 1:
            raise ValueError(f"Choose one --material for this sheet from {sorted(sheets)}")
        points = {}
        for f in faces:
            for loop in f.loops:
                u, v = loop[uv].uv
                if not (-1e-6 <= u <= 1.000001 and -1e-6 <= v <= 1.000001):
                    raise ValueError(f"{obj.name} has UVs outside 0–1. Isolate a tile or use the tiling workflow.")
                points[loop] = (a.size*min(1., max(0., u)), a.size*(1-min(1., max(0., v))))
        stats = collections.Counter()
        for tri in bm.calc_loop_triangles():
            if tri[0].face not in faces:
                continue
            hit = raster_triangle(counts, [points[l] for l in tri])
            stats["triangles"] += 1
            if hit is None:
                stats["collapsed"] += 1
            elif not hit:
                stats["subpixel"] += 1
        for e in bm.edges:
            segments = {tuple(sorted((points[l], points[l.link_loop_next])))
                        for l in e.link_loops if l.face in faces}
            if not segments:
                continue
            border = len(segments) > 1 or len(e.link_faces) != 2 or any(f not in faces for f in e.link_faces)
            lines["border" if border else "internal"].update(segments)
            if not e.is_manifold or not e.is_contiguous:
                stats["open_or_inconsistent"] += 1
                lines["unknown"].update(segments)
                continue
            angle = math.degrees(e.calc_face_angle_signed(0.))
            if abs(angle) >= a.angle:
                kind = "convex" if angle > 0 else "concave"
                stats[kind] += 1
                lines[kind].update(segments)
        return {"object": obj.name, "uv": uv.name, "faces": len(faces), **stats}
    finally:
        bm.free()


def main():
    if not bpy.app.background or "--" not in sys.argv or "--disable-autoexec" not in sys.argv[:sys.argv.index("--")]:
        raise RuntimeError("Use background Blender with --disable-autoexec.")
    a = parse()
    meshes = load(a)
    n = a.size
    counts = np.zeros((n, n), dtype=np.uint32)
    lines, sheets = collections.defaultdict(set), set()
    details = [gather(o, a, counts, lines, sheets) for o in meshes]
    overlap = int(np.count_nonzero(counts > 1))
    covered = int(np.count_nonzero(counts))
    collapsed = sum(row.get("collapsed", 0) for row in details)
    problem = bool(overlap or collapsed or not covered)
    report = dict(source=str(a.input), size=n, material=next(iter(sheets)), meshes=details,
                  covered_pixels=covered, coverage=covered/(n*n), overlapping_pixels=overlap,
                  diagnostic_only=problem, angle_degrees=a.angle, stroke_pixels=a.width)
    print(json.dumps(report, indent=2))
    if problem and not a.diagnostic:
        raise ValueError("UV conflicts. Review the mesh, use --diagnostic for inspection only.")
    a.out.mkdir(parents=True, exist_ok=False)
    img = np.zeros((n,n,3), dtype=np.uint8)
    img[counts > 0] = [255,255,255]
    img[counts > 1] = [255,0,190]
    png(a.out/"coverage.png", img)
    img[:] = [21,26,34]
    img[counts > 0] = [100,110,123]
    trace(img, lines, {"internal": [142,154,168], "border": [247,247,247]}, 1)
    png(a.out/"layout.png", img)
    img[:] = [21,26,34]
    img[counts > 0] = [65,69,78]
    trace(img, lines, {"unknown": [126,143,158]}, 1)
    trace(img, lines, {"convex": [255,242,208], "concave": [235,59,57]}, a.width)
    png(a.out/"edges.png", img)
    (a.out/"sheet.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()
