"""Read-only Blender preflight. Run after the input file, with --disable-autoexec.

blender -b --factory-startup --disable-autoexec scene.blend --python-exit-code 1 -P check_scene.py
The single line beginning with '{' is the JSON report. Blender also logs to stdout.
"""
import json
from collections import defaultdict
from pathlib import Path

import bpy


def image_audit(warnings):
    # Scan the whole file. An unused missing image need not affect the active shot.
    issues = []
    packed = 0
    for image in bpy.data.images:
        if image.source not in {"FILE", "MOVIE", "TILED", "SEQUENCE"}:
            continue
        tiled = image.source == "TILED"
        packed_tiles = {item.tile_number for item in image.packed_files}
        if image.packed_file or packed_tiles:
            packed += 1
            if not tiled:
                continue
        tiles = [tile.number for tile in image.tiles] if tiled else [None]
        for tile in tiles:
            if tile in packed_tiles:
                continue
            path = image.filepath
            if tile is not None:
                v, u = divmod(tile - 1001, 10)
                path = path.replace("<UDIM>", str(tile)).replace("<UVTILE>", f"u{u+1}_v{v+1}")
            if not path:
                reason = "empty path"
            elif path.startswith("//") and not (image.library or bpy.data.filepath):
                reason = "relative path in unsaved file"
            else:
                path = bpy.path.abspath(path, library=image.library)
                if Path(path).is_file():
                    continue
                reason = "missing"
            issues.append(dict(image=image.name_full, source=image.source, path=path,
                               tile=tile, users=image.users, reason=reason))
    if issues:
        warnings.append(f"{len(issues)} unresolved image paths in the file. Check shot usage.")
    return dict(scope="Whole file, stored path only for sequences", packed_images=packed,
                issues=issues)


def strip_actions(strips):
    for strip in strips:
        if strip.type == "META":
            yield from strip_actions(strip.strips)
        elif strip.action:
            yield strip.action


def rig_audit(scene, warnings):
    rigs, owners = [], defaultdict(set)
    for obj in scene.objects:
        anim = obj.animation_data
        active = anim.action if anim else None
        nla = {a.name_full for track in anim.nla_tracks
               for a in strip_actions(track.strips)} if anim else set()
        for name in nla | ({active.name_full} if active else set()):
            owners[name].add(obj.name_full)
        if obj.type == "ARMATURE":
            rigs.append(dict(name=obj.name_full, bones=len(obj.data.bones),
                             pose=obj.data.pose_position, active=active.name_full if active else None,
                             nla=sorted(nla)))
            if obj.data.pose_position == "REST" and (active or nla):
                warnings.append(f"{obj.name_full} has animation but displays its rest pose.")
    shared = {a: sorted(names) for a, names in owners.items() if len(names) > 1}
    if shared:
        warnings.append("Some objects share actions. Check the users before editing keyframes.")
    return rigs, shared


def report(scene):
    warnings = []
    render = scene.render
    fps = render.fps / render.fps_base
    frames = scene.frame_end - scene.frame_start + 1
    if scene.frame_step != 1:
        warnings.append("Frame step skips samples. Duration describes the full timeline.")
    if render.frame_map_old != render.frame_map_new:
        warnings.append("Time remapping changes animation sampling.")
    cuts = sorted((m.frame, m.camera.name_full, m.name)
                  for m in scene.timeline_markers if m.camera)
    if not scene.camera and not cuts:
        warnings.append("No scene camera or camera markers. Check the intended render source.")
    if len({frame for frame, _, _ in cuts}) < len(cuts):
        warnings.append("Multiple camera markers share a frame.")
    settings = render.image_settings
    view = settings.view_settings if settings.color_management == "OVERRIDE" else scene.view_settings
    rigs, shared = rig_audit(scene, warnings)
    images = image_audit(warnings)
    return dict(
        file=bpy.data.filepath, scene=scene.name, blender=bpy.app.version_string,
        timeline=dict(start=scene.frame_start, end_inclusive=scene.frame_end, step=scene.frame_step,
                      fps=fps, frames=frames, duration_s=frames / fps,
                      render_samples=len(range(scene.frame_start, scene.frame_end + 1, scene.frame_step))),
        camera=dict(current_frame=scene.frame_current,
                    active=scene.camera.name_full if scene.camera else None,
                    markers=[dict(frame=f, camera=c, marker=m) for f, c, m in cuts]),
        output=dict(engine=render.engine, path=render.filepath, format=settings.file_format,
                    resolution=[n * render.resolution_percentage // 100
                                for n in (render.resolution_x, render.resolution_y)],
                    color=settings.color_mode, depth=settings.color_depth,
                    color_management=settings.color_management, display=scene.display_settings.display_device,
                    view=view.view_transform, look=view.look, exposure=view.exposure, gamma=view.gamma,
                    motion_blur=render.use_motion_blur, shutter=render.motion_blur_shutter),
        images=images, rigs=rigs, shared_object_actions=shared, warnings=warnings)


if __name__ == "__main__":
    print(json.dumps(report(bpy.context.scene), allow_nan=False))
