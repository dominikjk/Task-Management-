import sys, json, subprocess, numpy as np, soundfile as sf, scipy.signal as ss, pyloudnorm as pyln
cfg = json.load(open(sys.argv[1])); SR = 48000
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', cfg['src'], '-ar', str(SR), '-ac', '2', '/tmp/_s.wav'], check=True)
out, _ = sf.read('/tmp/_s.wav'); tt = np.arange(int(.45 * SR)) / SR
boom = np.tanh(3 * np.sin(2 * np.pi * np.cumsum(40 + 80 * np.exp(-tt / .05)) / SR)) * np.exp(-tt / .16)
for h in cfg['hits']:
    i = int(h * SR); s = boom[:max(0, len(out) - i)]; out[i:i + len(s)] += .35 * s[:, None]
m = pyln.Meter(SR); out *= 10 ** ((-14 - m.integrated_loudness(out)) / 20)
sf.write('/tmp/_s2.wav', out.astype(np.float32), SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/_s2.wav', '-af', 'alimiter=limit=0.8:level=false', cfg['mix']], check=True)
