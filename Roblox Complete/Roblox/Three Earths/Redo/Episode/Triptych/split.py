"""Portrait split for Three Earths, 3750..3899 at 30 fps. Run with python -P -B split.py."""
from contextlib import ExitStack, contextmanager
from pathlib import Path
import argparse
import subprocess
import os
import re
import numpy as np
from imageio_ffmpeg import get_ffmpeg_exe

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
FF = get_ffmpeg_exe()
W, H = 1080, 1920
LEFT = BASE / 'Escape' / 'Sync.mp4'
RIGHT = BASE / 'Tide' / 'Sync.mp4'
MIDDLE = BASE / 'Signal' / 'Ready.mp4'
DARK = (22, 131, 126)

def check_source(path, count):
    if not path.is_file():
        raise FileNotFoundError(path)
    info = subprocess.run([FF, '-nostdin', '-hide_banner', '-i', str(path)],
                          capture_output=True, text=True, errors='replace').stderr
    stream = next((line for line in info.splitlines() if ' Video: ' in line), '')
    if not re.search(r'\b1080x1920\b', stream) or '30 fps' not in stream or 'yuv420p' not in stream:
        raise ValueError(f'{path} expected 1080x1920 30fps yuv420p for {count} frames, got {stream}')

@contextmanager
def decoder(path, width):
    # Side crop origins are even. Keep the middle source wide for the handoff.
    crop = f'crop={width}:{H}:{(W-width)//2}:0'
    cmd = [FF, '-nostdin', '-v', 'error', '-xerror', '-threads', '2', '-i', str(path),
           '-an', '-vf', crop, '-fps_mode', 'passthrough', '-pix_fmt', 'yuv420p',
           '-threads', '1', '-f', 'rawvideo', 'pipe:1']
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        def read():
            need = width*H*3//2
            buf = proc.stdout.read(need)
            if len(buf) != need:
                raise RuntimeError(f'{path} ended early')
            flat = np.frombuffer(buf, dtype=np.uint8)
            n = width*H
            return (flat[:n].reshape(H,width),
                    flat[n:n+n//4].reshape(H//2,width//2),
                    flat[n+n//4:].reshape(H//2,width//2))
        try:
            yield read
            if proc.stdout.read(1) or proc.wait():
                raise RuntimeError(f'Unexpected trailing frame or decoder error in {path}')
        finally:
            if proc.poll() is None:
                proc.terminate()

def layout(f):
    # 2 * 221px opens between two moving halves. Use integer luma
    # boundaries and center the active image in each remaining panel.
    u = min(1., max(0., (f-3802)/18.))
    d = round(221 * u*u*(3.-2.*u))
    return 540-d, 540+d

def reed_offset(frame):
    # Track the planted glove through the first light, then the face as
    # his arm comes back. Preserve the late turn into the red warning.
    u = min(1., max(0., (frame-3824)/21.))
    v = min(1., max(0., (frame-3860)/38.))
    return 203 - 286*u*u*(3-2*u) + 98*v*v*(3-2*v)

def join(planes, left, right, middle, frame):
    low, high = layout(frame)
    for channel, plane in enumerate(planes):
        scale = 1 if channel == 0 else 2
        span = low if scale == 1 else (low+1)//2
        end = plane.shape[1] - span
        trim = (left[channel].shape[1]-span)//2
        scott = trim + round((540 - low)*60/(221*scale))
        plane[:, :span] = left[channel][:,scott:scott+span]
        r = right[channel].shape[1]-trim
        plane[:, end:] = right[channel][:,r-span:r]
        if end > span:
            if middle is None:
                plane[:,span:end] = DARK[channel]
            else:
                k = (middle[channel].shape[1] - (end-span))//2 + round(reed_offset(frame)/scale)
                plane[:,span:end] = middle[channel][:,k:k+end-span]
        # Keep three-pixel separators mirrored about the optical centre.
        if scale == 1:
            plane[:,low-1:low+2] = DARK[channel]
            plane[:,high-2:high+1] = DARK[channel]
        else:
            plane[:,span-1:span+1] = DARK[channel]
            plane[:,end-1:end+1] = DARK[channel]

def encode(check=False):
    output = HERE / ('Sides.mp4' if check else 'Triptych.mp4')
    partial = output.with_suffix(f'.{os.getpid()}.partial.mp4')
    for name in (LEFT,RIGHT):
        check_source(name,150)
    if not check:
        check_source(MIDDLE,100)
    assert layout(3802)==(540,540) and layout(3820)==(319,761)
    cmd = [FF, '-nostdin', '-v','error', '-n','-f','rawvideo','-pix_fmt','yuv420p',
           '-video_size','1080x1920','-framerate','30','-i','pipe:0','-an',
           '-c:v','libx264','-crf','12','-preset','veryfast','-threads','5',
           '-pix_fmt','yuv420p','-colorspace','bt709','-color_trc','bt709',
           '-color_primaries','bt709','-color_range','tv',
           '-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0',
           '-movflags','+faststart',str(partial)]
    buffer = np.empty(W*H*3//2, dtype=np.uint8)
    n = W*H
    planes = (buffer[:n].reshape(H,W), buffer[n:n+n//4].reshape(H//2,W//2),
              buffer[n+n//4:].reshape(H//2,W//2))
    with ExitStack() as stack:
        left = stack.enter_context(decoder(LEFT,540))
        right = stack.enter_context(decoder(RIGHT,540))
        mid = None if check else stack.enter_context(decoder(MIDDLE,880))
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:
            for frame in range(3750,3900):
                # Decode center 0 at f3800 even though its image is still masked.
                center = mid() if mid and frame >= 3800 else None
                join(planes, left(), right(), center, frame)
                enc.stdin.write(buffer)
            enc.stdin.close()
            if enc.wait():
                raise RuntimeError('H.264 encoder failed')
    os.replace(partial,output)
    print(f'{output} 150 frames, 1080x1920 at 30 fps, TV BT.709, no sound')

if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--check',action='store_true',help='Side framing only with an empty centre')
    encode(p.parse_args().check)

