"""Ep 4 (position-time graphs, slope = velocity): RVM presenter on the dark stage + 2D hologram graph panels,
the user's slope B-roll (ring + leaning book) under the explanation voice, the walk demo with a live graph,
and the closing 'Wonder again' clip placed as it is (no hologram).
Every overlay is keyed to clip seconds (E(c) maps a clip word time to the timeline).
usage: python3 comp_ep04.py <beat> <out.mp4> [stills t1,t2,... (beat-local seconds) | frames:a-b]"""
import json
from comp_base import *

CLIP = {'wonder': 'Wonder', 'guess': 'Guess', 'see': 'See', 'walk': 'See', 'story': 'see_2', 'maths': 'Say_it_in_maths',
        'test': 'Test', 'wagain': 'Wonder_again'}
SH = -420
SHIFT = {'wonder': [(25.2, 26.0, 0, SH)], 'guess': [(0, 1, SH, SH)], 'see': [(7.5, 8.3, 0, SH)], 'story': [(0, 1, SH, SH)],
         'maths': [(5.9, 6.6, 0, SH)], 'test': [(3.6, 4.3, 0, SH)]}
RX = 1445                                                   # centre of the right-hand panel
PX0, PY0, PX1, PY1 = 1010, 110, 1880, 990                   # panel card
GX0, GX1, GY0, GY1 = 1120, 1790, 820, 330                   # graph area (GY0 = time axis, bottom)

