"""Read-only Blender 5.3 Sequencer inspection. Run in background after opening a file."""
import json
from pathlib import Path

import bpy


def missing_media(strip):
    """Check only external top-level media. Packed media may have no disk copy."""
    if strip.type == "IMAGE":
        directory = Path(bpy.path.abspath(strip.directory))
        for item in strip.elements:
            path = directory / item.filename
            if not path.is_file():
                yield str(path)
    elif strip.type in {"SOUND", "MOVIE"}:
        source = strip.sound if strip.type == "SOUND" else strip
        if source is None:
            yield "unassigned media"
        elif not getattr(source, "packed_file", None):
            path = Path(bpy.path.abspath(source.filepath))
            if not path.is_file():
                yield str(path)


def inspect(scene):
    editor = scene.sequence_editor
    if not editor or not editor.strips:
        raise ValueError("The active scene has no Sequencer strips.")
    render = scene.render
    first, last = scene.frame_start, scene.frame_end
    samples = {first, last}
    rows = []
    for strip in sorted(editor.strips, key=lambda s: (s.channel, s.left_handle)):
        left, right = int(strip.left_handle), int(strip.right_handle)
        if strip.type != "SOUND":
            for boundary in (left, right):
                samples.update((boundary - 1, boundary))
        missing = list(missing_media(strip))
        rows.append(dict(name=strip.name, channel=strip.channel, type=strip.type,
                         first=left, last=right - 1, muted=strip.mute,
                         missing=len(missing), example=next(iter(missing), None)))
    return dict(scene=scene.name, first=first, last=last,
                fps=render.fps / render.fps_base, step=scene.frame_step,
                sequencer_enabled=render.use_sequencer,
                audio_codec=render.ffmpeg.audio_codec,
                missing_files=sum(row["missing"] for row in rows),
                review_frames=sorted(f for f in samples if first <= f <= last),
                strips=rows)


if __name__ == "__main__":
    print("EDIT_REPORT " + json.dumps(inspect(bpy.context.scene), ensure_ascii=False))
