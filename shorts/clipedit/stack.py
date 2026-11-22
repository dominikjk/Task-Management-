"""Streamer clip -> 9:16 stack: facecam panel on top, gameplay panel below, brand overlay, punch-ins on impacts."""
import subprocess, json, os, sys
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sr import sr_resize
cfg = json.load(open(sys.argv[1])); SRC = cfg['src']; OUT = cfg['out']; OV = cfg['ovdir']; FPS = 30; W, H = 1080, 1920
SW, SH = map(int, subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', SRC], capture_output=True, text=True).stdout.strip().split(','))
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', SRC, '-vf', f'fps={FPS}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
n = len(raw) // (SW * SH * 3); split = cfg['layout']['split']
top, bot = cfg['top_box'], cfg['bottom_box']   # [x0,y0,x1,y1] in source px
hits = cfg['hits']
if cfg.get('plan_only'):
    json.dump(dict(total=n / FPS, fps=FPS, spec=dict(hook=cfg['hook'], who=cfg['who'], credit=cfg['credit'], layout=cfg['layout'],
                                                       flashes=hits, mid=cfg['mid'])), open(cfg['spec'], 'w')); print('frames', n); raise SystemExit
ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', cfg['mix'],
                       '-c:v', 'libx264', '-preset', 'slow', '-crf', '14', '-tune', 'film', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
def box_zoom(b, z, ax=.5, ay=.5):
    x0, y0, x1, y1 = b; w, h = (x1 - x0) / z, (y1 - y0) / z; cx, cy = x0 + (x1 - x0) * ax, y0 + (y1 - y0) * ay
    return (cx - w * ax, cy - h * ay, cx - w * ax + w, cy - h * ay + h)
for i in range(n):
    t = i / FPS; fr = Image.frombuffer('RGB', (SW, SH), raw[i * SW * SH * 3:(i + 1) * SW * SH * 3])
    hz = max([0] + [1 - (t - h) / .18 for h in hits if 0 <= t - h < .18])
    canvas = Image.new('RGB', (W, H))
    rs = (lambda b, sz: sr_resize(fr, b, sz)) if cfg.get('sr') else (lambda b, sz: fr.resize(sz, Image.LANCZOS, box=b))
    tp = rs(box_zoom(top, 1 + .04 * hz, .25, .45), (W, split)).filter(ImageFilter.UnsharpMask(1.5, 40, 2))
    canvas.paste(tp, (0, 0))
    bp = rs(box_zoom(bot, 1 + .10 * hz, .65, .6), (W, H - split))
    if i % 30 == 0: print('frame', i, '/', n, flush=True)
    canvas.paste(bp, (0, split))
    op = os.path.join(OV, f'{i:05d}.png')
    if os.path.exists(op): o = Image.open(op); canvas.paste(o, (0, 0), o)
    ff.stdin.write(canvas.tobytes())
ff.stdin.close(); ff.wait(); print('wrote', OUT, n, 'frames')
