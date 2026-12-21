"""Trace a rigid local point in Blender. Read the stdout line beginning with '{'.

blender -b --factory-startup --disable-autoexec shot.blend --python-exit-code 1 \
    -P trace_motion.py -- --object Rig --bone Foot --point 0 1 0 --range 1 30 --plant 8 17

World distances use Blender units. Pixels start at the top left of the full
render, before cropping or compositing. Projection does not test occlusion.
"""
import argparse
import json
import math
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector


def arguments(argv):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--object", required=True, help="Object or armature name")
    parser.add_argument("--bone", help="Pose bone within the named armature")
    parser.add_argument("--point", "--offset", type=float, nargs=3, metavar=("X", "Y", "Z"),
                        default=(0, 0, 0), help="Local point relative to object origin or bone head")
    parser.add_argument("--range", type=int, nargs=2, metavar=("FIRST", "LAST"), required=True,
                        help="Inclusive integer frame range, sampled on ones")
    parser.add_argument("--camera", help="Use a fixed named camera instead of following scene cuts")
    parser.add_argument("--plant", type=int, nargs=2, metavar=("FIRST", "LAST"),
                        help="Inclusive planted interval within the trace")
    parser.add_argument("--tolerance", type=float, help="Allowed world drift from plant start (default 0.0001)")
    args = parser.parse_args(argv)
    start, end = args.range
    if start > end:
        parser.error("The frame range is reversed")
    if not all(map(math.isfinite, args.point)):
        parser.error("Point coordinates must be finite")
    if args.plant and not start <= args.plant[0] <= args.plant[1] <= end:
        parser.error("Plant must be an ordered interval within the frame range")
    if args.tolerance is not None:
        if not args.plant or not math.isfinite(args.tolerance) or args.tolerance < 0:
            parser.error("Tolerance requires --plant and a finite nonnegative distance")
    else:
        args.tolerance = 0.0001
    return args


def lookup(name):
    obj = bpy.context.view_layer.objects.get(name)
    if obj is None:
        raise ValueError(f"Object {name!r} is missing from the active view layer")
    return obj


def project(scene, camera, world, size):
    if camera.type != 'CAMERA' or camera.data.type not in {'PERSP', 'ORTHO'}:
        raise ValueError(f"Expected a perspective or orthographic camera, got {camera.name_full!r}")
    u, v, depth = world_to_camera_view(scene, camera, world)
    if depth <= 0:
        return dict(depth=depth, screen_px=None, outside=None, clip="behind")
    clip = None
    if depth < camera.data.clip_start:
        clip = "near"
    elif depth > camera.data.clip_end:
        clip = "far"
    return dict(depth=depth, screen_px=[u * size[0], (1 - v) * size[1]],
                outside=not (0 <= u <= 1 and 0 <= v <= 1), clip=clip)


def trace(scene, args):
    obj = lookup(args.object)
    if args.bone and (obj.type != 'ARMATURE' or args.bone not in obj.pose.bones):
        raise ValueError(f"Missing pose bone {args.bone!r} on {obj.name_full!r}")
    fixed = lookup(args.camera) if args.camera else None
    local = Vector(args.point)
    render = scene.render
    size = [max(1, n * render.resolution_percentage // 100)
            for n in (render.resolution_x, render.resolution_y)]
    original = scene.frame_current, scene.frame_subframe, scene.camera
    rows, cuts = [], []
    plant = None
    try:
        for f in range(args.range[0], args.range[1] + 1):
            scene.frame_set(f)
            if scene.frame_current != f:
                raise ValueError(f"Frame {f} is outside Blender's supported range")
            graph = bpy.context.evaluated_depsgraph_get()
            target = obj.evaluated_get(graph)
            matrix = target.matrix_world
            if args.bone:
                matrix = matrix @ target.pose.bones[args.bone].matrix
            world = matrix @ local
            cam = fixed or scene.camera
            if cam is None:
                raise ValueError(f"No scene camera at frame {f}. Specify --camera")
            view = project(scene, cam.evaluated_get(graph), world, size)
            row = dict(frame=f, camera=cam.name_full, world=list(world), **view,
                       step_world=None, step_px=None)
            if rows:
                prev = rows[-1]
                row["step_world"] = math.dist(prev["world"], world)
                if prev["camera"] != row["camera"]:
                    cuts.append(f)
                elif prev["clip"] is None and row["clip"] is None:
                    row["step_px"] = math.dist(prev["screen_px"], row["screen_px"])
            if args.plant and args.plant[0] <= f <= args.plant[1]:
                if plant is None:
                    plant = dict(range=args.plant, anchor=list(world), tolerance=args.tolerance,
                                 max_drift=0, max_drift_frame=f, over_tolerance_frames=[])
                drift = row["drift"] = math.dist(plant["anchor"], world)
                if drift > plant["max_drift"]:
                    plant.update(max_drift=drift, max_drift_frame=f)
                if drift > args.tolerance:
                    plant["over_tolerance_frames"].append(f)
            rows.append(row)
    finally:
        scene.frame_set(original[0], subframe=original[1])
        if scene.camera != original[2]:
            scene.camera = original[2]
    return dict(scene=scene.name, object=obj.name_full, bone=args.bone, point=args.point,
                range=args.range, fps=render.fps / render.fps_base, resolution=size,
                fixed_camera=args.camera, cuts=cuts, plant=plant,
                outside_frames=[r["frame"] for r in rows if r["outside"]],
                clipped_frames=[r["frame"] for r in rows if r["clip"]], samples=rows)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    print(json.dumps(trace(bpy.context.scene, arguments(argv)), allow_nan=False))
