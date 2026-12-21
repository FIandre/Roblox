"""Encode and verify Flashpoint. Run with Python 3.11 after the 1080 × 1920 render.

    python -B release.py
    python -B release.py check     # verify the existing export only
"""
from pathlib import Path
import hashlib
import json
import re
import subprocess as sp
import sys

import imageio_ffmpeg
import numpy as np

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
FF = [imageio_ffmpeg.get_ffmpeg_exe(), '-nostdin', '-hide_banner', '-nostats', '-xerror', '-y']
FRAMES = ROOT / 'Build/renders/print'
AUDIO = ROOT / 'Audio/mix.wav'
OUT = ROOT / 'Gojo vs Sukuna - Flashpoint 10.mp4'
COUNT = 2406
CLOCK = 12000
BLACK = list(range(2394, 2406))
GALLERY = [5,213,291,360,456,576,600,624,644,662,667,676,704,816,831,840,
           904,958,1051,1104,1512,1536,1560,1632,1956,1957,1990,2040,2063,2070,2107,2134,2162,2163,2373]
# Both rates have an integer number of ticks on the 120 Hz editing clock.
# Present f5 one 120 Hz tick early so the first caption and MP3 both start at 200 ms.
# Apply the caption after retiming so its last image precedes frame 2394.
FILTER = ("scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,"
          "format=yuv420p,settb=1/120,setpts='if(lt(N,1536),N*5-eq(N,5),7680+(N-1536)*4)',ass=English.ass")


def encode_options():
    # Disabling B-frame reordering also keeps packet durations exact across the rate change.
    return ['-map', '0:v:0', '-map', '1:a:0', '-vf', FILTER, '-fps_mode', 'vfr',
            '-enc_time_base:v', '1:120', '-video_track_timescale', str(CLOCK),
            '-c:v', 'libx264', '-threads:v', '10', '-preset', 'veryfast', '-crf', '15',
            '-bf', '0', '-g', '90', '-force_key_frames', '5,7,8.875,10,12.125,13,15,19,20,21,22,24,25,26,27.583333,28,34,35,39,45,46,58,62,63,64,64.8,66,67,67.2,67.6,68.1,68.4,69.4,72,75,77,78,80,81,81.8,82,84,84.9,88,90,92.6',
            '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709',
            '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '320k', '-movflags', '+faststart',
            '-metadata', 'title=Gojo vs Sukuna | Flashpoint 10']


def encode():
    for n in range(COUNT):
        p = FRAMES / f'{n:04d}.jpg'
        if not p.is_file() or not p.stat().st_size:
            raise FileNotFoundError(p)
    sp.run([*FF, '-v', 'error', '-filter_threads', '6', '-framerate', '30', '-start_number', '0',
            '-i', FRAMES / '%04d.jpg', '-i', AUDIO, '-frames:v', str(COUNT),
            *encode_options(), OUT], cwd=SRC, check=True)
    print(f'Encoded {OUT.name} ({OUT.stat().st_size:,} bytes)', flush=True)


def inspect_picture(path, sheet, size=(1080, 1920)):
    # One pass. Full-resolution YUV extrema establish uniform, neutral black.
    # A small copy of every decoded frame checks movement and unexpected blackouts.
    select = '+'.join(f'eq(n,{n})' for n in GALLERY)
    graph = ("[0:v]showinfo=checksum=0,split=3[all][dark][shots];"
             "[all]scale=144:256:flags=area,format=gray[small];"
             "[dark]select='between(n,2394,2405)',"
             "signalstats,metadata=mode=print,nullsink;"
             f"[shots]select='{select}',scale=216:384:flags=lanczos,"
             "tile=5x7:padding=3:color=0x070810[gallery]")
    result = sp.run([*FF, '-filter_complex_threads', '5', '-i', path, '-filter_complex', graph,
                     '-map', '[gallery]', '-frames:v', '1', '-q:v', '1', sheet,
                     '-map', '[small]', '-fps_mode', 'passthrough', '-f', 'rawvideo', '-'],
                    cwd=SRC, capture_output=True)
    log = result.stderr.decode(errors='replace')
    if result.returncode:
        raise RuntimeError(log[-2200:])
    assert f'config in time_base: 1/{CLOCK},' in log, log[:1500]
    entries = re.findall(r'n:\s*(\d+) pts:\s*(\d+) pts_time:\S+\s+duration:\s*(\d+).*? s:(\d+)x(\d+) ', log)
    assert len(entries) == COUNT, (len(entries), log[:1800])
    cursor = 0
    for n, row in enumerate(entries):
        tick = CLOCK // (24 if n < 1536 else 30) + (int(n==5)-int(n==4))*(CLOCK//120)
        assert tuple(map(int, row)) == (n, cursor, tick, *size), (n, cursor, row)
        cursor += tick
    assert cursor == CLOCK * 930 // 10
    for channel, expected in [('Y', 16), ('U', 128), ('V', 128)]:
        for test in ['MIN', 'MAX']:
            key = channel + test
            vals = re.findall(r'lavfi.signalstats\.' + key + r'=(\d+)', log)
            assert list(map(int, vals)) == [expected] * len(BLACK), (key, vals)
    images = np.frombuffer(result.stdout, dtype=np.uint8).reshape(-1, 256, 144)
    assert len(images) == COUNT
    dark = np.flatnonzero(images.max(axis=(1, 2)) == 0).tolist()
    assert dark == BLACK, dark
    white_cut=(np.flatnonzero(images[1619:1638].min(axis=(1,2))>=251)+1619).tolist()
    assert white_cut==list(range(1626,1632)),white_cut
    changes = np.abs(np.diff(images.astype(np.int16), axis=0)).mean((1, 2))
    return dict(size=size, frames=COUNT, duration_seconds=cursor / CLOCK, ticks_per_second=CLOCK,
                caption_start_seconds=.2,timestamps_and_durations_checked=len(entries), rates=[dict(first=0, frames=1536, fps=24),
                dict(first=1536, frames=870, fps=30)], black_frames=dark,
                black_seconds=[[92.6, 93.0]], black_yuv=[16, 128, 128],
                gallery=GALLERY, white_cut_frames=white_cut,white_interval_s=[67,67.2],repeated=(np.flatnonzero(changes == 0)+1).tolist(),
                flashes=np.flatnonzero(images.mean((1, 2)) > 237).tolist(),
                largest_changes=(np.argsort(changes)[-26:]+1).tolist())


def check():
    print('Verifying every presentation time, the final black interval and the decoded soundtrack.', flush=True)
    stats = inspect_picture(OUT, ROOT / 'Review.jpg')
    with OUT.open('rb') as file:
        stats.update(movie=OUT.name, sha256=hashlib.file_digest(file, 'sha256').hexdigest(), bytes=OUT.stat().st_size)
    sp.run([sys.executable, '-B', ROOT / 'Audio/verify.py', OUT], cwd=SRC, check=True)
    audio = json.loads((ROOT / 'Audio/Export check.json').read_text(encoding='utf-8'))
    assert audio['duration_error_samples'] == 0 and audio['decoded_frames'] == 4464000
    assert audio['white']['samples']==9600 and audio['white']['post_white_lag']==0
    assert abs(audio['mono_change_db']) < 3 and audio['meter']['dBTP'] < 0
    stats['audio'] = audio
    report = ROOT / 'Verification.json'
    report.write_text(json.dumps(stats, indent=2) + '\n', encoding='utf-8')
    print(f'Passed. {stats["frames"]} frames in {stats["duration_seconds"]:.3f} s. {report}', flush=True)


if __name__ == '__main__':
    if 'check' not in sys.argv:
        encode()
    check()
