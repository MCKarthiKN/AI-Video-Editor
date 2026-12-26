"""Ep 3 ("Usain Bolt evlo fast?") presenter beats: RVM cut-out on the dark stage + hologram cards + 3D side panels.
Every overlay is keyed to clip seconds (E(c) maps a clip word time to the timeline).
usage: python3 comp_ep03.py <beat> <out.mp4> [stills t1,t2,... (beat-local seconds) | frames:a-b]"""
from comp_base import *

CLIP = {'wonder': 'Wonder', 'guess': 'Guess', 'see': 'See', 'example': 'See_Example', 'maths': 'Say_it_in_Maths',
        'units': 'Say_it_in_Maths_Km_m_conversion', 'bolt': 'Say_it_in_Maths_Usain_bolt_moment', 'test': 'Test_and_End', 'ending': 'Test_and_End'}
SH = -420                                   # presenter slides left while a panel is open
# (clip s from, clip s to, x from, x to) - presenter shift keyframes per beat
SHIFT = {'wonder': [(22.0, 22.8, 0, SH), (57.0, 58.9, SH, 0)], 'see': [(17.6, 18.4, 0, SH)], 'example': [(0, 1, SH, SH)],
         'maths': [(33.4, 34.4, 0, SH)], 'units': [(9.4, 10.2, 0, SH)], 'bolt': [(0, 1, SH, SH)],
         'test': [(13.2, 14.2, 0, SH)], 'ending': [(0, 1, SH, SH), (142.1, 143.1, SH, 0)]}
# 3D panels: (name, clip s where the render starts, clip s where it ends)
PANEL = {'wonder': ('race_wonder', 22.6, 57.25), 'see': ('race_see', 18.4, 37.35), 'maths': ('pool', 34.6, 90.85),
         'bolt': ('race_top', 22.39, 46.6), 'test': ('trip', 13.85, 115.75), 'ending': ('race_end', 116.2, 142.6)}
PX, PY = 1000, 40
RX = 1450                                   # centre of the right-hand panel area

def shift_at(beat, ct):
    x = 0.0
    for c0, c1, a, b in SHIFT.get(beat, []):
        if ct >= c0: x = a + (b - a) * ease(seg(ct, c0, c1))
    return x

