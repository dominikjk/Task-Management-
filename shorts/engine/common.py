"""Shared helpers: episode loading, text normalisation, phrase lookup."""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NUM = dict(zip('0 1 2 3 4 5 6 7 8 9 10'.split(),
               'zero one two three four five six seven eight nine ten'.split()))
NB = ' '


def load(ep_path):
    ep = json.load(open(ep_path, encoding='utf-8'))
    ep['_dir'] = os.path.dirname(os.path.abspath(ep_path))
    ep['_out'] = os.path.join(ROOT, 'out', ep['slug'])
    os.makedirs(ep['_out'], exist_ok=True)
    ep['brand'] = json.load(open(os.path.join(ROOT, 'brand', 'brand.json')))
    return ep


def out(ep, name):
    return os.path.join(ep['_out'], name)


def path(ep, p):
    """Resolve a path from the episode file: absolute, relative to the episode, or relative to shorts/."""
    if os.path.isabs(p):
        return p
    a = os.path.join(ep['_dir'], p)
    return a if os.path.exists(a) else os.path.join(ROOT, p)


def say_map(ep):
    return ep.get('voice', {}).get('say', {})


def _pat(k):
    return re.compile(r'(?<![A-Za-z0-9])' + r'\s*'.join(map(re.escape, k.split())) + r'(?![A-Za-z0-9])', re.I)


def _by_len(d):
    return sorted(d.items(), key=lambda kv: -len(kv[0]))


def voice_text(ep):
    """What the voice reads: screen script with names and numbers respelled."""
    say, fix = say_map(ep), ep.get('voice', {}).get('fix', {})
    parts = []
    for b in ep['script']:
        t = b['text']
        for k, v in _by_len(say):
            t = _pat(k).sub(v, t)
        for k, v in fix.items():
            t = t.replace(k, v)
        parts.append(t)
    return ' '.join(parts)


def norm(text, say):
    """Tokens for comparing script and transcript: lowercase, respelled, digits as words."""
    t = text.replace(NB, ' ').replace('’', "'")
    t = re.sub(r'\[([^\]]+)\]\(/[^)]*/\)', r'\1', t)  # Kokoro phoneme markup
    for k, v in _by_len(say):
        t = _pat(k).sub(' ' + v + ' ', t)
    t = re.sub(r'\d+', lambda m: ' ' + NUM.get(m.group(), m.group()) + ' ', t.lower())
    return re.sub(r"[^a-z0-9' ]", ' ', t.replace('-', ' ')).split()


def _join_multi(t, say):
    for k in sorted((k for k in say if ' ' in k), key=len, reverse=True):
        t = _pat(k).sub(lambda m: re.sub(r'\s+', NB, m.group()), t)
    return t


def screen_words(ep):
    """[(word, block index)] as shown in captions; multi-word names like 'GTA 6' stay one word."""
    say, words = say_map(ep), []
    for bi, b in enumerate(ep['script']):
        for w in re.split(r'[ \n\t]+', _join_multi(b['text'], say)):
            if w:
                words.append((w, bi))
    return words


def clean(w):
    return re.sub(r"[^a-z0-9']", '', w.lower())


def find(words, phrase, say, lo=0, hi=None):
    """Index of the first word of `phrase` in words[lo:hi] (list of dicts with 'w')."""
    hi = len(words) if hi is None else hi
    p = [clean(x) for x in re.split(r'[ \n\t]+', _join_multi(phrase, say)) if x]
    c = [clean(w['w']) for w in words]
    for i in range(lo, hi - len(p) + 1):
        if c[i:i + len(p)] == p:
            return i
    raise KeyError(f'phrase not found in script: "{phrase}" (words {lo}-{hi})')
