"""Inspect local video frames offline. Requires imageio-ffmpeg, numpy and Pillow.

python action_scan.py clip.mp4 --out review --at 19 47 126
python action_scan.py reels --out review --peaks 5

Frame numbers start at zero. Scores suggest moments to inspect. Cuts, pans
and exposure changes can also score highly. Verify the cause in playback.
"""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import tempfile
from fractions import Fraction

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFont


VIDEO = {".mp4", ".mov", ".m4v", ".mkv", ".avi", ".webm", ".mpeg", ".mpg", ".ts"}


def decode(path):
    # No fps filter or seeking. Decode every presentation once, in display order.
    cmd = [imageio_ffmpeg.get_ffmpeg_exe(), "-nostdin", "-nostats", "-hide_banner",
           "-xerror", "-i", str(path), "-map", "0:v:0", "-vf",
           "showinfo=checksum=0,scale=320:320:force_original_aspect_ratio=decrease:reset_sar=1",
           "-fps_mode", "passthrough", "-c:v", "ppm", "-f", "image2pipe", "pipe:1"]
    frames, thumbs, prev = [], [], None
    with tempfile.TemporaryFile() as log:
        with subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=log) as proc:
            stream = proc.stdout
            try:
                while header := stream.readline():
                    if header != b"P6\n":
                        raise ValueError("Unexpected FFmpeg image header")
                    w, h = map(int, stream.readline().split())
                    if stream.readline() != b"255\n":
                        raise ValueError("Expected 8-bit imagery")
                    im = Image.frombytes("RGB", (w, h), stream.read(w * h * 3))
                    # Measure before preview compression. Keep small JPEGs for the boards.
                    rgb = np.asarray(im.resize((64, 64), Image.Resampling.BOX), np.float32)
                    y = rgb @ np.array([.2126, .7152, .0722], np.float32)
                    chroma = np.ptp(rgb, axis=2)
                    row = dict(frame=len(frames), seconds=None, mean_luma=float(y.mean()),
                               mean_chroma=float(chroma.mean()), delta_luma=0., delta_chroma=0.,
                               rgb_change=0., score=0.)
                    if prev is not None:
                        row["delta_luma"] = row["mean_luma"] - frames[-1]["mean_luma"]
                        row["delta_chroma"] = row["mean_chroma"] - frames[-1]["mean_chroma"]
                        row["rgb_change"] = float(np.abs(rgb - prev).mean())
                        row["score"] = (row["rgb_change"] + abs(row["delta_luma"])
                                        + .7 * abs(row["delta_chroma"]))
                    frames.append(row)
                    prev = rgb
                    data = io.BytesIO()
                    im.save(data, "JPEG", quality=88)
                    thumbs.append(data.getvalue())
            except BaseException:
                proc.kill()
                raise
        log.seek(0)
        info = log.read().decode("utf-8", errors="replace")
    if proc.returncode or not frames:
        raise ValueError("FFmpeg failed or no frames decoded. " + info[-550:])

    # Use integer PTS to avoid rounding 29.97 fps or longer clips to milliseconds.
    cfg = re.findall(r"config in time_base: (\d+/\d+), frame_rate: (\d+/\d+)", info)
    marks = re.findall(r"\] n:\s*(\d+) pts:\s*(-?\d+) pts_time:\S+\s+duration:\s*(\S+)", info)
    if len(cfg) != 1 or [int(m[0]) for m in marks] != list(range(len(frames))):
        raise ValueError("Cannot pair all decoded frames with PTS. Use imageio-ffmpeg with FFmpeg 8+.")
    tick = float(Fraction(cfg[0][0]))
    pts = np.array([int(m[1]) for m in marks], dtype=np.int64)
    steps = np.diff(pts)
    secs = (pts - pts[0]) * tick
    for row, t in zip(frames, secs):
        row["seconds"] = float(t)
    last = marks[-1][2]
    tail = int(last) * tick if last.isdigit() and int(last) > 0 else None
    timing = "insufficient intervals"
    if len(steps) and min(steps) <= 0:
        timing = "non-increasing PTS, check source"
    elif len(steps) >= 2:
        timing = "variable intervals" if np.ptp(steps) > 1 else "regular within one timestamp tick"
    size = re.search(r"\bs:(\d+)x(\d+) i:", info)
    stats = dict(decoded_frames=len(frames), scored_transitions=len(frames)-1,
                 dimensions=list(map(int, size.groups())) if size else None,
                 nominal_fps=cfg[0][1], time_base=cfg[0][0], cadence=timing,
                 first_pts=int(pts[0]), last_frame_s=round(float(secs[-1]), 9),
                 duration_s=round(float(secs[-1] + tail), 9) if tail else None,
                 interval_ms=[round(float(f(steps)) * tick * 1000, 4)
                              for f in (np.min, np.median, np.max)] if len(steps) else [])
    return frames, thumbs, stats


