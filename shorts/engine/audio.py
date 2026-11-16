"""Music bed + sound design + voice -> mix.wav at -15 LUFS, music 7 dB under the voice, true peak under -1 dB.
The bed is original (synthesised here, nothing to licence) and exactly as long as the video, so the loop never restarts it.
Set "music": {"file": "..."} in the episode to use your own bed instead."""
import sys, json, subprocess
import numpy as np, soundfile as sf, pyloudnorm as pyln, scipy.signal as ss
from common import load, out, path

SR = 44100
PROGS = [  # (root midi, triad) x4, two bars each
    [(57, [57, 60, 64]), (53, [53, 57, 60]), (48, [48, 52, 55]), (55, [55, 59, 62])],  # Am F C G
    [(50, [50, 53, 57]), (58, [58, 62, 65]), (53, [53, 57, 60]), (48, [48, 52, 55])],  # Dm Bb F C
    [(52, [52, 55, 59]), (48, [48, 52, 55]), (55, [55, 59, 62]), (50, [50, 54, 57])],  # Em C G D
]
midi = lambda m: 440 * 2 ** ((m - 69) / 12)


def synth_bed(dur, seed=0):
    rng = np.random.default_rng(7 + seed)
    N = int(round(dur * SR)); bars = max(8, 4 * round(dur * 2 / 4 / 4))  # ~120 bpm, multiple of 4 bars
    beat = N / (bars * 4); mix = np.zeros((N, 2)); prog = PROGS[seed % len(PROGS)]

    def add(sig, at, pan=0.0, gain=1.0):
        idx = (np.arange(len(sig)) + int(at)) % N  # circular: the end flows into the start
        mix[idx, 0] += sig * gain * (1 - max(0, pan)); mix[idx, 1] += sig * gain * (1 + min(0, pan))

    env = lambda L, a, d: np.minimum(1, np.arange(L) / SR / a) * np.exp(-np.arange(L) / SR / d)

    def saw(f, L, det=0.0):
        t = np.arange(L) / SR
        return sum(2 * ((t * f * (1 + d)) % 1) - 1 for d in (-det, 0, det)) / 3

    t = np.arange(int(.35 * SR)) / SR
    kick = np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(50 + 110 * np.exp(-t / .03)) / SR) * np.exp(-t / .18))
    t = np.arange(int(.25 * SR)) / SR
    snare = rng.standard_normal(len(t)) * np.exp(-t / .07) * .7 + np.sin(2 * np.pi * 190 * t) * np.exp(-t / .05) * .5

    def hat(o):
        L = int((.18 if o else .05) * SR); n = np.diff(np.concatenate([[0], rng.standard_normal(L)]))
        return n * np.exp(-np.arange(L) / SR / (.06 if o else .012)) * .5

    for bar in range(bars):
        b0 = bar * 4 * beat; root, chord = prog[(bar // 2) % 4]
        for q in range(4):
            add(kick, b0 + q * beat, gain=.9)
            if q in (1, 3): add(snare, b0 + q * beat, gain=.55)
        for s in range(16):
            add(hat(s % 4 == 2), b0 + s * beat / 4, pan=.3, gain=.35 if s % 2 else .22)
            L = int(beat / 4 * .9); f = midi(root - 24 + (12 if s % 4 == 3 else 0))
            add(np.tanh(1.5 * (np.sin(2 * np.pi * f * np.arange(L) / SR) + .4 * saw(f, L))) * env(L, .003, .09), b0 + s * beat / 4, gain=.42)
        seq = chord + [chord[1] + 12, chord[2] + 12, chord[1] + 12, chord[0] + 12, chord[2]]
        for e in range(8):
            L = int(beat * .45)
            add(saw(midi(seq[e] + 12), L, .004) * env(L, .002, .09), b0 + e * beat / 2, pan=-.35 if e % 2 else .35, gain=.16)
        L = int(4 * beat); pad = sum(saw(midi(n), L, .006) for n in chord) / 3
        add(pad * np.minimum(1, np.arange(L) / (.3 * SR)) * np.minimum(1, (L - np.arange(L)) / (.3 * SR)), b0, gain=.10)
    pump = np.ones(N)
    for q in range(bars * 4):
        L = int(beat * .6); idx = (np.arange(L) + int(q * beat)) % N
        pump[idx] = np.minimum(pump[idx], .45 + .55 * np.minimum(1, np.arange(L) / L * 1.4))
    mix *= pump[:, None] ** .6
    return mix / (np.abs(mix).max() * 1.12)


def sfx_track(tl):
    """Whoosh into every item header, a low hit on it, a soft blip on every mock-up."""
    N = int(round(tl['dur'] * SR)); x = np.zeros(N); rng = np.random.default_rng(3)

    def put(sig, t):
        a = int(t * SR)
        if a < 0: sig, a = sig[-a:], 0
        sig = sig[:max(0, N - a)]; x[a:a + len(sig)] += sig

    L = int(.30 * SR); t = np.arange(L) / SR
    noise = rng.standard_normal(L)
    whoosh = np.zeros(L)
    for k in range(6):  # band sweeping up
        lo = 300 * 2 ** k / 1.0; hi = min(lo * 2, SR / 2 - 100)
        b, a = ss.butter(2, [lo, hi], btype='band', fs=SR)
        centre = k / 5
        whoosh += ss.lfilter(b, a, noise) * np.exp(-((t / t[-1] - .15 - .8 * centre) / .22) ** 2)
    whoosh *= (t / t[-1]) ** 1.5; whoosh /= np.abs(whoosh).max()
    t = np.arange(int(.32 * SR)) / SR
    hit = np.tanh(3 * np.sin(2 * np.pi * np.cumsum(45 + 90 * np.exp(-t / .04)) / SR)) * np.exp(-t / .12)
    t = np.arange(int(.07 * SR)) / SR
    blip = np.sin(2 * np.pi * np.cumsum(700 + 900 * t / t[-1]) / SR) * np.exp(-t / .025)
    for h in tl['headers'] + [dict(t0=tl['ask'])]:
        put(whoosh * .22, h['t0'] - .30); put(hit * .45, h['t0'])
    for m in tl['mocks']:
        if m['t0'] > .3: put(blip * .10, m['t0'] + .05)
    return np.stack([x, x], 1)


def main():
    ep = load(sys.argv[1]); tl = json.load(open(out(ep, 'timeline.json')))
    v, sr = sf.read(out(ep, 'voice.wav'))
    v = ss.resample_poly(v, SR, sr); v = np.stack([v, v], 1)
    mcfg = ep.get('music', {})
    if mcfg.get('file'):
        m, msr = sf.read(path(ep, mcfg['file']), always_2d=True)
        m = ss.resample_poly(m, SR, msr)[:, :2]; m = np.repeat(m, 2, 1) if m.shape[1] == 1 else m
        m = np.tile(m, (int(np.ceil(tl['dur'] * SR / len(m))), 1))
    else:
        m = synth_bed(tl['dur'], mcfg.get('seed', 0))
    n = int(round(tl['dur'] * SR)); m = m[:n]
    v = np.pad(v, ((0, max(0, n - len(v))), (0, 0)))[:n]
    meter = pyln.Meter(SR)
    Lv = meter.integrated_loudness(v)
    m = m * 10 ** (((Lv - mcfg.get('under_db', 7)) - meter.integrated_loudness(m)) / 20)
    mix = v + m + sfx_track(tl)
    # loop seam: ease the last second and the first second toward each other so the replay has no level jump
    k = int(.3 * SR); rms = lambda s: np.sqrt((s ** 2).mean()) + 1e-9
    half = np.clip(20 * np.log10(rms(mix[:k]) / rms(mix[-k:])) / 2, -3, 3)
    ramp = np.linspace(0, 1, SR)[:, None]
    mix[-SR:] *= 10 ** (half * ramp / 20); mix[:SR] *= 10 ** (-half * ramp[::-1] / 20)
    mix *= 10 ** ((-15 - meter.integrated_loudness(mix)) / 20)
    pre = out(ep, 'mix_pre.wav'); sf.write(pre, mix.astype(np.float32), SR)
    ln = 'loudnorm=I=-15:TP=-2:LRA=20'
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', pre, '-af', ln + ':print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(r[r.rfind('{'):r.rfind('}') + 1])
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', pre, '-af',
                    f"{ln}:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true",
                    '-ar', '48000', out(ep, 'mix.wav')], check=True)
    print(f'audio: voice {Lv:.1f} LUFS, music {mcfg.get("under_db", 7)} dB under, mixed to -15 LUFS')


if __name__ == '__main__':
    main()
