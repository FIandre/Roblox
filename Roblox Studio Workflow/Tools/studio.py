"""Offline helpers for an extracted studio handoff. No third-party dependencies."""
import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]


def verify():
    rows = (ROOT / "SHA256SUMS.txt").read_text(encoding="utf-8-sig").splitlines()
    seen = set()
    for row in rows:
        digest, name = row.split("  ", 1)
        source = (ROOT / name).resolve()
        if not source.is_relative_to(ROOT) or source in seen:
            raise ValueError(f"Invalid manifest path {name}")
        seen.add(source)
        if hashlib.sha256(source.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Changed file {name}")
    if not rows:
        raise ValueError("Empty manifest")
    print(f"Verified {len(seen)} fixed files. Project files and approvals are separate.")


def init(folder):
    target = Path(folder).resolve() / "Studio.md"
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("xb") as out:
        out.write((ROOT / "Templates" / "Studio.md").read_bytes())
    print(f"Blank project record created at {target}")


def label(value):
    if not isinstance(value, str) or not value.strip() or value.strip() != value:
        raise ValueError("Use nonempty, trimmed handles")
    return value


def plan(data):
    """Check one constant-rate cut. All ranges are [first, end), in episode order."""
    fps, frames = Fraction(str(data["fps"])), data["frames"]
    if fps <= 0 or type(frames) is not int or frames <= 0:
        raise ValueError("Use a positive frame rate and whole frame count")
    cursor = 0
    by_setup, by_scene, clips, stills = {}, {}, {}, []
    second = 0
    for start, end, scene, bg, cast in data["ranges"]:
        if type(start) is not int or type(end) is not int or start != cursor or not start < end <= frames:
            raise ValueError(f"Need contiguous episode coverage starting at frame {cursor}")
        if not isinstance(cast, list):
            raise ValueError("Cast must be a list of model handles")
        label(scene)
        key = (label(bg), tuple(sorted(label(item) for item in cast)))
        if by_setup.setdefault(key, scene) != scene or by_scene.setdefault(scene, key) != key:
            raise ValueError(f"Inconsistent scene and setup mapping at frame {start}")
        spans = clips.setdefault(scene, [])
        if spans and spans[-1][1] == start:
            spans[-1][1] = end
        else:
            spans.append([start, end])
        while int(second * fps) < end:
            stills.append([second, int(second * fps), scene, bg])
            second += 20
        cursor = end
    if cursor != frames:
        raise ValueError(f"Missing range from frame {cursor} to {frames}")
    return clips, stills


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("verify", help="Check the fixed files after extraction")
    commands.add_parser("init", help="Create a project record without overwriting").add_argument("folder")
    commands.add_parser("plan", help="Group viewport clips and list lighting samples").add_argument("cut")
    args = parser.parse_args()
    try:
        if args.command == "verify":
            verify()
        elif args.command == "init":
            init(args.folder)
        else:
            data = json.loads(Path(args.cut).read_text(encoding="utf-8-sig"))
            clips, stills = plan(data)
            for scene, spans in clips.items():
                print(f"{scene} | one viewport video |", *[f"[{a},{b})" for a, b in spans])
            for t, frame, scene, bg in stills:
                print(f"{t//60:02}:{t%60:02} | frame {frame} | {scene} | {bg}")
    except (OSError, ValueError, TypeError, KeyError, ZeroDivisionError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
