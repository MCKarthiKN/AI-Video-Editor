"""Voice edit + event-driven subtle score for Kinematics Ep 3. Writes voice_edit.wav and mix.wav (48 kHz stereo)."""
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


def run(t0, t1, r0=3.0, r1=7.0, db=-23, seed=11): ticks(t0, t1, r0, r1, db, (150, 700), seed)     # running feet
def W(c): return E('wonder', c)
# ---------------------------------------------------------------- wonder
swell(.1, 1.8, -8); sparkle(.3, 1.0, -16)
swish(W(5.0), .5, 700, 3000, -17, -.5, .5); ping(W(6.73), N[0], -20); ping(W(7.65), N[1], -20)
bloom(W(15.25), 659.3, -13); sparkle(W(15.35), 1.2, -17); ping(W(19.99), N[3], -18); ping(W(20.99), N[2], -20)
r0 = W(22.6); swell(r0 - .3, 1.8, -10); swish(r0 - .2, .9, 400, 2500, -15, .6, .2)
g0 = r0 + .11; thud(g0, -16); run(g0 + .2, g0 + 9.58 / 1.5, 3.5, 7.5, -23); swish(g0, 9.58 / 1.5, 400, 2200, -18, -.6, .6)
bed(g0, g0 + 9.58 / 1.5, 1200, -25); bloom(g0 + 9.58 / 1.5, 880, -12); sparkle(g0 + 9.58 / 1.5, 1.0, -15)
ping(W(32.0), N[4], -17); swish(W(42.32), .5, 600, 3000, -17); ping(W(43.3), N[1], -19); bloom(W(47.22), 784, -13)
swish(W(53.0), .5, 600, 2800, -17); ping(W(58.47), N[3], -17); swish(W(68.75), .5, 3000, 600, -17); ping(W(71.65), N[2], -19)
# ---------------------------------------------------------------- guess
G_ = lambda c: E('guess', c)
swish(G_(5.35), .6, 600, 3000, -16); ping(G_(7.79), N[0], -20); bloom(G_(11.43), 659.3, -14)
ping(G_(13.61), N[1], -20); ping(G_(15.21), N[2], -20); ping(G_(17.13), N[3], -20)
swish(G_(21.44), .6, 3000, 600, -16); ping(G_(23.96), N[0], -19); bloom(G_(25.82), 523.3, -14)
ping(G_(31.53), N[1], -19); sparkle(G_(37.21), .9, -16)
# ---------------------------------------------------------------- see
Se = lambda c: E('see', c)
swish(Se(8.63), .6, 600, 3000, -16); ping(Se(11.21), N[0], -19); ping(Se(12.67), N[1], -19)
s0 = Se(18.4); swell(s0 - .3, 1.8, -10); g0 = s0 + 1.52
thud(g0, -17); run(g0 + .2, g0 + 9.58, 3.0, 4.6, -24, 13); bed(g0, g0 + 9.58, 1100, -25); bloom(g0 + 9.58, 784, -13); sparkle(g0 + 9.58, 1.0, -16)
swish(Se(30.81), .5, 600, 2800, -17); ping(Se(35.89), N[3], -18)
# ---------------------------------------------------------------- example
X = lambda c: E('example', c)
swish(X(18.0), .8, 400, 2600, -15, .6, .2); steps(X(18.3), X(27.6), 2.6, -26); ping(X(24.39), N[0], -19)
ping(X(29.35), N[1], -19); bloom(X(32.41), 659.3, -13)
swish(X(40.44), 1.2, 400, 2400, -17, -.5, .5); ping(X(41.6), N[0], -21); ping(X(43.44), N[4], -18); ping(X(46.96), N[0], -21)
swish(X(51.97), .9, 600, 3000, -17, -.6, .6); bloom(X(56.11), 523.3, -14); ping(X(62.81), N[2], -18); ping(X(64.15), N[1], -19)
# ---------------------------------------------------------------- maths (swimmer)
Mx = lambda c: E('maths', c)
ping(Mx(6.05), N[0], -20); ping(Mx(6.93), N[1], -20); bloom(Mx(9.49), 659.3, -14)
swish(Mx(15.4), .5, 600, 3000, -17); ping(Mx(16.26), N[0], -20); ping(Mx(17.02), N[1], -20)
swish(Mx(21.7), .5, 600, 3000, -17); ping(Mx(22.78), N[2], -20); ping(Mx(23.7), N[3], -20)
p0 = Mx(34.6); swell(p0 - .3, 1.8, -10); swish(p0 - .2, .9, 400, 2500, -15, .6, .2)
bed(Mx(42.6), Mx(49.4), 900, -24)
_d = Mx(49.4) - Mx(42.6); _w = S.bandnoise(_d, 300, 1800) * (.6 + .4 * np.sin(2 * np.pi * 1.6 * S.tt(_d))) * S.sstep(0, .5, S.tt(_d)) * (1 - S.sstep(_d - .6, _d, S.tt(_d))); tl.add(S.wide(_w, .7, 11), Mx(42.6), -34)   # water
ping(Mx(46.0), N[3], -19); ping(Mx(51.68), N[1], -18); bloom(Mx(63.84), 784, -12); sparkle(Mx(63.9), .9, -16)
bloom(Mx(70.44), 392, -13); thud(Mx(70.44), -19); bloom(Mx(76.32), 523.3, -13)
swish(Mx(77.5), .5, 600, 2800, -17); ping(Mx(85.53), N[1], -19); ping(Mx(86.75), N[2], -19); sparkle(Mx(89.39), 1.0, -15)
# ---------------------------------------------------------------- units
U_ = lambda c: E('units', c)
swish(U_(10.0), .8, 400, 2600, -15, .6, .2); ping(U_(11.63), N[0], -19); ping(U_(15.87), N[1], -19)
ping(U_(28.02), N[2], -19); ping(U_(31.8), N[3], -19); swish(U_(37.7), .5, 600, 3000, -17); bloom(U_(46.68), 659.3, -13)
swish(U_(54.6), .6, 600, 3000, -16); swish(U_(58.42), .8, 500, 2600, -16, -.6, .6); ping(U_(63.14), N[1], -18)
swish(U_(69.21), .8, 500, 2600, -16, .6, -.6); ping(U_(69.93), N[3], -18)
# ---------------------------------------------------------------- bolt (top speed)
B = lambda c: E('bolt', c)
swish(B(4.84), .6, 600, 3000, -16); ping(B(6.62), N[0], -19); ping(B(11.84), N[2], -19); bloom(B(17.25), 659.3, -13)
b0 = B(22.39); swell(b0 - .3, 1.8, -10); g0 = b0 + .21
thud(g0, -17); run(g0 + .2, g0 + 9.58, 3.0, 4.6, -24, 17); bed(g0, g0 + 9.58, 1200, -25)
bloom(B(27.21), 880, -13); sparkle(B(27.3), .9, -16); bloom(B(38.4), 784, -11); sparkle(B(38.5), 1.2, -15); swish(B(41.56), .5, 600, 2800, -17)
# ---------------------------------------------------------------- test (car trip)
Te = lambda c: E('test', c)
swish(Te(4.37), .6, 600, 3000, -16); ping(Te(6.45), N[0], -20); ping(Te(7.73), N[1], -19); sparkle(Te(12.35), .8, -17)
t0 = Te(13.85); swell(t0 - .3, 1.8, -10); swish(t0 - .2, .9, 400, 2500, -15, .6, .2); ping(Te(19.69), N[2], -19)
swish(Te(22.8), Te(27.6) - Te(22.8), 300, 1500, -20, -.6, .6); bed(Te(22.8), Te(27.6), 1000, -26); ping(Te(27.6), N[1], -20)
swish(Te(28.85), Te(37.6) - Te(28.85), 300, 1300, -20, .6, -.6); bed(Te(28.85), Te(37.6), 900, -26); ping(Te(37.6), N[0], -20)
ping(Te(45.44), 880, -19); thud(Te(48.84), -15); swish(Te(52.44), .5, 600, 2800, -17); swish(Te(55.87), .5, 600, 2800, -17)
ping(Te(65.11), N[2], -18); swish(Te(70.62), .8, 600, 2400, -18, -.6, 0); ping(Te(71.4), N[1], -20)
swish(Te(85.11), 1.0, 600, 2400, -18, 0, .6); ping(Te(86.1), N[3], -20); ping(Te(88.33), N[4], -19)
bloom(Te(95.23), 784, -11); sparkle(Te(95.3), 1.2, -15); swish(Te(101.0), .5, 600, 2800, -17); ping(Te(103.81), N[2], -19); swish(Te(108.0), .5, 600, 2800, -17)
# ---------------------------------------------------------------- ending
En = lambda c: E('ending', c)
e0 = En(116.2); swell(e0 - .3, 1.8, -10); fz = En(122.26); g0 = fz - 6.29 / 1.4
thud(g0, -17); run(g0 + .2, fz, 3.5, 6.5, -24, 19); bed(g0, fz, 1200, -25)
bloom(fz, 880, -11); sparkle(fz, .8, -16); ping(fz + .5, N[3], -18)
swish(En(128.98), .5, 600, 2800, -17); bloom(En(135.66), 659.3, -13); ping(En(138.89), N[2], -19)
swish(En(142.1), .9, 2500, 400, -16, .2, -.6); ping(En(143.61), N[0], -19); ping(En(144.69), N[1], -19)
bloom(En(146.45), 523.3, -11); sparkle(En(146.5), 2.0, -16)

fx = S.reverb(tl.buf, 2.4, .4)[:len(v)]
act = mavg(spk.astype(float), 4800)
fx *= (1 - .3 * np.clip(act * 2, 0, 1))[:, None]
mix = fx * 10 ** (-1 / 20) + v[:, None]
mix *= .89 / np.abs(mix).max()
wavfile.write(f'{D}/mix.wav', SR, (mix * 32767).astype(np.int16)); print('mix', len(mix) / SR)