def chip(G, s, c, wpx, col, amp, size=34, h=78, txt=WHITE, w='Bold'):
    if amp <= .002: return
    m = M(); rrect(m, c[0] - wpx / 2, c[1] - h / 2, c[0] + wpx / 2, c[1] + h / 2, h // 2, 3); glow(G, m, col, .9, .8, 5, amp)
    T_(G, s, c, size, txt, w, amp=amp)
def popchip(G, s, c, wpx, col, t, t0, amp=1.0, **k):
    u = seg(t, t0, t0 + .4)
    if u > 0: chip(G, s, c, wpx * max(.05, back(u)), col, amp * min(1, 3 * u), **k)
def harrow(G, x0, x1, y, col, amp, u=1.0, th=4):
    if amp <= .002 or u <= 0: return
    m = M(); xb = x0 + (x1 - x0) * eout(u); cv2.line(m, P((x0, y)), P((xb, y)), 255, th, cv2.LINE_AA)
    d = 1 if x1 > x0 else -1; cv2.fillPoly(m, [np.array([P((xb + 4 * d, y)), P((xb - 22 * d, y - 13)), P((xb - 22 * d, y + 13))], np.int32)], 255, cv2.LINE_AA)
    glow(G, m, col, 1, .9, 5, amp)

# ------------------------------------------------------------------ beats
def ov_wonder(t, img, G, face, E, ct, L):
    if L == 'f':
        q = env(t, E(53.0), E(57.25) - .05, .4, .3)
        if q > 0: lower_third(img, G, 'THE WHOLE RACE', 'ALWAYS 10.44 M/S?', AMBER, q, seg(t, E(53.0), E(53.4)))
        return
    floor_rings(G, face[0], 1035, t, .5 * seg(t, .4, 1.4)); fireflies(G, t, .45 * seg(t, .6, 1.8))
    r = env(t, E(5.0), E(14.9), .5, .5)                                    # recap (left)
    if r > 0:
        x0, x1 = 70, 520; card(img, G, x0, 330, x1, 640, CYAN, r, seg(t, E(5.0), E(5.45))); cx = (x0 + x1) / 2
        T_(G, 'LAST EPISODE', (cx, 385), 22, CYAN, 'Light', amp=r, track=.3)
        pop_text(G, 'DISTANCE', (cx, 460), 40, WHITE, t, E(6.73), 'Bold', amp=r); pop_text(G, 'DISPLACEMENT', (cx, 520), 40, AMBER, t, E(7.65), 'Bold', amp=r)
        pop_text(G, 'HOW FAR · WHERE IT ENDED', (cx, 590), 20, CYAN, t, E(10.75), 'Light', amp=r, track=.16)
    a = env(t, E(15.25), E(22.2), .6, .5)                                  # title (right)
    if a > 0:
        u = seg(t, E(15.25), E(16.3)); s = 'KINEMATICS'; k = max(1, int(len(s) * eout(u)))
        T_(G, s[:k], (1560, 400), 58, WHITE, 'Bold', amp=a, track=.22)
        m = M(); cv2.line(m, (int(1560 - 300 * eout(u)), 455), (int(1560 + 300 * eout(u)), 455), 255, 2, cv2.LINE_AA); glow(G, m, CYAN, .9, .8, 4, a)
        T_(G, 'EPISODE 3', (1560, 495), 30, AMBER, 'Regular', amp=a * seg(t, E(16.3), E(16.8)), track=.2)
        pop_text(G, '+ TIME', (1560, 575), 46, CYAN, t, E(19.99), 'Bold', amp=a)
        pop_text(G, 'BERLIN · 2009', (1560, 650), 30, AMBER, t, E(20.99), 'Medium', amp=a, track=.2)
    q = env(t, E(58.4), E(64.2) + .4, .4, .4)                              # a question
    if q > 0:
        u = seg(t, E(58.47), E(58.9)); T_(G, '?', (1560, 450), 170, AMBER, 'Bold', amp=q, scale=max(.05, back(u)), halo=.8, sblur=8)
        pop_text(G, 'THE ANSWER IS IN THIS VIDEO', (1560, 620), 26, WHITE, t, E(61.71), 'Medium', amp=q, track=.14)
    p = env(t, E(68.75), E(76.3) + 1, .4, .01)                             # pause + comment
    if p > 0:
        u = back(seg(t, E(68.75), E(69.2))); m = M(); c = (1560, 400)
        cv2.rectangle(m, P((c[0] - 45 * u, c[1] - 50 * u)), P((c[0] - 15 * u, c[1] + 50 * u)), 255, -1); cv2.rectangle(m, P((c[0] + 15 * u, c[1] - 50 * u)), P((c[0] + 45 * u, c[1] + 50 * u)), 255, -1)
        cv2.circle(m, c, int(85 * u), 255, 3, cv2.LINE_AA); glow(G, m, CYAN, .7, .8, 6, p)
        T_(G, 'PAUSE · THINK', (1560, 530), 26, CYAN, 'Light', amp=p * seg(t, E(69.37), E(69.8)), track=.25)
        popchip(G, 'COMMENT YOUR GUESS', (1560, 630), 520, AMBER, t, E(71.65), p, size=28)

def ov_guess(t, img, G, face, E, ct, L):
    if L == 'f': return
    floor_rings(G, face[0], 1035, t, .45); fireflies(G, t, .4)
    a = env(t, E(5.35), E(21.0), .4, .5)                                   # poll card (right)
    if a > 0:
        x0, x1 = 1320, 1860; card(img, G, x0, 210, x1, 800, CYAN, a, seg(t, E(5.35), E(5.8))); cx = (x0 + x1) / 2
        T_(G, 'YOUR GUESS', (cx, 260), 22, CYAN, 'Light', amp=a, track=.3)
        pop_text(G, 'DID BOLT EVER RUN', (cx, 330), 30, WHITE, t, E(7.79), 'Bold', amp=a)
        pop_text(G, '10.44 M/S', (cx, 395), 54, AMBER, t, E(11.43), 'Bold', amp=a)
        for k, (s, tp) in enumerate((('A · YES, AT SOME MOMENT', E(10.63)), ('B · ALWAYS FASTER', E(15.21)), ('C · ALWAYS SLOWER', E(17.13)))):
            popchip(G, s, (cx, 500 + k * 95), 470, CYAN if k == 0 else AMBER if k == 1 else VIOLET, t, tp, a, size=24, h=70)
    h = env(t, E(21.44), E(29.5), .4, .5)                                  # hint
    if h > 0:
        x0, x1 = 1320, 1860; card(img, G, x0, 330, x1, 650, AMBER, h, seg(t, E(21.44), E(21.9))); cx = (x0 + x1) / 2
        T_(G, 'FIRST, THINK', (cx, 385), 22, AMBER, 'Light', amp=h, track=.3)
        pop_text(G, 'AT THE START LINE', (cx, 460), 34, WHITE, t, E(23.96), 'Bold', amp=h)
        pop_text(G, 'SPEED = ?', (cx, 540), 52, AMBER, t, E(25.82), 'Bold', amp=h)
        pop_text(G, "DON'T ANSWER YET", (cx, 610), 20, CYAN, t, E(28.84), 'Light', amp=h, track=.2)
    w = env(t, E(29.75), E(37.95) + 1, .4, .01)
    if w > 0:
        pop_text(G, 'WAIT TILL THE END', (1590, 420), 40, WHITE, t, E(31.53), 'Bold', amp=w)
        popchip(G, 'THEN COMMENT', (1590, 520), 420, AMBER, t, E(37.21), w, size=30)

def ov_see(t, img, G, face, E, ct, L):
    if L == 'f':
        f = env(t, E(8.63), E(17.6), .4, .5)
        if f > 0:
            card(img, G, 1260, 820, 1860, 1030, AMBER, f, seg(t, E(8.63), E(9.0)))
            T_(G, 'AVERAGE SPEED', (1560, 870), 26, AMBER, 'Light', amp=f, track=.25)
            pop_text(G, 'TOTAL DISTANCE', (1560, 932), 36, WHITE, t, E(11.21), 'Bold', amp=f)
            pop_text(G, '÷ TOTAL TIME', (1560, 988), 36, WHITE, t, E(12.67), 'Bold', amp=f)
        n = env(t, E(30.81), E(37.35) + 1, .4, .01)
        if n > 0: lower_third(img, G, 'IN REAL LIFE', 'NOBODY RUNS AT ONE SPEED', AMBER, n, seg(t, E(30.81), E(31.2)))
        return
    floor_rings(G, face[0], 1035, t, .45); fireflies(G, t, .35)
    s = env(t, E(15.15), E(17.9), .3, .3)
    if s > 0: pop_text(G, 'WHAT DOES IT MEAN?', (1560, 640), 30, CYAN, t, E(16.13), 'Medium', amp=s, track=.14)

# --- example: 2D speed panel (right), slow-fast-slow runner, average line
_U = np.linspace(0, 1, 2001); _F = .35 + .9 * np.sin(np.pi * _U) ** 1.4         # speed shape along the 100 m
_TT = np.concatenate([[0], np.cumsum(1 / _F[1:] * np.diff(_U))]); _TT /= _TT[-1]  # time fraction to reach each point
_VS = _F / (1 / np.trapezoid(1 / _F, _U))                                             # m/s for 100 m in 100 s (time-mean = 1)
def ex_pos(u): return float(np.interp(u, _TT, _U))
def ov_example(t, img, G, face, E, ct, L):
    if L == 'f':
        s = env(t, E(61.83), E(65.0) + 1, .4, .01)
        if s > 0:
            card(img, G, 60, 860, 940, 1040, GREEN, s, seg(t, E(61.83), E(62.2)))
            pop_text(G, 'STRENGTH · ONE SIMPLE NUMBER', (500, 915), 30, GREEN, t, E(62.81), 'Bold', amp=s)
            pop_text(G, 'WEAKNESS · HIDES THE DETAILS', (500, 985), 30, AMBER, t, E(64.15), 'Bold', amp=s)
        return
    floor_rings(G, face[0], 1035, t, .45); fireflies(G, t, .35)
    a = env(t, E(18.0), E(65.0) + 1, .6, .01)
    if a <= 0: return
    X0, X1, TY = 1090, 1800, 330
    card(img, G, 1010, 90, 1880, 1000, CYAN, a * .9, seg(t, E(18.0), E(18.6)))
    m = M(); cv2.line(m, (X0, TY), (X1, TY), 255, 2, cv2.LINE_AA)
    for k in range(11): cv2.line(m, (int(X0 + (X1 - X0) * k / 10), TY - (12 if k % 5 == 0 else 6)), (int(X0 + (X1 - X0) * k / 10), TY + (12 if k % 5 == 0 else 6)), 255, 2, cv2.LINE_AA)
    glow(G, m, CYAN, .8, .7, 4, a)
    T_(G, 'START', (X0, TY + 42), 18, CYAN, 'Light', amp=a, track=.2); pop_text(G, '100 M', (X1, TY + 42), 26, WHITE, t, E(24.39), 'Bold', amp=a)
    u = seg(t, E(18.3), E(27.6)); x = ex_pos(u)                            # runner
    m = M(); cv2.circle(m, P((X0 + (X1 - X0) * x, TY - 34)), 13, 255, -1, cv2.LINE_AA); glow(G, m, AMBER, 1, 1.4, 8, a)
    T_(G, f'{int(round(100 * u))} S', (1445, 175), 56, AMBER, 'Bold', amp=a * seg(t, E(18.3), E(18.8)))
    T_(G, 'TIME', (1445, 228), 18, CYAN, 'Light', amp=a * seg(t, E(18.3), E(18.8)), track=.3)
    e = env(t, E(29.35), E(40.3), .4, .4)                                  # 100 / 100 = 1
    if e > 0:
        pop_text(G, '100 M ÷ 100 S', (1445, 470), 40, WHITE, t, E(29.35), 'Bold', amp=e)
        pop_text(G, '= 1 M/S', (1445, 540), 54, AMBER, t, E(32.41), 'Bold', amp=e)
    g = seg(t, E(40.3), E(40.9))                                           # speed vs distance plot
    if g > 0:
        PX0, PX1, PY0, PY1 = X0, X1, 900, 520; vmax = _VS.max() * 1.15
        m = M(); cv2.line(m, (PX0, PY0), (PX1, PY0), 255, 2, cv2.LINE_AA); cv2.line(m, (PX0, PY0), (PX0, PY1), 255, 2, cv2.LINE_AA); glow(G, m, CYAN, .7, .6, 4, a * g)
        T_(G, 'SPEED', (PX0 + 8, PY1 - 10), 18, CYAN, 'Light', 'lb', amp=a * g, track=.25)
        T_(G, 'DISTANCE', (PX1, PY0 + 30), 18, CYAN, 'Light', 'rm', amp=a * g, track=.25)
        draw = seg(t, E(40.44), E(47.0)); n = max(2, int(2000 * draw))
        pts = np.stack([PX0 + (PX1 - PX0) * _U[:n], PY0 - (PY0 - PY1) * _VS[:n] / vmax], 1).astype(np.int32)
        m = M(); cv2.polylines(m, [pts], False, 255, 4, cv2.LINE_AA); glow(G, m, AMBER, 1, 1.1, 6, a * g)
        for s, uu, tp in (('SLOW', .07, E(41.6)), ('FAST', .5, E(43.44)), ('SLOW', .93, E(46.96))):
            pop_text(G, s, (PX0 + (PX1 - PX0) * uu, PY0 - (PY0 - PY1) * float(np.interp(uu, _U, _VS)) / vmax - 40), 24, WHITE, t, tp, 'Bold', amp=a)
        av = seg(t, E(51.97), E(52.9))
        if av > 0:
            y = PY0 - (PY0 - PY1) * 1.0 / vmax; m = M(); dashed(m, (PX0, y), (PX0 + (PX1 - PX0) * eout(av), y), 18, 10, 3); glow(G, m, WHITE, 1, .9, 5, a)
            pop_text(G, 'AVERAGE · 1 M/S', ((PX0 + PX1) / 2, y + 34), 24, WHITE, t, E(52.57), 'Bold', amp=a)
            pop_text(G, 'ONE VALUE FOR ALL OF IT', (1445, 470), 32, AMBER, t, E(56.11), 'Bold', amp=a)

def ov_maths(t, img, G, face, E, ct, L):
    if L == 'f':
        o = env(t, E(77.5), E(90.85) + 1, .4, .01)
        if o > 0:
            card(img, G, 60, 860, 940, 1040, CYAN, o, seg(t, E(77.5), E(77.9)))
            pop_text(G, 'ONE MOTION · TWO VALUES', (500, 912), 30, WHITE, t, E(78.02), 'Bold', amp=o)
            pop_text(G, 'SPEED 4 M/S', (300, 985), 30, AMBER, t, E(85.53), 'Bold', amp=o); pop_text(G, 'VELOCITY 0', (700, 985), 30, CYAN, t, E(86.75), 'Bold', amp=o)
            u = seg(t, E(89.39), E(89.8))
            if u > 0: m = M(); tick(m, (885, 912), 46 * back(u), 6); glow(G, m, GREEN, 1, 1.1, 6, o)
        return
    floor_rings(G, face[0], 1035, t, .45); fireflies(G, t, .35)
    r = env(t, E(4.87), E(14.6), .4, .5)
    if r > 0:
        pop_text(G, 'DISTANCE', (1560, 400), 44, WHITE, t, E(6.05), 'Bold', amp=r); pop_text(G, 'DISPLACEMENT', (1560, 470), 44, AMBER, t, E(6.93), 'Bold', amp=r)
        pop_text(G, '+ TIME', (1560, 560), 50, CYAN, t, E(9.49), 'Bold', amp=r)
    for (x0, x1, lab, l1, l2, col, t0, t1, t2) in ((60, 600, 'AVERAGE SPEED', 'TOTAL DISTANCE', '÷ TIME', AMBER, 15.6, 16.26, 17.02),
                                                   (1320, 1860, 'AVERAGE VELOCITY', 'DISPLACEMENT', '÷ TIME', CYAN, 21.9, 22.78, 23.7)):
        f = env(t, E(t0 - .2), E(33.2), .4, .5)
        if f <= 0: continue
        card(img, G, x0, 330, x1, 600, col, f, seg(t, E(t0 - .2), E(t0 + .2))); cx = (x0 + x1) / 2
        T_(G, lab, (cx, 385), 24, col, 'Light', amp=f, track=.25)
        pop_text(G, l1, (cx, 465), 40, WHITE, t, E(t1), 'Bold', amp=f); pop_text(G, l2, (cx, 535), 40, WHITE, t, E(t2), 'Bold', amp=f)
        if col is AMBER: pop_text(G, '= AVERAGE SPEED', (cx, 650), 22, AMBER, t, E(18.8), 'Medium', amp=f * 0, track=.1)

def ov_units(t, img, G, face, E, ct, L):
    if L == 'f': return
    floor_rings(G, face[0], 1035, t, .45); fireflies(G, t, .35)
    a = env(t, E(10.0), E(87.0) + 1, .5, .01)
    if a <= 0: return
    card(img, G, 1010, 90, 1880, 1000, CYAN, a * .9, seg(t, E(10.0), E(10.5)))
    dim = 1 - .55 * seg(t, E(54.5), E(55.2))
    T_(G, 'TWO UNITS', (RX, 150), 22, CYAN, 'Light', amp=a, track=.3)
    popchip(G, 'M/S', (1240, 230), 260, CYAN, t, E(11.63), a * dim, size=40); popchip(G, 'KM/H', (1660, 230), 260, AMBER, t, E(15.87), a * dim, size=40)
    pop_text(G, '1 KM = 1000 M', (RX, 350), 42, WHITE, t, E(28.02), 'Bold', amp=a * dim)
    pop_text(G, '1 H = 3600 S', (RX, 420), 42, WHITE, t, E(31.8), 'Bold', amp=a * dim)
    pop_text(G, '1 KM/H = 1000 M ÷ 3600 S', (RX, 510), 36, CYAN, t, E(37.7), 'Medium', amp=a * dim)
    pop_text(G, '= 5/18 M/S', (RX, 580), 52, AMBER, t, E(46.68), 'Bold', amp=a * dim)
    b = seg(t, E(54.5), E(55.0))                                           # the bridge
    if b > 0:
        popchip(G, 'KM/H', (1250, 790), 210, AMBER, t, E(54.6), a, size=40); popchip(G, 'M/S', (1730, 790), 210, CYAN, t, E(55.0), a, size=40)
        u1 = seg(t, E(58.42), E(59.2)); harrow(G, 1370, 1610, 745, AMBER, a, u1)
        pop_text(G, '× 5/18', (1490, 700), 44, WHITE, t, E(63.14), 'Bold', amp=a)
        u2 = seg(t, E(69.21), E(70.0)); harrow(G, 1610, 1370, 840, CYAN, a, u2)
        pop_text(G, '× 18/5', (1490, 895), 44, WHITE, t, E(69.93), 'Bold', amp=a)

def ov_bolt(t, img, G, face, E, ct, L):
    if L == 'f':
        h = env(t, E(41.56), E(46.6) + 1, .4, .01)
        if h > 0: lower_third(img, G, 'A HUMAN BEING', 'AT 45 KM/H · THINK ABOUT IT', AMBER, h, seg(t, E(41.56), E(41.95)))
        return
    floor_rings(G, face[0], 1035, t, .45); fireflies(G, t, .35)
    c = env(t, E(4.84), E(19.45), .5, .5)
    if c > 0:
        card(img, G, 1100, 260, 1800, 720, AMBER, c, seg(t, E(4.84), E(5.3)))
        T_(G, "BOLT'S AVERAGE", (RX, 315), 24, AMBER, 'Light', amp=c, track=.28)
        pop_text(G, '10.44 M/S', (RX, 405), 62, WHITE, t, E(6.62), 'Bold', amp=c)
        pop_text(G, '× 18/5', (RX, 500), 44, CYAN, t, E(11.84), 'Bold', amp=c)
        pop_text(G, '≈ 37.6 KM/H', (RX, 610), 62, AMBER, t, E(17.25), 'Bold', amp=c)
    k = env(t, E(37.78), E(46.6) + 1, .4, .01)
    if k > 0:
        pop_text(G, '≈ 45 KM/H', (RX, 860), 76, AMBER, t, E(38.4), 'Bold', amp=k)
        T_(G, '12.4 × 18/5', (RX, 940), 26, CYAN, 'Light', amp=k * seg(t, E(38.9), E(39.3)), track=.2)

def ov_test(t, img, G, face, E, ct, L):
    if L == 'f':
        for s1, s2, col, a0, a1, tp in (('AVERAGE SPEED IS NOT', 'THE AVERAGE OF SPEEDS', AMBER, 52.44, 55.6, 53.44),
                                        ('THE FORMULA', 'TOTAL DISTANCE ÷ TOTAL TIME', CYAN, 55.87, 64.5, 59.33),
                                        ('DON\'T AVERAGE THE SPEEDS', 'USE THE FORMULA', AMBER, 101.0, 106.0, 103.81),
                                        ('AVERAGE SPEED', 'ONLY A SUMMARY', CYAN, 108.0, 115.75 + 1, 109.08)):
            q = env(t, E(a0), E(a1), .4, .4 if a1 < 115 else .01)
            if q > 0:
                card(img, G, 60, 880, 940, 1030, col, q, seg(t, E(a0), E(a0) + .4))
                T_(G, s1, (500, 928), 24, col, 'Light', amp=q, track=.22); pop_text(G, s2, (500, 990), 36, WHITE, t, E(tp), 'Bold', amp=q)
        return
    floor_rings(G, face[0], 1035, t, .45); fireflies(G, t, .35)
    q = env(t, E(4.37), E(13.4), .4, .5)
    if q > 0:
        x0, x1 = 1320, 1860; card(img, G, x0, 320, x1, 680, AMBER, q, seg(t, E(4.37), E(4.8))); cx = (x0 + x1) / 2
        T_(G, 'TEST', (cx, 375), 24, AMBER, 'Light', amp=q, track=.35)
        pop_text(G, 'MOST PEOPLE', (cx, 450), 40, WHITE, t, E(6.45), 'Bold', amp=q); pop_text(G, 'GET THIS WRONG', (cx, 510), 40, WHITE, t, E(7.73), 'Bold', amp=q)
        popchip(G, 'GOT IT? COMMENT', (cx, 610), 420, CYAN, t, E(12.35), q, size=28)

def ov_ending(t, img, G, face, E, ct, L):
    if L == 'f':
        n = env(t, E(135.66), E(142.4), .4, .5)
        if n > 0: lower_third(img, G, 'NEXT EPISODE', 'GRAPHS', AMBER, n, seg(t, E(135.66), E(136.0)))
        s = env(t, E(128.98), E(135.3), .4, .4)
        if s > 0: lower_third(img, G, 'AVERAGE SPEED CAN\'T TELL', 'IT IS ONLY A SUMMARY', CYAN, s, seg(t, E(128.98), E(129.4)))
        return
    floor_rings(G, face[0], 1035, t, .45); fireflies(G, t, .4)
    if ct > 142.4:                                                          # sign-off (right, presenter back in the centre)
        pop_text(G, 'KEEP THINKING', (1670, 380), 36, WHITE, t, E(143.61), 'Bold'); pop_text(G, 'KEEP QUESTIONING', (1670, 436), 36, WHITE, t, E(144.69), 'Bold')
        h = eout(seg(t, E(146.45), E(146.45) + .7))
        if h > 0: T_(G, 'HAPPY', (1670, 550), 56, WHITE, 'Bold', amp=h, track=.12); T_(G, 'LEARNING', (1670, 622), 56, AMBER, 'Bold', amp=h, track=.12)

OV = {'wonder': ov_wonder, 'guess': ov_guess, 'see': ov_see, 'example': ov_example, 'maths': ov_maths, 'units': ov_units,
      'bolt': ov_bolt, 'test': ov_test, 'ending': ov_ending}

def frame_at(beat, t, vids):
    clip = CLIP[beat]; p, ct = clip_at(beat, t); E = lambda c: T(beat, c)
    fr, a, fg = load(clip, ct); fa = face_of(a)
    z, piece = cam_for(beat, t)
    bg, person, az, face, A = stage(fr, a, fg, z, fa[0], fa[1], shift_at(beat, ct))
    G = np.zeros_like(bg)
    if beat in PANEL:                                                       # 3D panel behind the presenter
        name, c0, c1 = PANEL[beat]; t0 = E(c0); pa = env(t, t0 - .1, E(c1), .6, .5)
        if pa > 0:
            v = vids[name].at(t - t0)
            if v is not None: screen_in(bg, v, PX, PY, pa)
    OV[beat](t, bg, G, face, E, ct, 'b')
    a3 = az[..., None]; img = bg * (1 - a3) + person * a3; G *= 1 - .92 * a3
    OV[beat](t, img, G, face, E, ct, 'f')
    if beat == 'wonder' and t < 1.2: img = lights_out(img, fr, A, az, seg(t, .1, 1.1))
    return finish(img, G, t)

def vids_for(beat): return {PANEL[beat][0]: Vid(f'{D}/r3d/{PANEL[beat][0]}.mp4')} if beat in PANEL else {}
def render_range(beat, out, a, b):
    vids = vids_for(beat); wr = Writer(out)
    for i in range(a, b): wr.write(frame_at(beat, i / FPS, vids))
    wr.close()

if __name__ == '__main__':
    beat, out = sys.argv[1], sys.argv[2]; t0, t1 = beat_span(beat)
    if len(sys.argv) > 3 and sys.argv[3].startswith('frames:'):
        a, b = map(int, sys.argv[3][7:].split('-')); render_range(beat, out, a, b)
    elif len(sys.argv) > 3:
        vids = vids_for(beat)
        for k, tt in enumerate(float(x) for x in sys.argv[3].split(',')):
            cv2.imwrite(f'{out}_{k}.jpg', frame_at(beat, t0 + tt, vids), [cv2.IMWRITE_JPEG_QUALITY, 85])
    else: render_range(beat, out, int(round(t0 * FPS)), int(round(t1 * FPS)))
