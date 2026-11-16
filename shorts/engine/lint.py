"""Check an episode file before any voice or render time is spent. usage: lint.py <episode.json>
Errors stop the build; warnings are things to look at."""
import sys, os, re
from common import load, path, say_map, screen_words, find

ep = load(sys.argv[1]); say = say_map(ep)
errs, warns = [], []
E, Wn = errs.append, warns.append
blocks = ep['script']
W = [dict(w=w, b=b) for w, b in screen_words(ep)]
first = {}
for i, w in enumerate(W):
    first.setdefault(w['b'], i)
lo = lambda b: first[b]
hi = lambda b: first.get(b + 1, len(W))

def has(phrase, a, b, what):
    try:
        return find(W, phrase, say, a, b)
    except KeyError:
        E(f'{what}: phrase "{phrase}" is not in that part of the script')

# script shape
types = [b['type'] for b in blocks]
items = [i for i, t in enumerate(types) if t == 'item']
if types[0] != 'hook' or types[-2:] != ['ask', 'loop'] or not items:
    E('script must be: hook, item..., ask, loop')
n = sum(len(b['text'].split()) for b in blocks)
if not 250 <= n <= 290: E(f'script is {n} words; target 250-290')
hook_n = len(blocks[0]['text'].split())
if hook_n > 12: Wn(f'hook is {hook_n} words; over 12 rarely fits in 3.5 s')
for k, i in enumerate(items):
    wn = len(blocks[i]['text'].split())
    if not 38 <= wn <= 60: Wn(f'item {k + 1} is {wn} words; aim for 45-55')
    if 'label' not in blocks[i]: E(f'item {k + 1} has no label')
if not blocks[-1]['text'].strip().lower().startswith('and in case you missed it'):
    Wn('loop line is not "And in case you missed it,"')
text = ' '.join(b['text'] for b in blocks)
for bad in ('hey guys', "what's up", 'welcome back', 'welcome to', 'subscribe', ep['brand']['name']):
    if bad.lower() in text.lower(): E(f'banned phrase in script: "{bad}"')
sents = [s for s in re.split(r'(?<=[.?!])\s+', text) if s.strip()]
long = [s for s in sents if len(s.split()) > 14]
if long: Wn(f'{len(long)} sentence(s) over 14 words, e.g. "{long[0][:60]}..."')
you = sum(bool(re.search(r"\byou('|\b)", s, re.I)) for s in sents) / len(sents)
if you < .45: Wn(f'only {you:.0%} of sentences say "you"; aim for most of them')
for m in re.findall(r'\d[\d,.]*', text):
    if len(re.sub(r'\D', '', m)) > 1 and not any(m in k for k in say):
        Wn(f'number "{m}" has no voice.say respelling; the voice may read it as digits')

# title, mock-ups, pins
for t in ep.get('title', []):
    has(t[1], lo(0), hi(0), 'title')
proved = set()
for m in ep.get('mocks', []):
    b = m.get('in')
    a, z = (lo(b), hi(b)) if b is not None and b in first else (0, len(W))
    i = has(m['at'], a, z, f"mock-up {m['kind']}")
    if i is None: continue
    proved.add(W[i]['b']); z = hi(W[i]['b'])
    for name, ph in m.get('cues', {}).items(): has(ph, i, z, f"mock-up {m['kind']} cue {name}")
    for r in m.get('rows', []):
        if isinstance(r, dict) and 'at' in r: has(r['at'], i, z, f"mock-up {m['kind']} row")
for k, i in enumerate(items):
    if i not in proved: Wn(f'item {k + 1} has no mock-up; every concrete claim needs one')

# footage
F = ep.get('footage', {})
for cid, c in F.get('clips', {}).items():
    if not os.path.exists(path(ep, c['file'])): E(f'clip {cid}: file not found: {c["file"]}')
need = ['hook'] + [str(k + 1) for k in range(len(items))] + ['outro']
for sec, b in zip(need, [0] + items + [len(blocks) - 2]):
    pool = F.get('pools', {}).get(sec)
    if not pool: E(f'footage.pools["{sec}"] is missing or empty'); continue
    for p in pool:
        if p[0] not in F['clips']: E(f'pool {sec}: unknown clip {p[0]}')
    words = sum(len(blocks[j]['text'].split()) for j in ([b, b + 1] if sec == 'outro' else [b]))
    shots = round(words / 260 * 60 / .66) + 1
    if len(pool) < shots: Wn(f'pool {sec} has {len(pool)} shots; this section needs about {shots} (shots would repeat)')
for ph, p in F.get('pins', {}).items():
    has(ph, 0, len(W), 'pin')
    if p[0] not in F['clips']: E(f'pin "{ph}": unknown clip {p[0]}')
if ep.get('cover', {}).get('clip') not in F.get('clips', {}): E('cover.clip is not a known clip')
if not os.path.exists(path(ep, ep['subject']['logo'])): E(f"subject logo not found: {ep['subject']['logo']}")

for w in warns: print('warning:', w)
for e in errs: print('ERROR:', e)
print(f'lint: {n} words, {len(items)} items, {len(ep.get("mocks", []))} mock-ups, {len(errs)} error(s), {len(warns)} warning(s)')
sys.exit(1 if errs else 0)
