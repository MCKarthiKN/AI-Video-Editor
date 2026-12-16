"""Voice edit + event-driven subtle score for Kinematics Ep 2. Writes voice_edit.wav and mix.wav (48 kHz stereo)."""
import sys, os, json, subprocess, math
import numpy as np
from scipy.io import wavfile
from scipy import signal
sys.path.insert(0, '/home/user/AI-Video-Editor/.claude/skills/physics-hologram-video/scripts')
import sfx_subtle as S
from fx import EDL, T, beat_span, D
SR = S.SR
def mavg(x, n):
    c = np.cumsum(np.r_[0.0, x]); y = (c[n:] - c[:-n]) / n; pad = len(x) - len(y); return np.r_[np.full(pad // 2, y[0]), y, np.full(pad - pad // 2, y[-1])]

# ---------------------------------------------------------------- voice: cut per EDL with 12 ms fades, frame-exact
cache, out = {}, []
for p in EDL['pieces']:
    c = p['clip']
    if c not in cache:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f"{D}/in/{c}.mov", '-vn', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
        cache[c] = np.frombuffer(raw, np.float32).astype(np.float64)
    n = int(round((p['t'] + p['o'] - p['i']) * 25)) - int(round(p['t'] * 25))
    i0 = int(p['i'] * SR); x = cache[c][i0:i0 + int(n / 25 * SR)].copy()
    if len(x) < int(n / 25 * SR): x = np.r_[x, np.zeros(int(n / 25 * SR) - len(x))]
    f = int(.012 * SR); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f); out.append(x)
v = np.concatenate(out)
v = signal.sosfilt(signal.butter(2, 80, 'high', fs=SR, output='sos'), v)
win = int(.4 * SR); rms = np.sqrt(mavg(v ** 2, win) + 1e-9)
spk = rms > 10 ** (-42 / 20)
tgt = np.sqrt((v[spk] ** 2).mean())
g = np.clip((tgt / rms) ** .35, .6, 1.8); g[~spk] = 1.0
g = signal.sosfiltfilt(signal.butter(1, 3, 'low', fs=SR, output='sos'), g)
v *= g; v *= 10 ** (-20 / 20) / np.sqrt((v[spk] ** 2).mean())
wavfile.write(f'{D}/voice_edit.wav', SR, (np.clip(v, -1, 1) * 32767).astype(np.int16))
DUR = len(v) / SR
print('voice', DUR)

# ---------------------------------------------------------------- cue palette
tl = S.Timeline(DUR + 2)
def ping(t, f=1760, db=-18, d=1.0):
    g = S.tt(d); tl.add(S.wide(np.sin(2 * np.pi * f * g) * np.exp(-g / .3) * .6, 1.0, 9), t, db)
def bloom(t, f=880, db=-14, d=2.2): tl.add(S.bloom(d, f), t, db)
def swish(t, d=.6, f0=600, f1=4000, db=-15, p0=-.5, p1=.5): tl.add(S.swish(d, f0, f1, p0, p1, .5), t, db)
def sparkle(t, d=.8, db=-16): sp = S.sparkle(d, 90); sp *= np.linspace(1, .2, len(sp))[:, None]; tl.add(sp, t, db)
def swell(t, d=1.6, db=-10): tl.add(S.low_swell(d, .4), t, db)
def bed(t0, t1, f=1300, db=-23):
    d = t1 - t0; e = S.sstep(0, .8, S.tt(d)) * (1 - S.sstep(d - .8, d, S.tt(d)))
    tl.add(S.shimmer(d, f, n=6, rate=7, air=.4, env=e * .5), t0, db)
def ticks(t0, t1, rate0, rate1, db=-25, band=(2500, 7000), seed=0):
    t = t0
    while t < t1:
        u = (t - t0) / (t1 - t0); g = S.tt(.05)
        tl.add(S.wide(signal.sosfilt(signal.butter(2, band, 'band', fs=SR, output='sos'), np.random.default_rng(int(t * 100) + seed).normal(size=len(g))) * np.exp(-g / .008), .6, 5), t, db)
        t += 1 / (rate0 + (rate1 - rate0) * u)
def steps(t0, t1, rate=2.2, db=-23):   # soft padded footsteps
    ticks(t0, t1, rate, rate, db, (180, 900), 7)
def thud(t, db=-14):
    g = S.tt(.5); tl.add(S.wide(np.sin(2 * np.pi * 110 * g) * np.exp(-g / .09) * .8, .6, 7), t, db)
N = [1318.5, 1568, 1760, 1975.5, 2093]
def eio(x): x = min(1, max(0, x)); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def inv_progress(a, b, p):   # time where an eased a->b walk reaches progress p
    lo, hi = 0.0, 1.0
    for _ in range(40):
        m = (lo + hi) / 2
        if eio(m) < p: lo = m
        else: hi = m
    return a + (b - a) * lo
E = T

# ---------------------------------------------------------------- opening
swell(.1, 1.8, -8); sparkle(.3, 1.0, -16)
bloom(E('opening', 8.1), 659.3, -13); sparkle(E('opening', 8.2), 1.2, -17)
swish(E('opening', 9.85), .5, 700, 3000, -17, .5, -.5); ping(E('opening', 11.19), N[0], -20); ping(E('opening', 11.99), N[1], -20)
bloom(E('opening', 13.35), 523.3, -17)
ping(E('opening', 18.9), N[3], -18)
r0 = E('opening', 21.6); swell(r0 - .2, 2.0, -9); bed(r0 + .4, E('opening', 29.45), 1100, -23); steps(r0 + 1.3, r0 + 7.0, 2.2, -26)
for k in range(1, 6): ping(r0 + inv_progress(1.3, 7.0, k / 5), N[k - 1], -22, .7)
bloom(r0 + 7.0, 784, -14)
bloom(E('opening', 29.4), 784, -16); swish(E('opening', 33.1), .5, 600, 3000, -16, .5, .5)
bloom(E('opening', 36.55), 392, -13); thud(E('opening', 36.55), -18); ping(E('opening', 38.95), N[2], -19)

# ---------------------------------------------------------------- guess
ping(E('guess', 6.14), N[1], -18); ping(E('guess', 8.10), N[2], -20); ping(E('guess', 9.52), N[0], -20)
swish(E('guess', 12.07), .5, 3000, 600, -17); bed(E('guess', 12.4), E('guess', 17.4), 1500, -25)
bloom(E('guess', 19.4), 659.3, -15); ping(E('guess', 20.09), N[3], -20)
swish(E('guess', 27.3), .6, 600, 3000, -16); sparkle(E('guess', 33.74), 1.0, -16)

# ---------------------------------------------------------------- see (route panel beside the presenter)
s0 = E('see', 10.4); swell(s0 - .3, 1.8, -11); swish(s0 - .2, .9, 400, 2500, -15, .6, .2)
for k, c in enumerate((11.22, 13.00, 14.36)): ping(E('see', c), N[k], -19)
bed(s0 + 1.2, s0 + 7.16, 1200, -24); steps(s0 + 1.2, s0 + 7.16, 2.4, -27)
bloom(E('see', 19.54), 659.3, -14); swish(E('see', 21.24), .5, 600, 3000, -16)
swish(E('see', 24.5), .8, 3000, 500, -16, .5, -.5)                                  # rewind to the door
bed(E('see', 24.5) + .1, E('see', 33.6), 1300, -25); steps(E('see', 24.6), E('see', 33.6), 2.4, -27)
swish(E('see', 39.28), .7, 500, 3500, -15, -.3, .6)                                 # the arrow
ping(E('see', 42.78), N[1], -18); ping(E('see', 44.46), N[2], -18); bloom(E('see', 47.4), 784, -13)
swish(E('see', 49.5), .5, 700, 3000, -17); ping(E('see', 51.9), N[3], -18)
bed(E('see', 54.6), E('see', 66.17), 1100, -25); steps(E('see', 54.6), E('see', 66.0), 2.4, -27)
bloom(E('see', 66.17), 523.3, -12); sparkle(E('see', 66.2), 1.0, -15)
swish(E('see', 68.3), .5, 600, 2800, -17); ping(E('see', 69.5), N[2], -18); ping(E('see', 72.7), N[4], -18); sparkle(E('see', 74.0), .8, -17)

# ---------------------------------------------------------------- room: tape + there and back
r0 = beat_span('room')[0]; swish(r0, .7, 300, 2400, -15, -.4, .4)
sparkle(E('room', 5.6), 1.2, -17); swish(E('room', 7.2), .5, 700, 3000, -17)
ping(E('room', 12.4), N[0], -18); ping(E('room', 16.72), N[1], -18); bloom(E('room', 18.92), 659.3, -14)
swish(E('room', 20.3), .9, 400, 3000, -16, .6, -.6)
bed(E('room', 21.8), E('room', 28.8), 1300, -24)
ping(E('room', 25.24), N[3], -19, .8)                                                 # touch the switch board
ping(E('room', 31.74), N[0], -19); ping(E('room', 33.40), N[1], -19); bloom(E('room', 34.92), 784, -13)
swish(E('room', 37.5), .5, 600, 3000, -17); bloom(E('room', 40.12), 523.3, -13); thud(E('room', 40.12), -19)
ping(E('room', 46.34), N[2], -20); ping(E('room', 49.33), N[2], -20); ping(E('room', 52.43), N[4], -18)

# ---------------------------------------------------------------- maths: the number line
swish(E('maths', 0.87), 1.8, 500, 3000, -15, -.7, .7)
for k in range(9): ping(E('maths', 1.67) + k * .07, 2093 + k * 60, -28, .4)
sparkle(E('maths', 8.07), .8, -17); ping(E('maths', 10.29), N[1], -18); ping(E('maths', 12.9), N[0], -20)
bed(E('maths', 16.3), E('maths', 21.8), 1400, -25); ping(E('maths', 19.26), N[2], -18); bloom(E('maths', 22.5), 659.3, -14)
swish(E('maths', 29.9), .5, 600, 3000, -16)
for k, c in enumerate((31.57, 34.32, 37.2, 40.68)): ping(E('maths', c), N[k], -20)
bloom(E('maths', 42.08), 784, -12); sparkle(E('maths', 42.1), .8, -16)
swish(E('maths', 46.4), 1.8, 600, 2400, -14, .6, -.6)                                # arrow sweeps left
ping(E('maths', 49.66), N[1], -18); ping(E('maths', 50.76), N[3], -18)
swish(E('maths', 56.2), .5, 600, 3000, -17); ping(E('maths', 57.01), N[0], -19); ping(E('maths', 58.93), N[2], -19); bloom(E('maths', 61.39), 659.3, -13)
swell(E('maths', 70.9), 1.6, -12); bloom(E('maths', 75.45), 880, -12); sparkle(E('maths', 75.5), 1.0, -15)
ping(E('maths', 79.27), N[1], -20); ping(E('maths', 80.88), N[2], -18); ping(E('maths', 82.70), N[4], -18)
bloom(E('maths', 85.48), 659.3, -13); bloom(E('maths', 93.35), 784, -13)

# ---------------------------------------------------------------- test: pitch drawing -> 3D pitch
swish(E('test', 6.5), 1.2, 400, 2600, -16, 0, 0)
ping(E('test', 9.72), N[0], -18); ping(E('test', 11.62), N[1], -18); bloom(E('test', 13.98), 659.3, -14)
c0 = E('test', 14.9); swell(c0 - .2, 2.0, -9); bed(c0 + .5, beat_span('test')[1], 1000, -25)
ta, tb, tc = E('test', 20.4), E('test', 22.85), E('test', 25.3)
ticks(ta, tc, 5.5, 5.5, -22, (150, 700), 11)                                       # running feet
swish(ta, 2.45, 500, 1800, -18, .6, -.6); ping(tb, N[3], -18); swish(tb, 2.45, 500, 1800, -18, -.6, .6)
bloom(tc, 523.3, -13)
ping(E('test', 30.4), N[1], -19); ping(E('test', 31.3), N[0], -19)
bloom(E('test', 34.98), 392, -13); thud(E('test', 34.98), -19); bloom(E('test', 40.64), 392, -14)
ping(E('test', 43.68), N[4], -17)

# ---------------------------------------------------------------- paths: three paths, one arrow
ping(E('paths', 4.6), N[0], -18); ping(E('paths', 5.4), N[3], -18)
for k, c in enumerate((8.38, 8.74, 9.16)): swish(E('paths', c), 1.6, 500 + k * 200, 2600, -18, -.5 + .5 * k, .5 - .5 * k)
for k in range(3): ping(E('paths', 12.92) + k * .25, N[k], -21, .6)
bloom(E('paths', 17.12), 784, -13); sparkle(E('paths', 18.06), .9, -16)
swell(E('paths', 19.5), 1.6, -13); bloom(E('paths', 20.14), 523.3, -15)
swish(E('paths', 23.6), .5, 600, 3000, -17); ping(E('paths', 25.78), N[2], -18); ping(E('paths', 27.52), N[1], -20); thud(E('paths', 29.32), -15)
swish(E('paths', 31.4), .5, 600, 3000, -17); ping(E('paths', 32.88), N[0], -19); bloom(E('paths', 35.4), 659.3, -14)
swish(E('paths', 39.13), 1.2, 400, 2400, -17, -.6, .6); ping(E('paths', 44.89), N[4], -17)

# ---------------------------------------------------------------- ending
ping(E('ending', 5.24), N[0], -19); ping(E('ending', 6.24), N[1], -19); sparkle(E('ending', 8.26), .7, -17); swell(E('ending', 10.34), 1.4, -14)
e0 = E('ending', 12.4); swell(e0 - .3, 1.8, -10)
tf = E('ending', 20.14); ticks(e0 + .3, tf, 9, 13, -24)                                # stopwatch racing
bloom(tf, 880, -12); sparkle(tf, .8, -16)
tr, tx = E('ending', 21.48), E('ending', 27.6)
swish(tr, tx - tr, 400, 2200, -16, -.6, .6); ticks(tr + .4, tx, 4.5, 6, -23, (150, 700), 13)
sparkle(tx, 1.2, -14); ping(tx, N[4], -17); bloom(E('ending', 27.3), 659.3, -14)
ping(E('ending', 33.0), N[3], -17)
ping(E('ending', 59.78), N[2], -18)
bloom(E('ending', 53.0), 523.3, -11); sparkle(E('ending', 53.1), 2.0, -16)

fx = S.reverb(tl.buf, 2.4, .4)[:len(v)]
act = mavg(spk.astype(float), 4800)
fx *= (1 - .3 * np.clip(act * 2, 0, 1))[:, None]
mix = fx * 10 ** (-1 / 20) + v[:, None]
mix *= .89 / np.abs(mix).max()
wavfile.write(f'{D}/mix.wav', SR, (mix * 32767).astype(np.int16)); print('mix', len(mix) / SR)
