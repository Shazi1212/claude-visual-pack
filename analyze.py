"""Listen to a song with numpy only: find kicks, claps, hi-hats, the tempo and the loud parts.
Writes t/events.json. Usage: python3 analyze.py [song] [start_s] [length_s]"""
import json, subprocess, sys, os
import numpy as np
from scipy.signal import find_peaks
here = os.path.dirname(os.path.abspath(__file__))
SONG = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, 'audio', 'song.mp3')
START = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
LEN = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
SR, HOP, N = 22050, 256, 2048
os.makedirs(os.path.join(here, 't'), exist_ok=True)

def load():
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(START)] + (['-t', str(LEN)] if LEN else []) + \
          ['-i', SONG, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).astype(np.float64)

x = load()
frames = 1 + (len(x) - N) // HOP
win = np.hanning(N)
S = np.abs(np.fft.rfft(np.stack([x[i * HOP:i * HOP + N] * win for i in range(frames)]), axis=1))
freqs = np.fft.rfftfreq(N, 1 / SR)
t = (np.arange(frames) * HOP + N / 2) / SR
BANDS = {'kick': (30, 140), 'clap': (1500, 5000), 'hat': (7000, 11000)}

def flux(lo, hi):
    b = np.log1p(S[:, (freqs >= lo) & (freqs < hi)] * 10)
    f = np.maximum(np.diff(b, axis=0, prepend=b[:1]), 0).sum(1)
    return f / (f.max() + 1e-9)

def hits(f, gap, k):
    # a hit = a peak clearly above the local average of the last ~1 s
    med = np.convolve(f, np.ones(86) / 86, mode='same')
    p, pr = find_peaks(f, height=med * k + 0.06, distance=int(gap * SR / HOP))
    return [{'t': round(float(t[i]), 3), 'v': round(float(f[i]), 3)} for i in p]

ev = {'song': os.path.basename(SONG), 'start': START, 'duration': round(len(x) / SR, 3)}
gaps = {'kick': .22, 'clap': .30, 'hat': .11}
for name, (lo, hi) in BANDS.items():
    ev[name] = hits(flux(lo, hi), gaps[name], 1.8)
# tempo: autocorrelation of the kick+clap flux, 80-170 BPM
on = flux(30, 140) + flux(1500, 5000)
ac = np.correlate(on - on.mean(), on - on.mean(), 'full')[len(on) - 1:]
lags = np.arange(len(ac)) * HOP / SR
ok = (lags > 60 / 170) & (lags < 60 / 80)
ev['bpm'] = round(60 / lags[ok][np.argmax(ac[ok])], 1)
# loudness every 0.1 s, 0..1, and the moment it jumps the most (the drop)
rms = np.sqrt(np.convolve(x ** 2, np.ones(int(SR * .1)) / int(SR * .1), 'same'))[::int(SR * .1)]
loud = rms / rms.max()
ev['loud'] = [round(float(v), 3) for v in loud]
sm = np.convolve(loud, np.ones(10) / 10, 'same')
jump = sm[20:] - sm[:-20]
ev['drop'] = round(float((np.argmax(jump) + 20) * .1), 1)
# the spectrum: 12 bands from 60 Hz to 10 kHz, 10 times a second, each 0..1
edges = np.geomspace(60, 10000, 13)
step = int(round(.1 * SR / HOP * 1000)) / 1000
spec = []
for a, b in zip(edges[:-1], edges[1:]):
    band = 20 * np.log10(S[:, (freqs >= a) & (freqs < b)].mean(1) + 1e-6)
    col = [band[int(k * .1 * SR / HOP):int((k + 1) * .1 * SR / HOP)].mean() for k in range(int(len(x) / SR * 10))]
    col = np.array(col); lo, hi = np.percentile(col, 5), col.max()
    spec.append([round(float(v), 2) for v in np.clip((col - lo) / (hi - lo + 1e-9), 0, 1)])
ev['spectrum'] = spec
json.dump(ev, open(os.path.join(here, 't', 'events.json'), 'w'))
n = len(ev['kick']) + len(ev['clap']) + len(ev['hat'])
print(f"{n} hits: {len(ev['kick'])} kicks, {len(ev['clap'])} claps, {len(ev['hat'])} hi-hats. {ev['bpm']} BPM. Drop at {ev['drop']} s")
