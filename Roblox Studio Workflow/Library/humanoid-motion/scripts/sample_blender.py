"""Run with Blender in background. Read evaluated bone/object points into a new JSON file."""
import json
import sys
from pathlib import Path
import bpy
from mathutils import Vector


def sample(config):
    scene = bpy.context.scene
    start, end = config["frames"]
    if type(start) is not int or type(end) is not int or start > end:
        raise ValueError("Use an inclusive pair of integer frames")
    fps = scene.render.fps / scene.render.fps_base
    markers = config["markers"]
    if not markers or not config["checks"]:
        raise ValueError("Provide markers and checks")
    tracks = {name: [] for name in markers}
    original = scene.frame_current, scene.frame_subframe
    try:
        for f in range(start,end+1):
            scene.frame_set(f)
            deps = bpy.context.evaluated_depsgraph_get()
            for name, spec in markers.items():
                if set(spec) - {"object","bone","offset"}:
                    raise ValueError("Unknown marker field for " + name)
                obj = bpy.context.view_layer.objects[spec["object"]].evaluated_get(deps)
                matrix = obj.matrix_world
                if "bone" in spec:
                    matrix = matrix @ obj.pose.bones[spec["bone"]].matrix
                point = matrix @ Vector(spec.get("offset",[0,0,0]))
                tracks[name].append(list(point))
    finally:
        scene.frame_set(original[0], subframe=original[1])
    return dict(start=start, fps=fps, tracks=tracks, checks=config["checks"])


if __name__ == "__main__":
    src, dest = sys.argv[sys.argv.index("--")+1:]
    config = json.loads(Path(src).read_text(encoding="utf-8-sig"))
    data = json.dumps(sample(config), allow_nan=False, indent=2)
    with Path(dest).open("x", encoding="utf-8") as out:
        out.write(data)
    print("Wrote", dest)
