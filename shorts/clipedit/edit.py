"""Reframe the drawbridge clip to 9:16, add a slow-mo replay of the launch, brand overlay, sound hits, -14 LUFS."""
import subprocess, json, os, numpy as np, soundfile as sf, scipy.signal as ss, pyloudnorm as pyln
from PIL import Image
SRC = os.environ['SRC']; OUT = os.environ['OUT']; OV = os.environ['OVDIR']; W = int(os.environ.get('W', 1080)); H = W * 16 // 9
FPS = 30; SW, SH = 1080, 920
# source frames
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', SRC, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
F = [Image.frombuffer('RGB', (SW, SH), raw[i:i + SW * SH * 3]) for i in range(0, len(raw) - SW * SH * 3 + 1, SW * SH * 3)]
NS = len(F); dur = NS / FPS
CUT = 6.875; L0, L1 = 6.85, 8.15  # launch (source seconds)
keys = [(0, .44), (2.9, .44), (3.9, .34), (6.3, .37), (CUT - .01, .40), (CUT, .46), (8.2, .46), (8.8, .37), (dur, .37)]
def cx_at(t):
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if a <= t <= b: return x + (y - x) * (t - a) / max(1e-6, b - a)
    return keys[-1][1]
# output timeline: (source time, zoom, cx override, cy) per output frame
plan = []
for f in range(int(L1 * FPS)): plan.append((f / FPS, 1.0, None, .5, 'a'))
REP = 0.45; nrep = int((L1 - L0) / REP * FPS)
for k in range(nrep): plan.append((L0 + k * REP / FPS, 1.32, .50, .40, 'r'))
for f in range(int(L1 * FPS), NS): plan.append((f / FPS, 1.0, None, .5, 'b'))
t_launch = CUT; t_rep = L1; t_back = L1 + nrep / FPS; total = len(plan) / FPS
cuts = [0, CUT, t_rep, t_back]
spec = dict(flashes=[t_launch + .05, t_rep],
            tag=[dict(t0=t_rep, t1=t_back, html='REPLAY 0.5X 🔁')],
            mid=[dict(t0=3.2, t1=CUT, html='WAIT FOR IT <span class="emo">⏳</span>', wobble=1),
                 dict(t0=t_launch + .1, t1=t_rep, html='<span class="emo">💀💀💀</span>'),
                 dict(t0=t_back + .9, t1=total + 1, html='HER REACTION <span class="emo">😭</span>')])
json.dump(dict(spec=spec, total=total, fps=FPS), open(os.path.join(OV, '..', 'spec.json'), 'w'))
if os.environ.get('PLAN_ONLY'): print('plan', round(total, 2), 's'); raise SystemExit
ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                       '-i', os.environ['MIX'], '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                       '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for i, (ts, z, cxo, cy, seg) in enumerate(plan):
    t = i / FPS
    fr = F[min(NS - 1, int(round(ts * FPS)))]
    last_cut = max(c for c in cuts if c <= t + 1e-6)
    zz = z * (1 + .06 * max(0, 1 - (t - last_cut) / .14))          # punch-in on every cut
    if seg == 'r': zz *= 1 + .08 * (t - t_rep) / (t_back - t_rep)  # slow push during replay
    wh = SH / zz; ww = wh * 9 / 16
    cx = (cxo if cxo is not None else cx_at(ts)) * SW
    x0 = min(max(cx - ww / 2, 0), SW - ww); y0 = min(max(cy * SH - wh / 2, 0), SH - wh)
    im = fr.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + ww, y0 + wh))
    op = os.path.join(OV, f'{i:05d}.png')
    if os.path.exists(op):
        o = Image.open(op); o = o.resize((W, H), Image.LANCZOS) if o.size != (W, H) else o; im.paste(o, (0, 0), o)
    ff.stdin.write(im.tobytes())
ff.stdin.close(); ff.wait(); print('wrote', OUT, len(plan), 'frames', round(total, 2), 's')
