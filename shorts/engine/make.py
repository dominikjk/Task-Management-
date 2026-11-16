"""One command: episode.json -> finished Short.
  python engine/make.py episodes/<slug>/episode.json            preview (540x960) + review sheets + numbers
  python engine/make.py episodes/<slug>/episode.json --final    also the 1080x1920 master and the cover
Run it with the Python that has the build tools installed (see setup.sh)."""
import sys, os, subprocess, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import load, out

def run(*cmd):
    print('>', ' '.join(os.path.basename(str(c)) for c in cmd[:3])); subprocess.run([str(c) for c in cmd], check=True, cwd=HERE)

ep_path = os.path.abspath(sys.argv[1]); final = '--final' in sys.argv
ep = load(ep_path); py = sys.executable; E = lambda f: os.path.join(HERE, f)
run(py, E('lint.py'), ep_path)
run(py, E('voice.py'), ep_path, *[a for a in sys.argv[2:] if a in ('--force', '--confirm-paid')])
run(py, E('timeline.py'), ep_path)
run(py, E('audio.py'), ep_path)
for w, scale, name in [(540, 0.5, 'preview_540.mp4')] + ([(1080, 1, f"{ep['slug']}_1080x1920.mp4")] if final else []):
    ov = out(ep, f'overlay_{w}'); shutil.rmtree(ov, ignore_errors=True)
    run('node', E('render.js'), out(ep, 'timeline.json'), ov, scale)
    run(py, E('compose.py'), ep_path, w, ov, out(ep, name))
    shutil.rmtree(ov, ignore_errors=True)
if final:
    run('node', E('cover.js'), ep_path, out(ep, 'cover.png'))
run(py, E('qc.py'), ep_path, *(['--final'] if final else []))
