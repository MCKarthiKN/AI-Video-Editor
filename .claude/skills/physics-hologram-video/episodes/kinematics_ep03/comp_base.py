import sys, math, os
import numpy as np, cv2
from fx import *

_rng = {}
def load(clip, ct):
    d = f'{D}/rvm/{clip}'
    if clip not in _rng: ns = sorted(int(f[:5]) for f in os.listdir(f'{d}/masks_rvm')); _rng[clip] = (ns[0], ns[-1], set(ns))
    lo, hi, have = _rng[clip]; n = min(hi, max(lo, int(round(ct * FPS)) + 1))
    while n not in have: n -= 1
    fr = cv2.imread(f'{d}/frames/{n:05d}.jpg'); a = cv2.imread(f'{d}/masks_rvm/{n:05d}.png', 0); fg = cv2.imread(f'{d}/fgr_rvm/{n:05d}.jpg')
    return fr.astype(np.float32) / 255, a.astype(np.float32) / 255, fg.astype(np.float32) / 255
def face_of(a):
    rows = np.where(a.max(1) > .5)[0]
    if not len(rows): return (W / 2, 300)
    top = rows[0]; band = a[top:top + 170]; cx = (band.sum(0) * np.arange(W)).sum() / max(band.sum(), 1)
    return (cx, top + 115)

def stage(fr, a, fg, zoom, cx, cy, sx):
    """person layer (zoomed about cx,cy, shifted sx) with a key light on the face, the void behind, and the warped alpha"""
    a = a * np.clip((H - 10 - YY) / 230, 0, 1) ** 1.5
    A = np.float32([[zoom, 0, cx - zoom * cx + sx], [0, zoom, cy - zoom * cy]])
    fgz = cv2.warpAffine(fg, A, (W, H), flags=cv2.INTER_LINEAR); az = cv2.warpAffine(a, A, (W, H))
    fx_, fy_ = face_of(az)
    key = .5 + .72 * np.exp(-((XX - fx_) ** 2 + ((YY - fy_) * 1.15) ** 2) / (2 * (330 * zoom) ** 2))
    person = fgz * key[..., None] * np.array((1.05, 1.0, .94), np.float32)
    return void(fx_, fy_ + 260, 680, .55), person, az, (fx_, fy_), A
def lights_out(out, fr, A, az, lights):
    """the real room goes dark from the edges in"""
    room = cv2.warpAffine(fr, A, (W, H))
    r = np.sqrt(((XX - W / 2) / (W / 2)) ** 2 + ((YY - H / 2) / (H / 2)) ** 2) / 1.42
    m = (np.clip(1.4 * (1 - lights) - r + .2, 0, 1) * (1 - az) + (1 - lights) * az * .6)[..., None]
    return out * (1 - m) + room * m

def cam_for(beat, t):
    """alternate zoom per kept piece to hide jump cuts; slow push inside each piece"""
    for k, p in enumerate(pieces(beat)):
        if p['t'] <= t < p['t'] + p['o'] - p['i'] + 1e-6:
            u = (t - p['t']) / max(.5, p['o'] - p['i'])
            return (1.0 if k % 2 == 0 else 1.1) + .035 * u, k
    return 1.0, 0

def stat_card(img, G, x0, y0, x1, label, val, foot, col, amp, build, vcol=WHITE, vsize=86, vscale=1.0):
    card(img, G, x0, y0, x1, y0 + 300, col, amp, build); cx = (x0 + x1) / 2
    T_(G, label, (cx, y0 + 60), 26, col, 'Light', amp=amp, track=.25)
    if val: T_(G, val, (cx, y0 + 150), vsize, vcol, 'Bold', amp=amp, scale=vscale)
    if foot: T_(G, foot[0], (cx, y0 + 245), 20, col, 'Light', amp=amp * foot[1], track=.22)
def lower_third(img, G, s1, s2, col, amp, build, x0=60, x1=930, y0=880, c2=WHITE):
    card(img, G, x0, y0, x1, y0 + 150, col, amp, build); cx = (x0 + x1) / 2
    if s1: T_(G, s1, (cx, y0 + 48), 24, col, 'Light', amp=amp, track=.22)
    if s2: T_(G, s2, (cx, y0 + 103), 40, c2, 'Bold', amp=amp)

