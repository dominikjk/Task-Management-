import os, json, subprocess, numpy as np, soundfile as sf, scipy.signal as ss, pyloudnorm as pyln
SRC, OUT = os.environ['SRC'], os.environ['MIX']; SR = 48000
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', SRC, '-ar', str(SR), '-ac', '2', '/tmp/_a.wav'], check=True)
a, _ = sf.read('/tmp/_a.wav'); L0, L1, REP = 6.85, 8.15, 0.45
seg = a[int(L0 * SR):int(L1 * SR)]
slow = ss.resample_poly(seg, 20, 9, axis=0)               # 0.45x speed, pitched down (classic slow-mo)
b, aa = ss.butter(2, 3500, fs=SR); slow = ss.lfilter(b, aa, slow, axis=0) * 1.1
out = np.concatenate([a[:int(L1 * SR)], slow] + ([] if os.environ.get('END_ON_REPLAY') else [a[int(L1 * SR):]]))
rng = np.random.default_rng(1)
def put(sig, t, g):
    i = int(t * SR); sig = sig[:max(0, len(out) - i)]; out[i:i + len(sig)] += g * sig[:, None]
L = int(.35 * SR); tt = np.arange(L) / SR; n = rng.standard_normal(L)
bb, ab = ss.butter(2, [400, 6000], btype='band', fs=SR); whoosh = ss.lfilter(bb, ab, n) * (tt / tt[-1]) ** 2; whoosh /= np.abs(whoosh).max()
tt = np.arange(int(.5 * SR)) / SR; boom = np.tanh(3 * np.sin(2 * np.pi * np.cumsum(40 + 80 * np.exp(-tt / .05)) / SR)) * np.exp(-tt / .18)
rep_t = L1; back_t = L1 + len(slow) / SR
put(whoosh, 6.875 - .3, .35); put(boom, 6.92, .55)
put(whoosh, rep_t - .3, .3); put(boom, rep_t, .5)
if not os.environ.get('END_ON_REPLAY'): put(boom, back_t - .45, .3)
m = pyln.Meter(SR); out *= 10 ** ((-14 - m.integrated_loudness(out)) / 20)
sf.write('/tmp/_m.wav', out.astype(np.float32), SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/_m.wav', '-af', 'alimiter=limit=0.8:level=false', OUT], check=True)
print('audio', round(len(out) / SR, 2), 's')
