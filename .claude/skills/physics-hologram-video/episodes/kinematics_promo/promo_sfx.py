"""Cinematic cues for the promo opening / end card (48 kHz stereo), built on sfx_subtle."""
import sys, math
import numpy as np
from scipy import signal
sys.path.insert(0, '/home/user/AI-Video-Editor/.claude/skills/physics-hologram-video/scripts')
import sfx_subtle as S
SR = S.SR
rng = np.random.default_rng(3)

def boom(d=2.2, f0=72, f1=30, tau=.5):
    """sub drop + low transient"""
    t = S.tt(d); f = f1 + (f0 - f1) * np.exp(-t / .35)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / tau)
    n = signal.sosfilt(signal.butter(2, 380, 'low', fs=SR, output='sos'), rng.normal(size=len(t))) * np.exp(-t / .05) * 1.5
    return S.wide((x + n) * .9, .5, 7)
def riser(d=1.8, f0=300, f1=6000):
    t = S.tt(d); u = t / d; out = np.zeros(len(t)); hop = 1024
    noise = rng.normal(size=len(t))
    zi = np.zeros((2, 2))
    for k in range(0, len(t), hop):                       # sweeping band-pass, block-wise (filter state carried over)
        fc = f0 * (f1 / f0) ** u[k]; sos = signal.butter(2, [fc * .7, min(fc * 1.4, SR / 2 - 100)], 'band', fs=SR, output='sos')
        out[k:k + hop], zi = signal.sosfilt(sos, noise[k:k + hop], zi=zi)
    pad = sum(np.sin(2 * np.pi * np.cumsum(110 * h * (1 + .5 * u)) / SR) / h for h in (1, 2, 3))
    e = u ** 2.2 * (1 - S.sstep(.96, 1, u))
    return S.wide((out * .7 + pad * .25) * e, 1.2, 11)
def ting(f=2637, d=1.6):
    t = S.tt(d); x = sum(np.sin(2 * np.pi * f * r * t) * np.exp(-t / (.5 / r)) / (1 + i) for i, r in enumerate((1, 2.76, 5.4)))
    return S.wide(x * .5, 1.0, 9)

class Track:
    def __init__(self, dur): self.tl = S.Timeline(dur + 3); self.dur = dur
    def add(self, x, t, db): self.tl.add(x, t, db)
    def opening(self, t0=0.0):
        a = self.add
        a(S.shimmer(5.4, 1100, n=5, rate=6, air=.5, env=S.sstep(0, 1.5, S.tt(5.4)) * .3), t0, -30)
        a(boom(2.4, 80, 30, .55), t0 + .33, -6); a(S.swish(.7, 4000, 600, -.6, .6, .5), t0 + .3, -13)
        a(riser(1.9, 250, 5000), t0 + .35, -13); a(S.swish(1.7, 500, 2600, .5, -.3, .5), t0 + .5, -15)
        a(boom(1.4, 60, 34, .3), t0 + 2.15, -12); a(ting(2093), t0 + 2.15, -21)
        a(S.shimmer(1.2, 2400, n=7, rate=14, air=.6, env=np.sin(np.pi * np.linspace(0, 1, int(1.2 * SR))) * .6), t0 + 1.7, -20)
        a(S.low_swell(.9, .95), t0 + 2.6, -14)
        a(S.sparkle(1.4, 140), t0 + 3.4, -14); a(S.swish(1.0, 700, 5000, -.7, .7, .6), t0 + 3.38, -14)
        a(riser(.85, 600, 7000), t0 + 3.4, -16)
        a(boom(3.0, 90, 28, .8), t0 + 4.22, -4); a(S.bloom(3.0, 659.3), t0 + 4.22, -12); a(S.sparkle(2.0, 70), t0 + 4.25, -17)
        a(S.shimmer(2.5, 1318.5, n=6, rate=8, air=.4, env=np.exp(-np.linspace(0, 3, int(2.5 * SR))) * .6), t0 + 4.3, -19)
    def endcard(self, t0, d=3.6):
        a = self.add
        a(boom(2.0, 70, 32, .45), t0 + .2, -9); a(S.bloom(2.5, 523.3), t0 + .25, -14); a(ting(1975.5), t0 + .55, -22)
        a(S.shimmer(d, 1046.5, n=5, rate=6, air=.3, env=(1 - S.sstep(d - 1.2, d, S.tt(d))) * .4), t0, -24)
    def mix(self): return S.reverb(self.tl.buf, 2.2, .3)
