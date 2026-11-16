"""Split a trailer into scenes and make a numbered contact sheet to pick shots and crop windows from.
usage: scenes.py <video> [threshold=0.30]  ->  media/scenes/<name>/{scenes.json, sheet_*.jpg}
Each scene in scenes.json is ready to paste into an episode's footage.clips as {"file", "in"}."""
import sys, os, re, json, subprocess
from PIL import Image, ImageDraw
src = os.path.abspath(sys.argv[1]); thr = float(sys.argv[2]) if len(sys.argv) > 2 else .30
name = os.path.splitext(os.path.basename(src))[0]
root = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'media', 'scenes', name); os.makedirs(root, exist_ok=True)
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout)
log = subprocess.run(['ffmpeg', '-hide_banner', '-i', src, '-vf', f"select='gt(scene,{thr})',showinfo", '-an', '-f', 'null', '-'], capture_output=True, text=True).stderr
cuts = [0.0] + [float(t) for t in re.findall(r'pts_time:([\d.]+)', log)] + [dur]
scenes = [dict(id=f'{name[:6]}_{i:03d}', file=os.path.relpath(src, os.path.dirname(root.split('/media/')[0] + '/x')), **{'in': round(a + .04, 2)}, len=round(b - a, 2))
          for i, (a, b) in enumerate(zip(cuts, cuts[1:])) if b - a >= .4]
json.dump(scenes, open(os.path.join(root, 'scenes.json'), 'w'), indent=1)
tw, th, cols = 320, 180, 6
for page in range(0, len(scenes), 48):
    part = scenes[page:page + 48]; sheet = Image.new('RGB', (cols * tw, -(-len(part) // cols) * th)); d = ImageDraw.Draw(sheet)
    for k, s in enumerate(part):
        tmp = os.path.join(root, '_f.jpg')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(s['in'] + min(.3, s['len'] / 2)), '-i', src, '-frames:v', '1', '-vf', f'scale={tw}:{th}', tmp])
        x, y = (k % cols) * tw, (k // cols) * th; sheet.paste(Image.open(tmp), (x, y))
        for g in range(1, 10): d.line([x + g * tw / 10, y, x + g * tw / 10, y + th], fill=(255, 255, 0) if g == 5 else (255, 255, 255, 90), width=1)
        d.rectangle([x, y, x + 150, y + 18], fill='black'); d.text((x + 3, y + 3), f"{s['id']}  {s['len']}s", fill='yellow')
    sheet.save(os.path.join(root, f'sheet_{page // 48 + 1}.jpg'), quality=85)
print(len(scenes), 'scenes ->', root)
