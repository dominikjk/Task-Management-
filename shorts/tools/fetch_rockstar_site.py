"""Download the official 4K stills from rockstargames.com/VI into media/rockstar_site (maker's own site only)."""
import re, os, subprocess, urllib.request
dst = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'media', 'rockstar_site'); os.makedirs(dst, exist_ok=True)
html = urllib.request.urlopen(urllib.request.Request('https://www.rockstargames.com/VI', headers={'User-Agent': 'Mozilla/5.0'})).read().decode('utf-8', 'ignore')
for p in sorted(set(re.findall(r'/VI/_next/static/media/[^"\\ )]+\.(?:jpg|webp|png)', html))):
    f = os.path.join(dst, os.path.basename(p))
    if not os.path.exists(f): subprocess.run(['curl', '-s', '-m', '120', '-o', f, 'https://www.rockstargames.com' + p])
print(len(os.listdir(dst)), 'files in', dst)
