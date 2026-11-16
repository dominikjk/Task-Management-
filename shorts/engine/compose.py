"""Footage reframed to 9:16 (per-shot crop window, gentle drift, punch-in on each cut) + text layer -> mp4.
usage: compose.py <episode.json> <width> <overlay_dir> <out.mp4>
Sources can be stills or video files (a clip with "in": seconds plays from there)."""
import sys, json, subprocess, os
import numpy as np
from PIL import Image
from common import load, out, path

ep = load(sys.argv[1]); W = int(sys.argv[2]); H = W * 16 // 9; OV = sys.argv[3]; OUT = sys.argv[4]
TL = json.load(open(out(ep, 'timeline.json'))); SH = json.load(open(out(ep, 'shots.json'))); FPS = TL['fps']
NF = int(round(TL['dur'] * FPS))
FACE_Y = ep['footage'].get('face_y', .31)  # faces land here: under the top block, above mock-ups and captions
VIDEO = ('.mp4', '.mov', '.mkv', '.webm')

for s in SH:  # zoom in just enough to put the subject at FACE_Y
    z = s['zoom']
    if s.get('fy') is not None:
        for zz in [x / 100 for x in range(int(z * 100), 181, 5)]:
            wh = 1 / zz; y0 = min(max(s['fy'] - FACE_Y * wh, 0), 1 - wh); z = zz
            if FACE_Y - .08 <= (s['fy'] - y0) / wh <= FACE_Y + .06: break
    s['z'] = z

_stills = {}
def still(f):
    if f not in _stills: _stills[f] = Image.open(path(ep, f)).convert('RGB')
    return _stills[f]

def video_frames(f, t_in, n):
    p = path(ep, f)
    w, h = map(int, subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                                    '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip().split(',')[:2])
    pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(t_in), '-i', p, '-vf', f'fps={FPS}', '-frames:v', str(n),
                           '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    last = None
    for _ in range(n):
        buf = pr.stdout.read(w * h * 3)
        if len(buf) == w * h * 3: last = Image.frombuffer('RGB', (w, h), buf)
        yield last
    pr.stdout.close(); pr.wait()

y = np.linspace(0, 1, H)[:, None]  # darker behind the top block and the captions, for legibility
g = 0.55 * np.clip(1 - y / 0.26, 0, 1) ** 1.3 + 0.55 * np.exp(-((y - 0.75) / 0.10) ** 2)
grad = Image.fromarray((np.clip(g, 0, .7) * 255).astype(np.uint8).repeat(W, 1), 'L')
black = Image.new('RGB', (W, H), 'black')
ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                       '-i', out(ep, 'mix.wav'), '-c:v', 'libx264', '-preset', 'medium', '-crf', '18' if W >= 1080 else '23',
                       '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
f = 0
for k, s in enumerate(SH):
    f1 = NF if k == len(SH) - 1 else int(round(s['t1'] * FPS))
    is_video = s['file'].lower().endswith(VIDEO)
    frames = video_frames(s['file'], s.get('in', 0), f1 - f) if is_video else None
    while f < f1:
        t = f / FPS
        im = next(frames) if is_video else still(s['file']); iw, ih = im.size
        p = (t - s['t0']) / max(.01, s['t1'] - s['t0'])
        punch = 1 + .05 * max(0, 1 - (t - s['t0']) / .12)
        z = s['z'] * (1 + (0 if is_video else .05) * p) * punch
        wh = ih / z; ww = min(wh * 9 / 16, iw); wh = ww * 16 / 9
        cx = s['cx'] * iw + (.025 if k % 2 else -.025) * iw * (p - .5)
        cy = ih / 2 if s.get('fy') is None else (s['fy'] - FACE_Y / s['z']) * ih + wh / 2
        x0 = min(max(cx - ww / 2, 0), iw - ww); y0 = min(max(cy - wh / 2, 0), ih - wh)
        fr = im.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + ww, y0 + wh), reducing_gap=2.0)
        fr = Image.composite(black, fr, grad)
        op = os.path.join(OV, f'{f:05d}.png')
        if os.path.exists(op):
            o = Image.open(op)
            if o.size != (W, H): o = o.resize((W, H), Image.LANCZOS)
            fr.paste(o, (0, 0), o)
        ff.stdin.write(fr.tobytes()); f += 1
ff.stdin.close(); ff.wait()
print('compose: wrote', OUT, NF, 'frames')
