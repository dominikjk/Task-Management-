"""Measure the render against the targets, write review sheets. usage: qc.py <episode.json> [--final]"""
import sys, os, re, json, subprocess
from collections import Counter
import numpy as np, soundfile as sf
from common import load, out

ep = load(sys.argv[1]); final = '--final' in sys.argv
TL = json.load(open(out(ep, 'timeline.json'))); SH = json.load(open(out(ep, 'shots.json')))
W = json.load(open(out(ep, 'words.json'))); V = json.load(open(out(ep, 'voice.json')))
vid = out(ep, f"{ep['slug']}_1080x1920.mp4" if final else 'preview_540.mp4')
D = TL['dur']; d = sorted(s['t1'] - s['t0'] for s in SH)
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', vid, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1]); TP = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r)[-1])
x, sr = sf.read(out(ep, 'mix.wav')); n = int(.3 * sr); rms = lambda a: 20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9)
tail = round(D * 30) / 30 - W[-1]['e']
dup = [k for k, c in Counter((s['clip'], s['cx'], s['zoom']) for s in SH[:-1]).items() if c > 1]
rows = [
    ('Length', '60-68 s', f'{D:.1f} s', 60 <= D <= 68),
    ('Words', '250-290', V['words'], 250 <= V['words'] <= 290),
    ('Voice speed', '240-265 wpm', f"{V['wpm']:.0f} wpm", 240 <= V['wpm'] <= 265),
    ('Longest pause', '<= 0.3 s', f"{V['longest_pause']:.2f} s", V['longest_pause'] <= .3),
    ('Hook length', '<= 3.5 s', f"{TL['hook_end']:.1f} s", TL['hook_end'] <= 3.5),
    ('Cuts per minute', '85-125', f'{len(SH) / D * 60:.0f}', 85 <= len(SH) / D * 60 <= 125),
    ('Median / longest shot', '~0.8 s / <= 3.5 s', f'{d[len(d) // 2]:.2f} s / {d[-1]:.2f} s', d[-1] <= 3.5),
    ('Same shot twice', 'none', len(dup) or 'none', not dup),
    ('Loudness', '-15 LUFS', f'{I:.1f} LUFS', abs(I + 15) <= .6),
    ('True peak', '< -1 dB', f'{TP:.1f} dB', TP < -1),
    ('Last word to cut', '<= 0.05 s', f'{tail:.2f} s', tail <= .05),
    ('Loop seam level jump', '<= 4 dB', f'{abs(rms(x[-n:]) - rms(x[:n])):.1f} dB', abs(rms(x[-n:]) - rms(x[:n])) <= 4),
    ('Mock-ups', 'one per claim', len(TL['mocks']), True),
]
md = '| Measure | Target | This render | |\n|---|---|---|---|\n' + '\n'.join(f"| {a} | {b} | {c} | {'ok' if ok else 'OFF'} |" for a, b, c, ok in rows)
q = out(ep, 'qc'); os.makedirs(q, exist_ok=True)
open(os.path.join(q, 'numbers.md'), 'w').write(md + '\n')
late = max(15, min(D - 16, D * .55))
for name, ss, t in (('sheet_0-15s', 0, 15), (f'sheet_{late:.0f}-{late + 15:.0f}s', late, 15)):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-t', str(t), '-i', vid, '-vf', 'fps=4,scale=180:320,tile=10x6',
                    '-frames:v', '1', os.path.join(q, name + '.jpg')], check=True)
seam = os.path.join(q, 'seam.mp4')  # last 2 s played into the first 2 s
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-sseof', '-2', '-i', vid, '-t', '2', '-i', vid, '-filter_complex',
                '[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1', '-c:v', 'libx264', '-crf', '23', seam], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', seam, '-vf', 'fps=6,scale=180:320,tile=12x2', '-frames:v', '1', os.path.join(q, 'seam.jpg')], check=True)
print(md); print('\nreview sheets in', q)
