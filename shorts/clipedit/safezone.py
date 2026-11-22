"""Show a frame the way TikTok's player shows it on a tall phone: sides cropped (fills a 19.5:9 screen),
search/status bar on top, caption + ad bar at the bottom, action rail on the right. usage: safezone.py <video> <t> <out.jpg>"""
import sys, subprocess
from PIL import Image, ImageDraw
v, t, out = sys.argv[1], sys.argv[2], sys.argv[3]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', t, '-i', v, '-frames:v', '1', '/tmp/_sz.png'], check=True)
im = Image.open('/tmp/_sz.png').convert('RGB').resize((1080, 1920))
side = round(1080 * (1 - (9 / 19.5) / (9 / 16)) / 2)          # ~97 px each side hidden
ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
for box in [(0, 0, side, 1920), (1080 - side, 0, 1080, 1920)]: d.rectangle(box, fill=(255, 0, 0, 150))  # cropped off
d.rectangle((side, 0, 1080 - side, 215), fill=(255, 140, 0, 120))       # status + search bar
d.rectangle((side, 1480, 1080 - side, 1920), fill=(255, 140, 0, 120))   # name, caption, ad bar, views
d.rectangle((1080 - side - 120, 860, 1080 - side, 1480), fill=(255, 140, 0, 120))  # like/comment/save/share rail
im = Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB'); im.resize((540, 960)).save(out, quality=88)
print('hidden each side:', side, 'px; keep text inside x', side + 20, '-', 1080 - side - 20, ', y 230-1460')