def candidates(rows, limit):
    # A brief pulse often returns to the preceding level. Reward a local
    # excursion in either direction, without requiring a white flash.
    for i, row in enumerate(rows):
        pulse = 0.
        if 2 <= i < len(rows) - 2:
            for field in ("mean_luma", "mean_chroma"):
                before = row[field] - rows[i-2][field]
                after = row[field] - rows[i+2][field]
                if before * after > 0:
                    pulse += min(abs(before), abs(after))
        row["pulse"] = pulse
        row["score"] += 4 * pulse
    scores = np.array([row["score"] for row in rows])
    median = np.median(scores)
    threshold = max(12., median + 3.5 * np.median(np.abs(scores - median)))
    hits = []
    for i in sorted(range(1, len(rows)), key=lambda i: -scores[i]):
        if scores[i] < threshold or len(hits) == limit:
            break
        if all(abs(rows[i]["seconds"] - rows[j]["seconds"]) >= .12 for j in hits):
            hits.append(i)
    return hits


def board(out, rows, thumbs, grid, accents=()):
    """Build a compact chronological board, or one five-frame strip per selection."""
    cols = len(grid[0])
    with Image.open(io.BytesIO(thumbs[0])) as im:
        aspect = im.width / im.height
    w = min(266, max(150, round(240 * aspect)))
    h = min(250, round(w / aspect))
    canvas = Image.new("RGB", (cols*(w+6)+6, len(grid)*(h+28)+6), "#10161e")
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default(size=14)
    for y, line in enumerate(grid):
        for x, i in enumerate(line):
            if i < 0 or i >= len(rows):
                continue
            l, t = 6 + x*(w+6), 6 + y*(h+28)
            with Image.open(io.BytesIO(thumbs[i])) as im:
                im.thumbnail((w, h), Image.Resampling.LANCZOS)
                canvas.paste(im, (l+(w-im.width)//2, t+(h-im.height)//2))
            ink = "#ffc779" if i in accents and x == 2 else "#d9e5ee"
            if ink == "#ffc779":
                draw.rectangle((l-2, t-2, l+w+1, t+h+1), outline=ink, width=2)
            label = f"f{i}   {rows[i]['seconds']:.3f}s"
            draw.text((l+w//2, t+h+12), label, anchor="mm", fill=ink, font=font)
    canvas.save(out, quality=92, subsampling=0)


def scan(path, out, args):
    rows, thumbs, report = decode(path)
    out.mkdir(exist_ok=True, parents=True)
    count = len(rows)
    hits = candidates(rows, args.peaks)
    manual = sorted(set(i for i in args.at if 0 <= i < count))
    # Sample by presentation time, including both endpoints, even for VFR.
    times = np.array([r["seconds"] for r in rows])
    picks = sorted(set(int(np.argmin(abs(times-t))) for t in np.linspace(0, times[-1], min(12, count))))
    cols = min(4, len(picks))
    board(out / "overview.jpg", rows, thumbs, [picks[i:i+cols] for i in range(0, len(picks), cols)])
    strips = []
    targets = sorted(set(hits + manual))
    for offset in range(0, len(targets), 6):
        selected = targets[offset:offset+6]
        filename = f"strips-{offset//6+1:02d}.jpg"
        board(out / filename, rows, thumbs, [range(i-2, i+3) for i in selected], selected)
        strips.append(dict(file=filename, centers=selected))
    for row in rows:
        row["candidate"] = int(row["frame"] in hits)
        row["requested"] = int(row["frame"] in manual)
    with (out / "frames.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        for row in rows:
            writer.writerow({k: round(v, 8) if isinstance(v, float) else v for k, v in row.items()})
    report.update(source=str(path), folder=out.name, candidates_by_score=hits,
                  requested=manual, outside_clip=sorted(set(args.at)-set(manual)),
                  overview=picks, strips=strips)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("path", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--at", type=int, nargs="+", default=[], help="Also inspect these zero-based frames.")
    parser.add_argument("--peaks", type=int, default=6, help="Maximum candidates per video. Use 0 for manual only.")
    args = parser.parse_args()
    if args.peaks < 0:
        parser.error("--peaks must be nonnegative")
    root = args.path.resolve()
    paths = [root] if root.is_file() else sorted(
        p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in VIDEO)
    if not paths:
        parser.error("No local video found.")
    args.out.mkdir(exist_ok=True, parents=True)
    results = []
    for path in paths:
        key = hashlib.sha256(str(path).encode()).hexdigest()[:10]
        folder = args.out / f"{path.stem[:45]}-{key}"
        try:
            report = scan(path, folder, args)
            print(folder, report["decoded_frames"], "frames. Inspect", report["candidates_by_score"],
                  "Outside clip", report["outside_clip"], flush=True)
        except (ValueError, OSError, RuntimeError) as error:
            report = dict(source=str(path), error=str(error))
            print(path, error, flush=True)
        results.append(report)
    index = dict(
        coverage="All decoded video frames scored against their predecessor except frame 0. Boards sample these frames. Audio is excluded.",
        timing="Zero-based frames, seconds relative to first presentation. interval_ms gives minimum, median, maximum. Unknown duration is null.",
        interpretation="Inspect candidates in context. Cuts, camera movement and lighting can produce peaks. These scores cannot establish a hit or a lens setting.",
        metrics="64x64 RGB thumbnails, 0 to 255. Luma uses Rec.709 weights. Chroma is channel range. Deltas are signed. Score = mean absolute RGB change + |delta luma| + 0.7 * |delta chroma| + 4 * pulse. Pulse sums luma and chroma excursions outside the range of frames two steps either side. Peaks separated by at least 120 ms.",
        videos=results)
    (args.out / "index.json").write_text(json.dumps(index, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    return int(any("error" in item for item in results))


if __name__ == "__main__":
    raise SystemExit(main())
