"""Voice edit + event-driven subtle score for Kinematics Ep 4. Writes voice_edit.wav and mix.wav (48 kHz stereo)."""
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
w0 = T('walk', 65.75); w1 = beat_span('walk')[1]; a_, b_ = int(w0 * SR), int(w1 * SR); r_ = int(.3 * SR)
v[a_:a_ + r_] *= np.linspace(1, 0, r_); v[a_ + r_:b_] = 0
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



B = lambda b: (lambda c: E(b, c))
# ---------------------------------------------------------------- wonder
W_ = B('wonder'); swell(.1, 1.8, -8); sparkle(.3, 1.0, -16)
swish(W_(17.96), .5, 700, 3000, -17, -.5, .5); ping(W_(19.32), N[0], -20); ping(W_(20.28), N[1], -20)
swell(W_(25.3) - .2, 1.6, -11); swish(W_(28.49), W_(31.6) - W_(28.49), 400, 2200, -19, -.5, .5); bed(W_(28.49), W_(31.6), 1200, -26)
bloom(W_(30.31), 659.3, -14); sparkle(W_(32.39), .8, -17); ping(W_(45.0), N[2], -19); ping(W_(47.82), N[3], -19); swish(W_(49.26), .5, 600, 2800, -17)
# ---------------------------------------------------------------- guess
G_ = B('guess'); ping(G_(13.68), N[1], -18); bed(G_(13.68), G_(13.68) + 1.4, 1300, -26); ping(G_(16.62), N[3], -18)
swish(G_(16.62), .5, 3000, 500, -18, .4, -.4); swish(G_(19.66), .5, 600, 2800, -17)
# ---------------------------------------------------------------- see
Se = B('see'); swell(Se(7.5) - .2, 1.6, -11); swish(Se(11.27), .7, 400, 2400, -18, -.6, .6); swish(Se(13.55), .7, 400, 2400, -18, .2, .2)
for k in range(16): ping(Se(19.44) + (Se(27.1) - Se(19.44)) * k / 16, N[k % 5], -24, .5)
swish(Se(30.27), Se(34.0) - Se(30.27), 400, 2200, -19, -.6, .6); bed(Se(30.27), Se(34.0), 1200, -26); bloom(Se(34.75), 784, -14)
swish(Se(39.77), .5, 600, 2800, -17); sparkle(Se(46.43), 1.0, -17)
# ---------------------------------------------------------------- story
St = B('story'); bloom(St(10.54), 659.3, -15); ping(St(15.62), N[0], -18); ping(St(25.33), N[1], -18); ping(St(37.13), N[3], -18)
swish(St(37.13), .6, 3000, 500, -18, .4, -.4); sparkle(St(46.29), .9, -16); swish(St(49.44), .5, 600, 2800, -17)
# ---------------------------------------------------------------- maths
Ma = B('maths'); swell(Ma(6.1) - .2, 1.6, -11); ping(Ma(7.24), N[0], -19); ping(Ma(10.66), N[2], -19)
swish(Ma(19.6), .6, 500, 2800, -17); ping(Ma(22.05), N[1], -19); ping(Ma(24.55), N[3], -19)
ping(Ma(46.12), N[2], -19); bloom(Ma(48.56), 784, -13); swish(Ma(56.35), .8, 500, 2600, -17, -.5, .5)
swell(Ma(62.2) - .2, 1.4, -12); swish(Ma(64.0), 1.6, 2500, 500, -21, .5, -.3)
ping(Ma(77.06), N[1], -19); ping(Ma(81.04), N[3], -19); swish(Ma(82.98), .5, 600, 2800, -17); bloom(Ma(87.02), 784, -13)
swell(Ma(98.2) - .2, 1.4, -12); sparkle(Ma(98.33), .9, -16); ping(Ma(102.77), N[2], -19); bloom(Ma(104.53), 659.3, -13)
swish(Ma(108.77), 1.0, 400, 2200, -18); ping(Ma(110.69), N[1], -19); ping(Ma(113.75), N[3], -19); swish(Ma(117.29), .5, 600, 2800, -17)
swish(Ma(129.95), .5, 600, 2800, -17); bloom(Ma(136.65), 523.3, -11); sparkle(Ma(136.7), 1.4, -16)
# ---------------------------------------------------------------- test
Te = B('test'); swell(Te(3.9) - .2, 1.6, -11); swish(Te(8.25), 1.6, 400, 2200, -19, -.5, .4); swish(Te(14.31), 1.6, 400, 2200, -19, -.4, .5)
ping(Te(20.35), N[1], -19); thud(Te(26.62), -15); swish(Te(28.58), 1.2, 500, 2600, -18)
ping(Te(35.60), N[3], -18); ping(Te(44.63), N[1], -18); bloom(Te(47.69), 784, -12); sparkle(Te(55.58), 1.0, -16)
swish(Te(60.45), .5, 600, 2800, -17); bloom(Te(67.5), 659.3, -12); sparkle(Te(67.6), 1.4, -16)
# walk demo cues are added from the tracked motion
if os.path.exists(f'{D}/walk_track.json'):
    wt = json.load(open(f'{D}/walk_track.json')); Wk = B('walk'); base = Wk(55.7) - 0.5
    swell(Wk(55.7) - .2, 1.6, -11)
    for (p0, p1), lab in zip(wt['phases'], wt['labels']):
        if 'STOP' in lab: ping(base + p0, N[2], -19)
        else: steps(base + p0, base + p1, 1.9, -24)

fx = S.reverb(tl.buf, 2.4, .4)[:len(v)]
act = mavg(spk.astype(float), 4800)
fx *= (1 - .3 * np.clip(act * 2, 0, 1))[:, None]
mix = fx * 10 ** (-1 / 20) + v[:, None]
mix *= .89 / np.abs(mix).max()
wavfile.write(f'{D}/mix.wav', SR, (mix * 32767).astype(np.int16)); print('mix', len(mix) / SR)
