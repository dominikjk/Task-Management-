"""episode.json + words.json -> timeline.json (captions, headers, mock-ups, progress) and shots.json (cut list).
Every time is keyed to a spoken word."""
import sys, re, json
import soundfile as sf
from common import load, out, path, say_map, find, clean, NB

FORMATS = {  # header prefix per format
    'list': lambda n: (f'{n}.', 'accent'),
    'checklist': lambda n: ('✔', 'accent'),
    'dont': lambda n: ('✘', 'bad'),
    'rules': lambda n: (f'RULE {n}:', 'accent'),
}
STOP = set("a an the and to of in on you your it it's is are that his so can just with there's what how they".split())


def build(ep):
    say = say_map(ep)
    W = json.load(open(out(ep, 'words.json')))
    dur = sf.info(out(ep, 'voice.wav')).duration
    blocks = ep['script']
    first = {}
    for i, w in enumerate(W):
        first.setdefault(w['b'], i)
    b_lo = lambda b: first[b]
    b_hi = lambda b: first.get(b + 1, len(W))
    T = lambda phrase, lo=0, hi=None: W[find(W, phrase, say, lo, hi)]['s']

    # sections: hook, items, outro (ask + loop)
    item_b = [i for i, b in enumerate(blocks) if b['type'] == 'item']
    ask_b = next(i for i, b in enumerate(blocks) if b['type'] == 'ask')
    hook_end, ask_t = W[b_lo(item_b[0])]['s'], W[b_lo(ask_b)]['s']
    bounds = [W[b_lo(b)]['s'] for b in item_b] + [ask_t, dur + 1]
    fmt = FORMATS[ep.get('format', 'list')]
    headers = []
    for k, b in enumerate(item_b):
        pre, tone = fmt(k + 1)
        headers.append(dict(prefix=pre, tone=tone, label=blocks[b]['label'].upper(), icon=blocks[b].get('icon', ''),
                            t0=bounds[k], t1=bounds[k + 1]))

    # captions: phrases split at punctuation, then even chunks of at most 6 words (2 lines x 3)
    phrases, cur = [], []
    for i, w in enumerate(W):
        cur.append(i)
        if re.search(r'[.,?!;:]$', w['w']) or (i + 1 < len(W) and W[i + 1]['b'] != w['b']):
            phrases.append(cur); cur = []
    if cur:
        phrases.append(cur)
    kw = {c: {clean(x.replace(' ', NB)) for x in ep.get('keywords', {}).get(k, [])} for c, k in (('G', 'good'), ('R', 'bad'))}
    color, groups = {}, []
    for ph in phrases:
        for i in ph:  # one coloured word per phrase, at most
            c = next((c for c in 'GR' if clean(W[i]['w']) in kw[c]), None)
            if c:
                color[i] = c; break
        n = -(-len(ph) // 6); size = -(-len(ph) // n)
        groups += [ph[k:k + size] for k in range(0, len(ph), size)]
    cap = []
    for g in groups:
        words = [dict(w=re.sub(r'[.,;:]$', '', W[i]['w']).replace(NB, ' ').upper(), t=round(max(0, W[i]['s'] - 0.03), 3),
                      c=color.get(i, 'W')) for i in g]
        cap.append(dict(words=words, t0=words[0]['t'], t1=round(W[g[-1]]['e'] + 0.06, 3),
                        split=(len(g) + 1) // 2 if len(g) > 3 else len(g)))
    for a, b in zip(cap, cap[1:]):
        a['t1'] = min(a['t1'], b['t0'])
    cap[-1]['t1'] = dur + 1

    # mock-ups: start on a phrase, hold until the next mock-up or the end of the section
    mocks, pos = [], 0
    for m in ep.get('mocks', []):
        m = json.loads(json.dumps(m))
        lo, hi = (b_lo(m['in']), b_hi(m['in'])) if 'in' in m else (pos, len(W))
        i = find(W, m.pop('at'), say, lo, hi); pos = i
        hi = b_hi(W[i]['b'])
        m['t0'] = round(max(0, W[i]['s'] - 0.05), 3)
        for name, ph in m.pop('cues', {}).items():
            m[name] = W[find(W, ph, say, i, hi)]['s']
        for r in m.get('rows', []):
            if isinstance(r, dict) and 'at' in r:
                r['t'] = W[find(W, r.pop('at'), say, i, hi)]['s']
        m.pop('in', None)
        mocks.append(m)
    for k, m in enumerate(mocks):
        nxt = mocks[k + 1]['t0'] if k + 1 < len(mocks) else dur + 1
        m['t1'] = round(min(nxt, min(e for e in bounds if e > m['t0'] + 0.1)), 3)

    title = [dict(w=t[0].upper(), t=round(max(0, T(t[1], 0, b_hi(0)) - 0.03), 3), c=(t[2] if len(t) > 2 else 'W'))
             for t in ep['title']]
    tl = dict(dur=dur, fps=30, format=ep.get('format', 'list'), brand=ep['brand'], cap=cap, headers=headers, mocks=mocks,
              hook_end=hook_end, ask=ask_t, title=title,
              assets=dict(logo='file://' + path(ep, ep['subject']['logo']),
                          watermark='file://' + path(ep, ep['brand']['watermark'])))
    json.dump(tl, open(out(ep, 'timeline.json'), 'w'), ensure_ascii=False, indent=1)
    return tl, W


def plan_shots(ep, tl, W):
    """A new shot every ~0.5-0.9 s, cutting on stressed words; forced cuts at section and mock-up starts."""
    say, F, dur = say_map(ep), ep['footage'], tl['dur']
    pc = dict(dict(min_gap=0.5, max_gap=0.78, split_over=0.95, split_to=0.65), **ep.get('pacing', {}))

    def section(t):
        if t < tl['hook_end'] - 1e-6: return 'hook'
        if t >= tl['ask'] - 1e-6: return 'outro'
        return str(next(k + 1 for k, h in enumerate(tl['headers']) if h['t0'] - 1e-6 <= t < h['t1'] - 1e-6))

    stressed = lambda w: clean(w) not in STOP and len(clean(w)) >= 3
    forced = sorted({0.0, tl['ask']} | {h['t0'] for h in tl['headers']} | {round(m['t0'] + .05, 3) for m in tl['mocks'] if m['t0'] > 0.2})
    cuts = [0.0]
    for w in W:
        t, gap = w['s'], w['s'] - cuts[-1]
        if any(abs(t - f) < .02 for f in forced) and gap >= .35:
            cuts.append(t); continue
        if min([f for f in forced if f > t + .02] or [dur]) - t < .45:
            continue
        if (gap >= pc['min_gap'] and stressed(w['w'])) or gap >= pc['max_gap']:
            cuts.append(t)
    split = []
    for a, b in zip(cuts, cuts[1:] + [dur]):
        n = max(1, round((b - a) / pc['split_to'])) if b - a > pc['split_over'] else 1
        split += [a + (b - a) * k / n for k in range(n)]
    cuts = split

    pins = {W[find(W, ph, say)]['s']: tuple(p) for ph, p in F.get('pins', {}).items()}
    pinned = set(pins.values())
    pools = {k: [tuple(p) for p in v] for k, v in F['pools'].items()}
    idx, used, last, shots = {k: 0 for k in pools}, set(), None, []
    for i, t0 in enumerate(cuts):
        t1 = cuts[i + 1] if i + 1 < len(cuts) else dur
        sec = section(t0 + .01)
        pick = next((p for pt, p in pins.items() if t0 - .05 <= pt < t1 - .05 and p not in used), None)
        if i == len(cuts) - 1:
            pick = shots[0]['_p']  # end on the first shot so the loop is seamless
        pool, tries = pools[sec], 0
        while pick is None:
            cand = pool[idx[sec] % len(pool)]; idx[sec] += 1; tries += 1
            if cand in pinned or (last and cand[0] == last[0]) or (cand in used and tries <= len(pool)):
                if tries < 3 * len(pool): continue
            if cand in used:
                print(f'WARNING: section {sec} ran out of shots at {t0:.1f}s; add more to footage.pools["{sec}"]')
            pick = cand
        used.add(pick); last = pick
        clip = F['clips'][pick[0]]
        shots.append(dict(t0=round(t0, 3), t1=round(t1, 3), clip=pick[0], file=clip['file'], **({'in': clip['in']} if 'in' in clip else {}),
                          cx=pick[1] if len(pick) > 1 else clip.get('cx', .5), zoom=pick[2] if len(pick) > 2 else 1.0,
                          fy=pick[3] if len(pick) > 3 else clip.get('fy'), sec=sec, _p=pick))
    for s in shots:
        s.pop('_p')
    json.dump(shots, open(out(ep, 'shots.json'), 'w'), indent=0)
    return shots


if __name__ == '__main__':
    ep = load(sys.argv[1])
    tl, W = build(ep)
    shots = plan_shots(ep, tl, W)
    d = sorted(s['t1'] - s['t0'] for s in shots)
    print(f"timeline: {tl['dur']:.2f}s, {len(tl['cap'])} caption groups, {len(tl['mocks'])} mock-ups, "
          f"{len(shots)} shots ({len(shots) / tl['dur'] * 60:.0f}/min, median {d[len(d) // 2]:.2f}s, max {d[-1]:.2f}s)")
