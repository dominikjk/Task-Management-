"""One voice take -> tightened pauses -> Whisper check against the script -> word timings.
usage: voice.py <episode.json>     exits 2 if the take does not match the script word for word."""
import sys, os, re, json, subprocess, difflib, hashlib
import numpy as np, soundfile as sf
from common import load, out, voice_text, screen_words, norm, say_map

WPM_LO, WPM_HI, WPM_AIM = 240, 265, 255


def tighten(src, dst, keep):
    """Shorten every silence over 0.25 s to `keep` seconds, cutting only inside the silence."""
    x, sr = sf.read(src)
    log = subprocess.run(['ffmpeg', '-hide_banner', '-i', src, '-af', 'silencedetect=n=-40dB:d=0.25', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    st = [float(v) for v in re.findall(r'silence_start: (-?[\d.]+)', log)]
    en = [float(v) for v in re.findall(r'silence_end: ([\d.]+)', log)]
    mask = np.ones(len(x), bool)
    for s, e in zip(st, en):
        if s <= 0.01:
            mask[:max(0, int((e - 0.01) * sr))] = False  # voice starts on frame 1
        elif e - s > keep:
            a = int((s + keep / 2) * sr)
            mask[a:a + int((e - s - keep) * sr)] = False
    y = x[mask]
    loud = np.where(np.abs(y) > 10 ** (-40 / 20))[0]
    y = y[:loud[-1] + int(0.02 * sr)]  # last word ends within 0.05 s of the cut
    sf.write(dst, y, sr)
    return len(y) / sr


def longest_pause(wav):
    log = subprocess.run(['ffmpeg', '-hide_banner', '-i', wav, '-af', 'silencedetect=n=-40dB:d=0.1', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    d = [float(v) for v in re.findall(r'silence_duration: ([\d.]+)', log)]
    return max(d) if d else 0.0


def synth_kokoro(text, voice, speed, dst, cache={}):
    from kokoro import KPipeline
    if 'p' not in cache:
        cache['p'] = KPipeline(lang_code='a', repo_id='hexgrad/Kokoro-82M')
    aud = [a.numpy() if hasattr(a, 'numpy') else a for _, _, a in cache['p'](text, voice=voice, speed=speed, split_pattern=r'\n+')]
    sf.write(dst, np.concatenate(aud), 24000)


def synth_elevenlabs(text, voice_id, dst):
    """Paid. Untested in this build. Needs ELEVENLABS_API_KEY (or a network secret for api.elevenlabs.io)."""
    import urllib.request
    req = urllib.request.Request(
        f'https://api.elevenlabs.io/v1/text-to-speech/{voice_id}?output_format=pcm_24000',
        data=json.dumps({'text': text, 'model_id': 'eleven_multilingual_v2'}).encode(),
        headers={'xi-api-key': os.environ.get('ELEVENLABS_API_KEY', 'placeholder'), 'Content-Type': 'application/json'})
    pcm = np.frombuffer(urllib.request.urlopen(req).read(), dtype='<i2').astype(np.float32) / 32768
    sf.write(dst, pcm, 24000)


def align(ep, wav):
    from faster_whisper import WhisperModel
    say = say_map(ep)
    w16 = out(ep, 'voice16k.wav')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', wav, '-ar', '16000', '-ac', '1', w16], check=True)
    a, _ = sf.read(w16, dtype='float32')
    model = WhisperModel('large-v3-turbo', device='cpu', compute_type='int8')
    prompt = ep.get('voice', {}).get('prompt') or ', '.join(say.keys())
    segs, _ = model.transcribe(a, word_timestamps=True, language='en', vad_filter=False, initial_prompt=prompt)
    heard = [(t, w.start, w.end) for sg in segs for w in sg.words for t in norm(w.word, say)]
    sw = screen_words(ep)
    stoks, sidx = [], []
    for i, (w, _) in enumerate(sw):
        for t in norm(w, say):
            stoks.append(t); sidx.append(i)
    sm = difflib.SequenceMatcher(a=stoks, b=[h[0] for h in heard], autojunk=False)
    bad = [(op, stoks[i1:i2], [h[0] for h in heard[j1:j2]]) for op, i1, i2, j1, j2 in sm.get_opcodes() if op != 'equal']
    if bad:
        return None, bad
    st, en = [None] * len(sw), [None] * len(sw)
    for k, wi in enumerate(sidx):
        s, e = heard[k][1], heard[k][2]
        st[wi] = s if st[wi] is None else min(st[wi], s)
        en[wi] = e if en[wi] is None else max(en[wi], e)
    st[0] = 0.0
    return [dict(w=w, b=b, s=round(st[i], 3), e=round(en[i], 3)) for i, (w, b) in enumerate(sw)], []


def main():
    ep = load(sys.argv[1]); v = ep.get('voice', {})
    text = voice_text(ep)
    n_words = sum(len(b['text'].split()) for b in ep['script'])
    key = hashlib.sha1((text + json.dumps(v, sort_keys=True)).encode()).hexdigest()
    meta_p = out(ep, 'voice.json')
    if os.path.exists(meta_p) and json.load(open(meta_p)).get('key') == key and '--force' not in sys.argv:
        print('voice: unchanged, reusing take'); return
    open(out(ep, 'voice_script.txt'), 'w').write(text)
    raw, wav = out(ep, 'voice_raw.wav'), out(ep, 'voice.wav')
    engine = v.get('engine', 'kokoro')
    if engine == 'elevenlabs':
        if '--confirm-paid' not in sys.argv:
            sys.exit(f'ElevenLabs take = {len(text)} characters (about {len(text)} credits). Re-run with --confirm-paid.')
        synth_elevenlabs(text, v['voice'], raw)
        dur = tighten(raw, wav, v.get('pause', 0.22)); speed = 1.0
    else:
        speed = v.get('speed', 1.12)
        for attempt in range(4):
            synth_kokoro(text, v.get('voice', 'am_fenrir'), speed, raw)
            dur = tighten(raw, wav, v.get('pause', 0.22))
            wpm = n_words / dur * 60
            print(f'voice: speed {speed:.3f} -> {dur:.2f}s, {wpm:.0f} wpm')
            if WPM_LO + 3 <= wpm <= WPM_HI - 1:
                break
            speed *= WPM_AIM / wpm
    wpm = n_words / dur * 60
    if wpm < WPM_LO:  # last resort: at most 1.12x time-stretch
        f = min(1.12, WPM_AIM / wpm)
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', wav, '-af', f'atempo={f}', out(ep, 'v_fast.wav')], check=True)
        os.replace(out(ep, 'v_fast.wav'), wav); dur = sf.info(wav).duration; wpm = n_words / dur * 60
    words, bad = align(ep, wav)
    if bad:
        print('VOICE DOES NOT MATCH SCRIPT. Reword or add a voice.fix entry, then re-run:')
        for b in bad:
            print('  ', b)
        sys.exit(2)
    json.dump(words, open(out(ep, 'words.json'), 'w'), ensure_ascii=False)
    meta = dict(key=key, dur=round(dur, 3), words=n_words, wpm=round(wpm, 1), speed=round(speed, 3),
                longest_pause=round(longest_pause(wav), 3), chars=len(text))
    json.dump(meta, open(meta_p, 'w'))
    print('voice: OK, transcript matches script.', meta)


if __name__ == '__main__':
    main()