# ------------------------------------------------------------------ helpers
def chip(G, s, c, wpx, col, amp, size=34, h=78, txt=WHITE, w='Bold'):
    if amp <= .002: return
    m = M(); rrect(m, c[0] - wpx / 2, c[1] - h / 2, c[0] + wpx / 2, c[1] + h / 2, h // 2, 3); glow(G, m, col, .9, .8, 5, amp)
    T_(G, s, c, size, txt, w, amp=amp)
def popchip(G, s, c, wpx, col, t, t0, amp=1.0, **k):
    u = seg(t, t0, t0 + .4)
    if u > 0: chip(G, s, c, wpx * max(.05, back(u)), col, amp * min(1, 3 * u), **k)
def gx(u): return GX0 + (GX1 - GX0) * u
def gy(v): return GY0 - (GY0 - GY1) * v
def axes(G, amp, ux=1.0, uy=1.0, xl='TIME', yl='POSITION', t=0.0, E=None, tx=None, ty=None, col=CYAN, top=None, xly=40):
    """time axis (bottom) and position axis (left), each drawn with its own build 0..1"""
    m = M(); top = GY1 if top is None else top
    if ux > 0: arrow(m, (GX0, GY0), (GX0 + (GX1 + 40 - GX0) * eout(ux), GY0), 3, .025)
    if uy > 0: arrow(m, (GX0, GY0), (GX0, GY0 - (GY0 - top + 60) * eout(uy)), 3, .04)
    glow(G, m, col, .9, .8, 4, amp)
    if ux > .3: T_(G, xl, (GX1 + 30, GY0 + xly), 22, col, 'Light', 'rm', amp=amp * seg(ux, .3, 1), track=.25)
    if uy > .3: T_(G, yl, (GX0 + 22, top - 70), 22, col, 'Light', 'lm', amp=amp * seg(uy, .3, 1), track=.25)
def sunday(u):
    """the Sunday-morning position curve (0..1 in time) -> 0..1 position"""
    u = np.asarray(u, np.float64)
    return np.interp(u, [0, .05, .36, .40, .62, .66, .74, .78, 1], [0, .02, .76, .79, .79, .76, .04, 0, 0])
_U = np.linspace(0, 1, 600)
_SY = sunday(_U)
def curve(G, u0, u1, col, amp, th=5, fn=None):
    if amp <= .002 or u1 <= u0: return
    ys = _SY if fn is None else fn(_U)
    k = (_U >= u0) & (_U <= u1)
    if k.sum() < 2: return
    pts = np.stack([gx(_U[k]), gy(ys[k])], 1).astype(np.int32)
    m = M(); cv2.polylines(m, [pts], False, 255, th, cv2.LINE_AA); glow(G, m, col, 1, 1.1, 6, amp)
PARTS = [(0.0, .40), (.40, .64), (.64, .80)]                    # rise / flat / drop
def part_glow(G, k, t, t0, amp):
    """highlight one part of the Sunday line: a brighter amber trace + a soft pulse"""
    u0, u1 = PARTS[k]; d = seg(t, t0, t0 + .7)
    if d <= 0: return
    curve(G, u0, u0 + (u1 - u0) * eout(d), AMBER, amp * (.9 + .3 * pulse(t, [t0 + .7], 1.0)), th=9)
def dot(G, c, r, col, amp):
    m = M(); cv2.circle(m, P(c), int(r), 255, -1, cv2.LINE_AA); glow(G, m, col, 1, 1.3, 7, amp)
def tri(G, a, b, col, amp, u=1.0, th=3):
    """rise/run triangle under a segment a->b (a lower-left): run along the bottom, rise up the side"""
    if amp <= .002 or u <= 0: return
    c = (b[0], a[1]); m = M()
    r1 = seg(u, 0, .5); r2 = seg(u, .5, 1)
    if r1 > 0: dashed(m, a, (a[0] + (c[0] - a[0]) * eout(r1), a[1]), 12, 8, th)
    if r2 > 0: dashed(m, c, (c[0], c[1] + (b[1] - c[1]) * eout(r2)), 12, 8, th)
    glow(G, m, col, 1, .9, 5, amp)
def panel(img, G, t, a, t0):
    card(img, G, PX0, PY0, PX1, PY1, CYAN, a * .9, seg(t, t0, t0 + .6))

# ------------------------------------------------------------------ beats
def ov_wonder(t, img, G, face, E, ct, L):
    if L == 'f':
        q = env(t, E(49.26), E(51.85) + 1, .4, .01)
        if q > 0: lower_third(img, G, 'ONE LINE', 'THE WHOLE STORY', AMBER, q, seg(t, E(49.26), E(49.6)))
        return
    floor_rings(G, face[0], 1035, t, .5 * seg(t, .4, 1.4)); fireflies(G, t, .45 * seg(t, .6, 1.8))
    r = env(t, E(17.96), E(25.0), .5, .5)                                  # recap (left)
    if r > 0:
        x0, x1 = 70, 540; card(img, G, x0, 330, x1, 680, CYAN, r, seg(t, E(17.96), E(18.4))); cx = (x0 + x1) / 2
        T_(G, 'LAST EPISODE', (cx, 385), 22, CYAN, 'Light', amp=r, track=.3)
        pop_text(G, 'USAIN BOLT', (cx, 455), 34, WHITE, t, E(19.32), 'Bold', amp=r)
        pop_text(G, 'AVERAGE · 10.44 M/S', (cx, 525), 30, AMBER, t, E(20.28), 'Bold', amp=r)
        pop_text(G, 'NOT THE WHOLE STORY', (cx, 610), 22, CYAN, t, E(23.18), 'Light', amp=r, track=.16)
    a = env(t, E(25.3), E(51.85) + 1, .6, .01)
    if a <= 0: return
    panel(img, G, t, a, E(25.3))
    T_(G, 'KINEMATICS · EPISODE 4', (RX, 175), 22, AMBER, 'Light', amp=a * seg(t, E(25.6), E(26.2)), track=.3)
    pop_text(G, 'SUNDAY MORNING', (RX, 235), 40, WHITE, t, E(30.31), 'Bold', amp=a)
    axes(G, a * .7, seg(t, E(26.3), E(27.2)), seg(t, E(26.5), E(27.4)), '', '')
    curve(G, 0, ease(seg(t, E(28.49), E(31.6))), CYAN, a)
    n = env(t, E(31.83), E(39.0), .4, .4)
    if n > 0: popchip(G, 'NO WORDS · NO PICTURES', (RX, 905), 520, VIOLET, t, E(32.39), n, size=24, h=64)
    for s, u, c0, off in (('WHERE DID HE GO?', .5, 45.0, (0, -60, 'mm')), ('WHEN DID HE / COME HOME?', .78, 47.82, (24, -80, 'lm'))):
        q = seg(t, E(c0), E(c0) + .5)
        if q > 0:
            x, y = gx(u), gy(float(sunday(u))); pop_ring(G, (x, y), 18, t, E(c0), AMBER, amp=a)
            for j, ln in enumerate(s.split(' / ')): T_(G, ln, (x + off[0], y + off[1] + 30 * j), 22, AMBER, 'Medium', off[2], amp=a * q, track=.12)
    q = seg(t, E(41.22), E(41.8))
    if q > 0: T_(G, 'BY THE END OF THIS EPISODE', (RX, 905), 22, CYAN, 'Light', amp=a * q * (1 - n), track=.2)

def ov_guess(t, img, G, face, E, ct, L):
    if L == 'f':
        q = env(t, E(19.66), E(24.75) + 1, .4, .01)
        if q > 0: lower_third(img, G, 'PAUSE · WRITE IT DOWN', 'CHECK IT AT THE END', CYAN, q, seg(t, E(19.66), E(20.0)))
        return
    floor_rings(G, face[0], 1035, t, .45); fireflies(G, t, .35)
    a = 1.0
    panel(img, G, t, a, -1)
    T_(G, 'SUNDAY MORNING', (RX, 235), 40, WHITE, 'Bold', amp=a)
    axes(G, a * .7, 1, 1, '', ''); curve(G, 0, 1, CYAN, a * .8)
    part_glow(G, 1, t, E(13.68), a); part_glow(G, 2, t, E(16.62), a)
    pop_text(G, 'FLAT = ?', (gx(.52), gy(.79) - 55), 30, AMBER, t, E(13.68), 'Bold', amp=a)
    pop_text(G, 'SUDDEN', (gx(.75), gy(.48)), 30, AMBER, t, E(16.62), 'Bold', 'lm', amp=a)
    pop_text(G, 'DROP = ?', (gx(.75), gy(.48) + 40), 30, AMBER, t, E(16.62), 'Bold', 'lm', amp=a)

def ov_see(t, img, G, face, E, ct, L):
    if L == 'f':
        q = env(t, E(39.77), E(49.0) + 1, .4, .01)
        if q > 0: lower_third(img, G, 'A GRAPH', 'A STORY IN ONE PICTURE', AMBER, q, seg(t, E(39.77), E(40.1)))
        return
    floor_rings(G, face[0], 1035, t, .45); fireflies(G, t, .35)
    a = env(t, E(7.5), E(49.0) + 1, .6, .01)
    if a <= 0: return
    panel(img, G, t, a, E(7.5))
    pop_text(G, 'POSITION-TIME GRAPH', (RX, 200), 34, WHITE, t, E(8.05), 'Bold', amp=a)
    axes(G, a, seg(t, E(11.27), E(12.3)), seg(t, E(13.55), E(14.4)), 'TIME', 'POSITION')
    pop_text(G, 'DISTANCE FROM HOME', (GX0 + 22, GY1 - 38), 18, AMBER, t, E(16.19), 'Light', 'lm', amp=a, track=.2)
    pop_text(G, 'ONE DOT · EVERY MINUTE', (RX, 905), 26, CYAN, t, E(20.16), 'Medium', amp=a * (1 - seg(t, E(30.8), E(31.3))), track=.14)
    us = np.linspace(0, 1, 16)
    for k, u in enumerate(us):                                             # dots, one by one
        t0 = E(19.44) + (E(27.1) - E(19.44)) * k / len(us)
        d = seg(t, t0, t0 + .25)
        if d > 0: dot(G, (gx(u), gy(float(sunday(u)))), 7 * back(d), AMBER, a)
    curve(G, 0, ease(seg(t, E(30.27), E(34.0))), CYAN, a)               # join the dots
    pop_text(G, 'JOIN THE DOTS', (RX, 905), 26, CYAN, t, E(31.13), 'Medium', amp=a * (1 - seg(t, E(34.6), E(35.0))), track=.14)
    pop_text(G, 'THE WHOLE WALK', (RX, 905), 26, AMBER, t, E(36.19), 'Bold', amp=a * (1 - seg(t, E(45.8), E(46.2))), track=.14)
    p = pulse(t, [E(46.43)], 1.2)                                         # time runs along the bottom, like pages
    if p > 0:
        m = M(); cv2.line(m, (GX0, GY0), (GX1 + 40, GY0), 255, 5, cv2.LINE_AA); glow(G, m, AMBER, 1, 1, 6, a * p)
    pop_text(G, 'TIME · LIKE THE PAGES OF A BOOK', (RX, 905), 24, AMBER, t, E(46.43), 'Medium', amp=a, track=.12)

# ---- walk demo (B-roll with a live position-time graph)
WALK = 'moving_towards_table'
_WT = None
def walk_track():
    global _WT
    if _WT is None: _WT = json.load(open(f'{D}/walk_track.json'))
    return _WT
def walk_t(E, t): return WALK_T0 + (t - E(55.7))
WALK_T0 = 1.2                                                              # 'move' / 'stop' / 'thiruppi move' land on the real moves
VX, VY, VW, VH = 40, 190, 1180, 664                                        # video window (left)
def ov_walk_frame(t, E, vids):
    """the walk B-roll in a hologram window (room dimmed, presenter bright) + a live position-time graph on the right"""
    wt = walk_t(E, t); fr, a, fg = load(WALK, wt)
    room = dark_grade(fr, .42, .55); a3 = a[..., None]
    v = room * (1 - a3) + fg * a3
    img = void(W * .45, H * .5, 800, .5); G = np.zeros_like(img)
    fireflies(G, t, .3)
    am = env(t, E(55.7), 1e9, .5, .01)
    vv = cv2.resize(v, (VW, VH), interpolation=cv2.INTER_AREA)
    img[VY:VY + VH, VX:VX + VW] = img[VY:VY + VH, VX:VX + VW] * (1 - am) + vv * am
    m = M(); rrect(m, VX - 4, VY - 4, VX + VW + 4, VY + VH + 4, 10, 2); glow(G, m, CYAN, .9, .7, 5, am)
    tr = walk_track(); ts = np.array(tr['t']); xs = np.array(tr['x']); k = int(np.searchsorted(ts, wt))
    # position ruler under the window: a dot follows the presenter
    ry = VY + VH + 46; m = M(); cv2.line(m, (VX, ry), (VX + VW, ry), 255, 2, cv2.LINE_AA)
    for j in range(11): cv2.line(m, (int(VX + VW * j / 10), ry - 8), (int(VX + VW * j / 10), ry + 8), 255, 2, cv2.LINE_AA)
    glow(G, m, CYAN, .8, .6, 4, am)
    T_(G, 'POSITION', (VX, ry + 40), 18, CYAN, 'Light', 'lm', amp=am, track=.25)
    if tr['t'][0] - .3 <= wt:
        xn = float(np.interp(wt, ts, xs)); dot(G, (VX + VW * xn / W, ry), 10, AMBER, am)
    # live graph (right)
    x0, y0, x1, y1 = 1270, 190, 1880, 854; card(img, G, x0, y0, x1, y1, CYAN, am * .9, seg(t, E(55.7), E(56.3)))
    gx0, gx1, gy0, gy1 = 1340, 1830, 730, 390
    m = M(); arrow(m, (gx0, gy0), (gx1 + 25, gy0), 3, .03); arrow(m, (gx0, gy0), (gx0, gy1 - 40), 3, .05); glow(G, m, CYAN, .9, .8, 4, am)
    T_(G, 'TIME', (gx1 + 20, gy0 + 34), 18, CYAN, 'Light', 'rm', amp=am, track=.25); T_(G, 'POSITION', (gx0 + 8, gy1 - 62), 18, CYAN, 'Light', 'lm', amp=am, track=.25)
    T_(G, 'MY WALK · LIVE', ((x0 + x1) / 2, y0 + 48), 26, WHITE, 'Bold', amp=am, track=.1)
    span = tr['t1'] - tr['t0']; lo, hi = min(xs), max(xs)
    kk = int(np.searchsorted(ts, min(wt, tr['t1'])))
    if kk > 1:
        px = gx0 + (gx1 - gx0) * np.clip((ts[:kk] - tr['t0']) / span, 0, 1); py = gy0 - (gy0 - gy1) * (xs[:kk] - lo) / max(1e-3, hi - lo)
        pts = np.stack([px, py], 1).astype(np.int32)
        m = M(); cv2.polylines(m, [pts], False, 255, 4, cv2.LINE_AA); glow(G, m, AMBER, 1, 1.1, 6, am)
        dot(G, (px[-1], py[-1]), 8, AMBER, am)
    for s, (p0, p1), col in zip(tr['labels'], tr['phases'], (AMBER, CYAN, AMBER, CYAN)):
        q = env(wt, p0, p1 + .25, .25, .25) if p1 < tr['phases'][-1][1] else seg(wt, p0, p0 + .25)
        if q > 0: T_(G, s, ((x0 + x1) / 2, y1 - 60), 40, col, 'Bold', amp=q * am, track=.1)
    return finish(img, G, t)

# ---- the Sunday story (see_2)
def ov_story(t, img, G, face, E, ct, L):
    if L == 'f':
        q = env(t, E(49.44), E(51.05) + 1, .4, .01)
        if q > 0: lower_third(img, G, 'YOUR GUESS', 'HOW CLOSE WERE YOU?', AMBER, q, seg(t, E(49.44), E(49.8)))
        return
    floor_rings(G, face[0], 1035, t, .45); fireflies(G, t, .35)
    a = 1.0
    panel(img, G, t, a, -1)
    pop_text(G, 'SUNDAY MORNING', (RX, 200), 40, WHITE, t, E(10.54), 'Bold', amp=a)
    axes(G, a, 1, 1, 'TIME', 'POSITION'); curve(G, 0, 1, CYAN, a * .55)
    rows = (('1 · RISING', 'LEAVING HOME', 15.62, 22.71), ('2 · FLAT', 'INSIDE A SHOP', 25.33, 33.23), ('3 · STEEP DROP', 'RUSHING HOME · ICE CREAM!', 37.13, 46.29))
    for k, (s1, s2, c0, c1) in enumerate(rows):
        part_glow(G, k, t, E(c0), a)
        u = sum(PARTS[k]) / 2; x, y = gx(u), gy(float(sunday(u)))
        on = env(t, E(c0), E(rows[k + 1][2]) if k < 2 else 1e9, .4, .4)
        if on > 0:
            T_(G, s1, (RX, 880), 34, AMBER, 'Bold', amp=a * on, track=.1)
            T_(G, s2, (RX, 935), 22, WHITE, 'Light', amp=a * on * seg(t, E(c1), E(c1) + .4), track=.18)
        pop_ring(G, (x, y), 16, t, E(c0), AMBER, amp=a)
    q = env(t, E(31.35), E(35.0), .3, .3)                                 # 'time goes on, position does not change'
    if q > 0:
        m = M(); arrow(m, (gx(.42), gy(.79) - 40), (gx(.62), gy(.79) - 40), 3, .12); glow(G, m, CYAN, 1, .9, 5, a * q)
        T_(G, 'POSITION SAME', (gx(.52), gy(.79) - 75), 18, CYAN, 'Light', amp=a * q, track=.2)

# ---- maths
BOOK = dict(A=(790, 1050), B=(1420, 557), C=(1435, 998), A2=(595, 895), B2=(1122, 516), C2=(1137, 872))                                # leaning book, right edge: table contact / top corner on the stack (proxy px)
BROLL = {'maths': [(62.2, 69.05, 'ring_sloping_doen', 2.3), (75.6, 93.55, 'Books_Forming_slope', 4.0)]}
def broll_at(beat, ct):
    for c0, c1, clip, b0 in BROLL.get(beat, []):
        if c0 <= ct <= c1 + .01: return c0, clip, b0
    return None
def ov_books(t, img, G, E):
    """measurement holograms on the leaning book"""
    # 3D slab in the plane of the book's right edge: A table contact, B top corner, C table point under B (foot of the stack)
    A, B, C = np.float32(BOOK['A']), np.float32(BOOK['B']), np.float32(BOOK['C'])
    ex = (C - A) / np.linalg.norm(C - A); ey = (C - B) / np.linalg.norm(C - B)     # in-plane right / down
    A2, B2, C2 = (np.float32(BOOK[k]) for k in ('A2', 'B2', 'C2'))         # far side of the wedge: the book's left edge (perspective)
    a = env(t, E(75.6), E(93.55) + 1, .5, .01)
    u1 = seg(t, E(76.56), E(77.6)); u2 = seg(t, E(80.78), E(81.8)); f = ease(seg(t, E(80.9), E(82.2)))
    g = a * eout(seg(t, E(75.8), E(76.8)))
    fl = lambda u, v: (1 - v) * (A + (C - A) * u) + v * (A2 + (C2 - A2) * u)   # table patch under the wedge
    if g > 0:                                                              # perspective floor grid on the table
        for k in range(-1, 6):
            v = k / 4; m = M(); dotted(m, fl(-.12, v), fl(1.12, v), 16, 2); glow(G, m, CYAN, .7, .4, 3, g * .2 * (1 - abs(v - .5) / 1.3))
        for k in range(5):
            u = k / 4; m = M(); dotted(m, fl(u, -.3), fl(u, 1.45), 16, 2); glow(G, m, CYAN, .7, .4, 3, g * .16)
    if f > 0:                                                              # glowing wedge: slope face = the book, hidden far edges dashed
        m = M(); cv2.fillPoly(m, [np.int32([A, B, B2, A2])], 255, cv2.LINE_AA); glow(G, m, CYAN, .07, .05, 10, a * f)
        m = M()
        for p0, p1 in ((A2, B2), (B2, C2), (C2, A2), (C, C2)): dashed(m, p0, p1, 10, 10, 2)
        glow(G, m, CYAN, .7, .4, 3, a * f * .35)
        m = M(); cv2.line(m, P(A), P(A2), 255, 2, cv2.LINE_AA); cv2.line(m, P(B), P(B2), 255, 2, cv2.LINE_AA); glow(G, m, CYAN, .9, .7, 4, a * f * .7)
        m = M(); cv2.fillPoly(m, [np.int32([A, B, C])], 255, cv2.LINE_AA)
        hh = np.clip((np.arange(H, dtype=np.float32)[:, None] - B[1]) / (C[1] - B[1]), 0, 1)   # brighter toward the top
        m = (m * (1 - .6 * hh)).astype(np.uint8); glow(G, m, CYAN, .1, .06, 10, a * f)
        s = 30; m = M(); cv2.polylines(m, [np.int32([C - ex * s, C - ex * s - ey * s, C - ey * s])], False, 255, 2, cv2.LINE_AA)   # right angle
        glow(G, m, WHITE, .9, .5, 3, a * f)
    if u1 > 0:                                                             # base: dotted + faint (the shot is slanted, so it is only a guide)
        m = M(); dotted(m, A, A + (C - A) * eout(u1), 14, 3)
        for k in range(1, 4):
            if eout(u1) >= k / 4: p = A + (C - A) * k / 4; cv2.line(m, P(p), P(p - ey * 14), 255, 2, cv2.LINE_AA)
        glow(G, m, CYAN, .8, .6, 4, a * .45)
    if u2 > 0:
        m = M(); cv2.line(m, P(C), P(C + (B - C) * eout(u2)), 255, 4, cv2.LINE_AA)
        for k in range(1, 4):
            if eout(u2) >= k / 4: p = C + (B - C) * k / 4; cv2.line(m, P(p), P(p - ex * 16), 255, 2, cv2.LINE_AA)
        glow(G, m, CYAN, 1, 1, 6, a)
    m = M(); dashed(m, A, B, 14, 9, 3); glow(G, m, AMBER, .9, .9, 5, a * seg(t, E(75.7), E(76.4)))
    # labels written into the slab's plane (affine: flat x -> ex, flat y -> ey, about C)
    L2 = np.zeros_like(G)
    q = lambda s_, h_: (C[0] - s_, C[1] - h_)                              # flat coords: s px left of C, h px above C
    bl = float(np.linalg.norm(C - A)); hl = float(np.linalg.norm(C - B))
    pop_text(L2, '16 CM', q(bl * .55, 74), 40, WHITE, t, E(77.06), 'Bold', amp=a)
    pop_text(L2, 'ACROSS', q(bl * .55, 34), 20, CYAN, t, E(77.94), 'Light', amp=a, track=.25)
    pop_text(L2, '8 CM', q(100, hl * .42), 40, WHITE, t, E(81.04), 'Bold', amp=a)
    pop_text(L2, 'UP', q(100, hl * .42 - 44), 20, CYAN, t, E(81.98), 'Light', amp=a, track=.25)
    if L2.any():
        R = np.float32([[ex[0], ey[0], 0], [ex[1], ey[1], 0]])
        R[:, 2] = C - R[:, :2] @ C
        G += cv2.warpAffine(L2, R, (W, H), flags=cv2.INTER_LINEAR)
    c = env(t, E(82.98), E(93.55) + 1, .4, .01)
    if c > 0:
        x0, y0, x1, y1 = 1300, 80, 1860, 420; card(img, G, x0, y0, x1, y1, CYAN, c, seg(t, E(82.98), E(83.4))); cx = (x0 + x1) / 2
        T_(G, 'STEEPNESS', (cx, 130), 22, CYAN, 'Light', amp=c, track=.3)
        pop_text(G, '8 ÷ 16', (cx, 215), 60, WHITE, t, E(84.06), 'Bold', amp=c)
        pop_text(G, '= 0.5', (cx, 300), 66, AMBER, t, E(87.02), 'Bold', amp=c)
        pop_text(G, 'SAME AS THE ROAD', (cx, 375), 20, CYAN, t, E(90.56), 'Light', amp=c, track=.2)
def ov_ring(t, img, G, E):
    q = env(t, E(62.32), E(69.05) + .2, .4, .3)
    if q > 0:
        lower_third(img, G, 'MY TABLE', 'ONE BOOK LEANING ON TWO', CYAN, q, seg(t, E(62.32), E(62.7)))

def ramp(G, t, E, a):
    """a road going up: 4 m across, 2 m up (and later a steeper one)"""
    A = (1110, 800); C = (1730, 800); B = (1730, 490)
    u = ease(seg(t, E(19.99), E(21.0)))
    if u > 0:
        m = M(); cv2.line(m, P(A), P((A[0] + (B[0] - A[0]) * u, A[1] + (B[1] - A[1]) * u)), 255, 10, cv2.LINE_AA); glow(G, m, WHITE, .5, .7, 6, a * .8)
        m = M(); dashed(m, P(A), P((A[0] + (B[0] - A[0]) * u, A[1] + (B[1] - A[1]) * u)), 18, 14, 2); glow(G, m, AMBER, 1, .6, 3, a * .8)
    tri(G, A, B, CYAN, a, seg(t, E(21.49), E(24.8)))
    pop_text(G, '4 M ACROSS', ((A[0] + C[0]) / 2, A[1] + 48), 32, WHITE, t, E(22.05), 'Bold', amp=a)
    pop_text(G, '2 M UP', (C[0] - 10, (C[1] + B[1]) / 2), 32, WHITE, t, E(24.55), 'Bold', 'rm', amp=a)
    s = seg(t, E(56.35), E(57.4))                                         # a steeper road -> bigger number
    if s > 0:
        B2 = (1730, 330); m = M(); cv2.line(m, P(A), P((A[0] + (B2[0] - A[0]) * eout(s), A[1] + (B2[1] - A[1]) * eout(s))), 255, 6, cv2.LINE_AA)
        glow(G, m, VIOLET, .9, .9, 6, a)
        pop_text(G, 'STEEPER ROAD → BIGGER NUMBER', (RX, 930), 24, VIOLET, t, E(58.71), 'Medium', amp=a, track=.1)

def ov_maths(t, img, G, face, E, ct, L):
    if L == 'f':
        q = env(t, E(129.95), E(137.3) + 1, .4, .01)
        if q > 0: lower_third(img, G, 'SLOPE OF A POSITION-TIME GRAPH', 'IS THE VELOCITY', AMBER, q, seg(t, E(129.95), E(130.3)))
        return
    floor_rings(G, face[0], 1035, t, .45); fireflies(G, t, .35)
    a = env(t, E(6.1), E(59.5) + .6, .6, .5)                              # steep = fast, then the road
    if a > 0:
        panel(img, G, t, a, E(6.1))
        h = 1 - seg(t, E(19.6), E(20.0))
        pop_text(G, 'STEEP = FAST', (RX, 330), 64, WHITE, t, E(7.24), 'Bold', amp=a * h)
        pop_text(G, 'YOUR TEACHER SAYS', (RX, 250), 22, CYAN, t, E(8.22), 'Light', amp=a * h, track=.25)
        pop_text(G, 'BUT HOW STEEP?', (RX, 480), 40, AMBER, t, E(10.66), 'Bold', amp=a * h)
        pop_text(G, 'STEEPNESS → A NUMBER', (RX, 580), 30, CYAN, t, E(12.16), 'Medium', amp=a * h, track=.1)
        r = seg(t, E(19.6), E(20.0))
        if r > 0:
            ramp(G, t, E, a * r)
            T_(G, 'A ROAD', (RX, 200), 26, CYAN, 'Light', amp=a * r, track=.3)
            c = env(t, E(39.84), E(59.5) + .6, .4, .5)
            pop_text(G, 'UP ÷ ACROSS', (1300, 330), 36, CYAN, t, E(46.12), 'Bold', amp=c)
            pop_text(G, '2 ÷ 4 = 0.5', (1300, 410), 48, AMBER, t, E(48.56), 'Bold', amp=c * (1 - seg(t, E(56.0), E(56.4))))
    a = env(t, E(98.2), E(137.3) + 1, .6, .01)                            # slope = rise / run, then on a graph
    if a <= 0: return
    panel(img, G, t, a, E(98.2))
    h = 1 - seg(t, E(108.4), E(108.8))
    pop_text(G, 'CONGRATS!', (RX, 300), 40, AMBER, t, E(98.33), 'Bold', amp=a * h)
    pop_text(G, 'STEEPNESS = SLOPE', (RX, 420), 46, WHITE, t, E(102.77), 'Bold', amp=a * h)
    pop_text(G, 'RISE ÷ RUN', (RX, 540), 64, CYAN, t, E(104.53), 'Bold', amp=a * h)
    g = seg(t, E(108.4), E(108.8))
    if g <= 0: return
    axes(G, a * g, 1, 1, 'TIME', 'POSITION')
    line = lambda u: .12 + .7 * u
    curve(G, 0, ease(seg(t, E(108.77), E(109.9))), CYAN, a * g, fn=line)
    Aa, Bb = (gx(.25), gy(line(.25))), (gx(.75), gy(line(.75)))
    tri(G, Aa, Bb, AMBER, a * g, seg(t, E(110.69), E(114.6)))
    pop_text(G, 'RISE', (Bb[0] + 70, (Aa[1] + Bb[1]) / 2 - 20), 30, AMBER, t, E(110.69), 'Bold', amp=a * g)
    pop_text(G, 'CHANGE IN POSITION', (Bb[0] + 30, (Aa[1] + Bb[1]) / 2 + 20), 16, WHITE, t, E(111.89), 'Light', 'lm', amp=a * g, track=.15)
    pop_text(G, 'RUN', ((Aa[0] + Bb[0]) / 2, Aa[1] + 40), 30, AMBER, t, E(113.75), 'Bold', amp=a * g)
    pop_text(G, 'CHANGE IN TIME', ((Aa[0] + Bb[0]) / 2, Aa[1] + 80), 16, WHITE, t, E(114.41), 'Light', amp=a * g, track=.15)
    f = seg(t, E(117.29), E(117.8))
    if f > 0:
        T_(G, 'SLOPE =', (RX - 200, 190), 30, CYAN, 'Medium', amp=a * f)
        T_(G, 'POSITION CHANGE', (RX + 90, 160), 24, WHITE, 'Bold', amp=a * f)
        m = M(); cv2.line(m, (RX - 60, 187), (RX + 240, 187), 255, 2, cv2.LINE_AA); glow(G, m, WHITE, .9, .5, 3, a * f)
        T_(G, 'TIME CHANGE', (RX + 90, 217), 24, WHITE, 'Bold', amp=a * f)
    pop_text(G, '= VELOCITY', (RX, 920), 52, AMBER, t, E(136.65), 'Bold', amp=a * g)

# ---- test: Meera vs Rahul
def ov_test(t, img, G, face, E, ct, L):
    if L == 'f':
        q = env(t, E(60.45), E(68.4) + 1, .4, .01)
        if q > 0:
            lower_third(img, G, 'GRAPH AND ARITHMETIC', 'AGREE', GREEN, q, seg(t, E(60.45), E(60.8)))
            m = M(); tick(m, (840, 983), 40); glow(G, m, GREEN, 1, 1, 6, q * seg(t, E(67.5), E(67.9)))
        return
    floor_rings(G, face[0], 1035, t, .45); fireflies(G, t, .35)
    a = env(t, E(3.9), E(68.4) + 1, .6, .01)
    if a <= 0: return
    panel(img, G, t, a, E(3.9))
    pop_text(G, 'TWO FRIENDS · TO SCHOOL', (RX, 175), 28, WHITE, t, E(4.75), 'Bold', amp=a, track=.1)
    TOP = 470
    axes(G, a, seg(t, E(4.4), E(5.2)), seg(t, E(4.6), E(5.4)), 'TIME (MIN)', 'POSITION (M)', top=TOP, xly=64)
    xm = lambda mn: gx(mn / 9.0); ym = lambda m_: GY0 - (GY0 - TOP) * m_ / 450.0
    m = M()                                                                # light grid ticks
    for mn in range(1, 10): cv2.line(m, P((xm(mn), GY0 - 6)), P((xm(mn), GY0 + 6)), 255, 2)
    for v in (100, 200, 300, 400): cv2.line(m, P((GX0 - 6, ym(v))), P((GX0 + 6, ym(v))), 255, 2)
    glow(G, m, CYAN, .7, .5, 3, a * seg(t, E(5.2), E(5.8)))
    for mn in (5, 8): T_(G, str(mn), (xm(mn), GY0 + 34), 20, WHITE, 'Light', amp=a * seg(t, E(5.2), E(5.8)))
    for v in (300, 400): T_(G, str(v), (GX0 - 22, ym(v)), 20, WHITE, 'Light', 'rm', amp=a * seg(t, E(5.2), E(5.8)))
    for name, mn, v, col, c0, c1 in (('MEERA', 5, 300, CYAN, 7.23, 8.25), ('RAHUL', 8, 400, AMBER, 13.19, 14.31)):
        u = ease(seg(t, E(c1), E(c1) + 1.6))
        if u > 0:
            m = M(); cv2.line(m, P((xm(0), ym(0))), P((xm(mn * u), ym(v * u))), 255, 5, cv2.LINE_AA); glow(G, m, col, 1, 1.1, 6, a)
            if u >= 1: dot(G, (xm(mn), ym(v)), 8, col, a)
        pop_text(G, name, (xm(mn) + (-70 if name == 'MEERA' else 40), ym(v) - 40), 28, col, t, E(c0), 'Bold', amp=a)
        k = seg(t, E(28.58), E(30.0))                                     # slope triangles
        tri(G, (xm(0), ym(0)), (xm(mn), ym(v)), col, a * .8, k)
    q = env(t, E(18.61), E(28.0), .4, .4)                                  # farther = faster?
    if q > 0:
        pop_text(G, 'FARTHER = FASTER ?', (RX, 945), 34, WHITE, t, E(20.35), 'Bold', amp=q)
        x = seg(t, E(26.62), E(27.0))
        if x > 0: m = M(); cross(m, (RX + 270, 945), 46); glow(G, m, (.3, .3, 1.0), 1, 1, 6, q * x)
    c = env(t, E(30.72), E(68.4) + 1, .4, .01)
    if c > 0:
        pop_text(G, 'MEERA · 300 ÷ 5', (RX + 30, 255), 28, CYAN, t, E(31.84), 'Bold', 'rm', amp=c)
        pop_text(G, '= 60 M/MIN', (RX + 55, 255), 32, WHITE, t, E(35.60), 'Bold', 'lm', amp=c)
        pop_text(G, 'RAHUL · 400 ÷ 8', (RX + 30, 320), 28, AMBER, t, E(40.35), 'Bold', 'rm', amp=c)
        pop_text(G, '= 50 M/MIN', (RX + 55, 320), 32, WHITE, t, E(44.63), 'Bold', 'lm', amp=c)
    w = env(t, E(47.69), E(68.4) + 1, .4, .01)
    if w > 0:
        T_(G, 'MEERA IS FASTER', (RX, 945), 40, CYAN, 'Bold', amp=w * (1 - q), track=.06)
        p = pulse(t, [E(55.58)], 1.4)
        if p > 0: m = M(); cv2.line(m, P((xm(0), ym(0))), P((xm(5), ym(300))), 255, 9, cv2.LINE_AA); glow(G, m, CYAN, 1, 1.3, 8, a * p)
        pop_text(G, 'STEEPER LINE', (xm(5) - 40, ym(300) - 90), 22, CYAN, t, E(56.12), 'Medium', amp=w, track=.15)

OV = {'wonder': ov_wonder, 'guess': ov_guess, 'see': ov_see, 'story': ov_story, 'maths': ov_maths, 'test': ov_test}

# ------------------------------------------------------------------ frame
def plain(path, tl, vids):
    """a clip frame as it is (proxy, 1080p25)"""
    if path not in vids: vids[path] = Vid(f'{D}/proxy/{path}.mp4')
    return vids[path].at(tl)
def frame_at(beat, t, vids):
    clip = CLIP[beat]; p, ct = clip_at(beat, t); E = lambda c: T(beat, c)
    if beat == 'wagain':                                                   # the ending clip, untouched
        f = plain(clip, ct, vids); return (np.clip(f, 0, 1) * 255 + .5).astype(np.uint8)
    if beat == 'walk': return ov_walk_frame(t, E, vids)
    b = broll_at(beat, ct)
    if b is not None:                                                      # slope B-roll under the explanation voice
        c0, bclip, b0 = b; f = plain(bclip, b0 + (t - E(c0)), vids).copy()
        if bclip == 'ring_sloping_doen': f = np.clip(f * 1.25, 0, 1)
        G = np.zeros_like(f)
        (ov_ring if bclip == 'ring_sloping_doen' else ov_books)(t, f, G, E)
        fi = seg(t, E(c0), E(c0) + .3)                                     # short dissolve in from black-ish
        return finish(f * (.35 + .65 * fi), G, t, vign=.22)
    fr, a, fg = load(clip, ct); fa = face_of(a)
    z, piece = cam_for(beat, t)
    bg, person, az, face, A = stage(fr, a, fg, z, fa[0], fa[1], shift_at(beat, ct))
    G = np.zeros_like(bg)
    OV[beat](t, bg, G, face, E, ct, 'b')
    a3 = az[..., None]; img = bg * (1 - a3) + person * a3; G *= 1 - .92 * a3
    OV[beat](t, img, G, face, E, ct, 'f')
    if beat == 'wonder' and t < 1.2: img = lights_out(img, fr, A, az, seg(t, .1, 1.1))
    return finish(img, G, t)

def shift_at(beat, ct):
    x = 0.0
    for c0, c1, a, b in SHIFT.get(beat, []):
        if ct >= c0: x = a + (b - a) * ease(seg(ct, c0, c1))
    return x

def render_range(beat, out, a, b):
    vids = {}; wr = Writer(out)
    for i in range(a, b): wr.write(frame_at(beat, i / FPS, vids))
    wr.close()

if __name__ == '__main__':
    beat, out = sys.argv[1], sys.argv[2]; t0, t1 = beat_span(beat)
    if len(sys.argv) > 3 and sys.argv[3].startswith('frames:'):
        a, b = map(int, sys.argv[3][7:].split('-')); render_range(beat, out, a, b)
    elif len(sys.argv) > 3:
        vids = {}
        for k, tt in enumerate(float(x) for x in sys.argv[3].split(',')):
            cv2.imwrite(f'{out}_{k}.jpg', frame_at(beat, t0 + tt, vids), [cv2.IMWRITE_JPEG_QUALITY, 85])
    else: render_range(beat, out, int(round(t0 * FPS)), int(round(t1 * FPS)))
