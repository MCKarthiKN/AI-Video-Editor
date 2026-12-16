"""Ep 2 room + overhead beats (room, maths, test, paths). usage: python3 comp_over.py <beat> <out.mp4> [stills t1,t2,... | frames:a-b]"""
import sys, math, json
import numpy as np, cv2
from fx import *

CLIP = {'room': 'E02_B_0200', 'maths': 'E02_B_0430', 'test': 'Test_Batsmen_example', 'paths': 'E02_B_0930'}
BLUE, TEAL = (1.0, .55, .25), (.75, 1.0, .45)

class Src:
    """proxy frames by clip time; sequential when possible, re-seeks otherwise"""
    def __init__(self, clip): self.clip, self.r, self.next = clip, None, None
    def get(self, ct):
        if self.r is None or abs(ct - self.next) > .5 / FPS:
            if self.r: self.r.close()
            self.r = _PR(self.clip, ct)
        self.next = ct + 1 / FPS; return self.r.read()
class _PR(Reader):
    def __init__(self, clip, t0):
        self.w, self.h, self.last = W, H, None
        self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{t0:.3f}', '-i', f'{D}/proxy/{clip}.mp4', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)

def seq_line(G, parts, cx, y, size, t, w='Bold', anchor='m', amp=1.0, gap=None):
    """a line built from parts [(text, t_on, colour)], each popping in at its own time, laid out as if complete"""
    gap = size * .45 if gap is None else gap
    ws = [text_mask(s, size, w).shape[1] for s, _, _ in parts]; tot = sum(ws) + gap * (len(parts) - 1)
    x = cx - tot / 2 if anchor == 'm' else cx
    for (s, t0, col), wd in zip(parts, ws):
        u = seg(t, t0, t0 + .35)
        if u > 0: T_(G, s, (x + wd / 2, y), size, col, w, amp=amp * min(1, 3 * u), scale=max(.05, back(u)))
        x += wd + gap

# ================================================================ room: tape, there and back
RX = {int(k): v for k, v in json.load(open(f'{D}/tracks/room_x.json')).items()}
TABLE_X, SWITCH_X, TRK_Y = 1340, 160, 1012
def room_x(ct):
    n = int(round(ct * FPS)) + 1
    for d in range(0, 8):
        for k in (n - d, n + d):
            if k in RX: return RX[k][0]
    return TABLE_X
def tape_mask(fr):
    hsv = cv2.cvtColor((fr * 255).astype(np.uint8), cv2.COLOR_BGR2HSV)
    m = ((hsv[..., 0] > 155) & (hsv[..., 1] > 70) & (hsv[..., 2] > 110)).astype(np.uint8) * 255
    return cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
def ov_room(t, ct, img, G, E, L, fr):
    if L == 'f':
        a = env(t, E(5.6), E(20.0), .5, .6)                                # the tape glows
        if a > 0: glow(G, cv2.dilate(tape_mask(fr), np.ones((3, 3), np.uint8)), CYAN, .9, 1.3, 6, a * .9)
        w = env(t, E(20.3), E(52.8) + 1, .5, .01)                          # floor track: there and back
        if w > 0:
            u = ease(seg(t, E(20.3), E(21.3))); m = M()
            partial_line(m, (TABLE_X, TRK_Y), (SWITCH_X, TRK_Y), u, 3)
            for x in (TABLE_X, SWITCH_X): cv2.line(m, (x, TRK_Y - 14), (x, TRK_Y + 14), 255, 3, cv2.LINE_AA)
            glow(G, m, CYAN, .8, .7, 4, w * .8)
            T_(G, 'TABLE', (TABLE_X, TRK_Y - 44), 22, CYAN, 'Light', amp=w * u, track=.2)
            T_(G, 'SWITCH BOARD', (SWITCH_X + 10, TRK_Y - 44), 22, CYAN, 'Light', 'lm', amp=w * u, track=.2)
            x = min(TABLE_X, max(SWITCH_X, room_x(ct))); turn = 25.24
            if ct < turn: gx, bx = min(TABLE_X, max(x, SWITCH_X)), None
            else: gx, bx = SWITCH_X, x
            xs = [room_x(c) for c in np.arange(21.8, min(ct, turn), .2)]; gmin = min([TABLE_X] + xs) if ct < turn else SWITCH_X
            g = M(); cv2.line(g, (TABLE_X, TRK_Y - 22), (int(max(gmin, SWITCH_X)), TRK_Y - 22), 255, 4, cv2.LINE_AA)
            if ct >= turn: cv2.line(g, (SWITCH_X, TRK_Y + 22), (int(max(bx, SWITCH_X)), TRK_Y + 22), 255, 4, cv2.LINE_AA)
            glow(G, g, AMBER, 1, 1.1, 6, w * seg(t, E(21.8), E(22.3)))
            if E(21.8) <= t <= E(29.0):                                        # live marker + counter
                d = 90 * (TABLE_X - max(gmin, SWITCH_X)) / (TABLE_X - SWITCH_X) if ct < turn else 90 + 90 * (bx - SWITCH_X) / (TABLE_X - SWITCH_X)
                k = env(t, E(21.8), E(29.0), .3, .4); m = M(); cv2.circle(m, (int(x), TRK_Y), 11, 255, -1, cv2.LINE_AA); glow(G, m, WHITE, 1, 2, 8, k)
                T_(G, f'{d:.0f} IN', (int(min(1800, max(120, x))), TRK_Y - 92), 40, WHITE, 'Bold', amp=k)
            z = seg(t, E(40.12), E(40.5))                                      # start = end
            if z > 0:
                pop_ring(G, (TABLE_X, TRK_Y), 34, t, E(40.12), AMBER, 3, w); T_(G, 'START = END', (TABLE_X + 10, TRK_Y + 50), 22, AMBER, 'Medium', amp=w * z, track=.2)
        return
    a = env(t, E(7.2), E(20.1), .5, .5)                                    # tape counter (top right)
    if a > 0:
        x0, x1, y0 = 1300, 1860, 70; card(img, G, x0, y0, x1, y0 + 275, CYAN, a, seg(t, E(7.2), E(7.6))); cx = (x0 + x1) / 2
        T_(G, 'TABLE → SWITCH BOARD', (cx, y0 + 50), 22, CYAN, 'Light', amp=a, track=.2)
        seq_line(G, [('60', E(12.4), WHITE), ('+', E(16.72), CYAN), ('30', E(16.72) + .15, WHITE)], cx, y0 + 120, 50, t, amp=a)
        if t < E(12.4): T_(G, '? IN', (cx, y0 + 120), 50, CYAN, 'Bold', amp=a * .6)
        seq_line(G, [('=', E(18.92), CYAN), ('90 IN', E(18.92) + .1, AMBER)], cx, y0 + 192, 54, t, amp=a)
        T_(G, '≈ 2.3 M', (cx, y0 + 243), 20, CYAN, 'Light', amp=a * seg(t, E(19.3), E(19.7)), track=.2)
    d = env(t, E(28.6), E(52.8) + 1, .5, .01)                              # distance / displacement (top left)
    if d > 0:
        card(img, G, 60, 60, 680, 250, CYAN, d, seg(t, E(28.6), E(29.0)))
        T_(G, 'TOTAL DISTANCE', (370, 105), 22, CYAN, 'Light', amp=d, track=.22)
        seq_line(G, [('90', E(31.74), WHITE), ('+', E(32.36), CYAN), ('90', E(33.40), WHITE), ('=', E(34.30), CYAN), ('180 IN', E(34.92), WHITE)], 370, 185, 52, t, amp=d)
    z = env(t, E(37.5), E(52.8) + 1, .5, .01)
    if z > 0:
        card(img, G, 60, 280, 680, 470, AMBER, z, seg(t, E(37.5), E(37.9)))
        T_(G, 'DISPLACEMENT', (370, 325), 22, AMBER, 'Light', amp=z, track=.22)
        u = seg(t, E(40.12), E(40.5)); b = 1 + .12 * pulse(t, [E(52.43)])
        if u > 0: T_(G, '0 IN', (370, 405), 64, (.8, .92, 1.0), 'Bold', amp=z * min(1, 3 * u), scale=max(.05, back(u)) * b)
        else: T_(G, '?', (370, 405), 56, AMBER, 'Bold', amp=z * .6)
        seq_line(G, [('SAME START', E(45.86), CYAN), ('·', E(48.09), CYAN), ('SAME FINISH', E(48.09), CYAN)], 370, 515, 24, t, 'Medium', amp=z)

# ================================================================ maths: the number line
NX = {-4: (278, 668), -3: (420, 660), -2: (612, 656), -1: (785, 652), 0: (920, 645), 1: (1058, 650), 2: (1245, 650), 3: (1430, 652), 4: (1612, 650)}
NLP = [(150, 672)] + [NX[k] for k in range(-4, 5)] + [(1690, 648)]
COIN = json.load(open(f'{D}/tracks/nl_coin.json'))
def coin_at(ct):
    n = int(round(ct * FPS)); xs, ys = [], []
    for k in range(n - 3, n + 4):
        if 0 <= k < len(COIN) and COIN[k] and COIN[k][2] > 5000: xs.append(COIN[k][0]); ys.append(COIN[k][1])
    if xs: return (float(np.median(xs)), float(np.median(ys)))
    for d in range(4, 80):           # hidden under the hand: nearest seen position
        for k in (n - d, n + d):
            if 0 <= k < len(COIN) and COIN[k] and COIN[k][2] > 5000: return (COIN[k][0], COIN[k][1])
    return NX[2]
def ov_maths(t, ct, img, G, E, L, fr):
    if L == 'f': return
    u = seg(t, E(0.87), E(2.7)); amp = .95 - .45 * seg(t, E(4.3), E(5.3))      # line sweeps on, then rests faint
    if u > 0:
        m = M(); pts = np.array(NLP, np.float32); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; s = ease(u) * L_[-1]
        k = np.searchsorted(L_, s); q = list(pts[:k]) + ([pts[k - 1] + (pts[k] - pts[k - 1]) * (s - L_[k - 1]) / (L_[k] - L_[k - 1])] if 0 < k < len(pts) else [])
        if len(q) > 1: cv2.polylines(m, [np.array(q, np.int32)], False, 255, 3, cv2.LINE_AA)
        for j, v in enumerate(range(-4, 5)):
            uu = seg(t, E(1.67) + j * .07, E(1.67) + j * .07 + .3)
            if uu > 0: x, y = NX[v]; h = 18 * back(uu); cv2.line(m, P((x, y - h)), P((x, y + h)), 255, 3, cv2.LINE_AA)
        glow(G, m, CYAN, .9, .8, 5, amp)
    c = coin_at(ct); ca = env(t, E(8.07), E(24.5), .4, .8)
    if ca > 0:
        m = M(); cv2.circle(m, P(c), 52, 255, 2, cv2.LINE_AA); glow(G, m, GREEN, .8, 1, 6, ca * .8)
        T_(G, 'ANT', (c[0], c[1] - 92), 30, GREEN, 'Bold', amp=ca * seg(t, E(8.07), E(8.4)) * (1 - seg(t, E(10.0), E(10.3))), track=.2)
    p2 = NX[2]; i = env(t, E(10.29), E(28.0), .3, .6)
    if i > 0:
        pop_ring(G, p2, 62, t, E(10.29), CYAN, 3, i * (1 - .6 * seg(t, E(16.5), E(17.2))))
        pop_text(G, '+2 M', (p2[0], p2[1] - 100), 40, WHITE, t, E(10.29), 'Bold', amp=i)
        pop_text(G, 'INITIAL', (p2[0], p2[1] - 150), 26, CYAN, t, E(12.9), 'Light', amp=i)
    tr = env(t, E(15.3), E(28.0), .3, .6)                                      # the ant's walk
    if tr > 0 and t >= E(16.3):
        x = min(p2[0], c[0]); m = M(); dotted(m, (p2[0], p2[1] - 40), (x, p2[1] - 40), 16, 3)
        glow(G, m, GREEN, 1, 1, 4, tr)
    p3 = NX[-3]; f = env(t, E(19.26), E(28.0), .3, .6)
    if f > 0:
        pop_text(G, '−3 M', (p3[0], p3[1] - 100), 40, WHITE, t, E(19.26), 'Bold', amp=f)
        pop_text(G, 'FINAL', (p3[0], p3[1] - 150), 26, AMBER, t, E(22.5), 'Light', amp=f)
        pop_ring(G, p3, 62, t, E(22.5), AMBER, 3, f * seg(t, E(22.5), E(22.6)))
    fc = env(t, E(29.9), E(63.0), .5, .6)                                      # formula card (top right)
    if fc > 0:
        card(img, G, 1240, 100, 1860, 390, AMBER, fc, seg(t, E(29.9), E(30.3)))
        seq_line(G, [('ΔX', E(30.45), WHITE), ('=', E(30.89), CYAN), ('FINAL', E(31.57), WHITE), ('−', E(33.04), CYAN), ('INITIAL', E(34.32), WHITE)], 1550, 170, 34, t, amp=fc)
        seq_line(G, [('=', E(37.2), CYAN), ('(−3)', E(37.2) + .1, WHITE), ('−', E(40.0), CYAN), ('(+2)', E(40.68), WHITE)], 1550, 250, 40, t, amp=fc)
        seq_line(G, [('=', E(42.08), CYAN), ('−5 M', E(42.08) + .1, AMBER)], 1550, 335, 58, t, amp=fc)
    ar = env(t, E(46.4), E(70.5), .3, .6)                                      # the displacement arrow
    if ar > 0:
        u = ease(seg(t, E(46.4), E(48.2))); a0, a1 = (p2[0], 765), (p3[0], 765)
        m = M(); b = (a0[0] + (a1[0] - a0[0]) * u, 765)
        if u > .05: arrow(m, a0, b, 6, min(.35, 40 / max(1, abs(b[0] - a0[0]))))
        glow(G, m, AMBER, 1, 1.2, 7, ar)
        seq_line(G, [('5 M', E(49.66), WHITE), ('← LEFT', E(50.76), AMBER)], (a0[0] + a1[0]) / 2, 815, 34, t, amp=ar)
    tp = env(t, E(56.2), E(70.5), .5, .6)                                      # size + direction (top left)
    if tp > 0:
        card(img, G, 60, 100, 700, 390, CYAN, tp, seg(t, E(56.2), E(56.6)))
        T_(G, 'TWO THINGS', (380, 150), 22, CYAN, 'Light', amp=tp, track=.25)
        seq_line(G, [('SIZE', E(57.01), CYAN), ('5 M', E(57.3), WHITE)], 380, 215, 40, t, amp=tp)
        seq_line(G, [('DIRECTION', E(58.93), CYAN), ('←', E(59.2), WHITE)], 380, 280, 40, t, amp=tp)
        pop_text(G, '= DISPLACEMENT', (380, 350), 36, AMBER, t, E(61.39), 'Bold', amp=tp)
    dl = env(t, E(70.9), E(95.3) + 1, .6, .01)                                 # Δ = change
    if dl > 0:
        card(img, G, 560, 60, 1360, 360, CYAN, dl, seg(t, E(70.9), E(71.4)))
        T_(G, 'CHANGE', (960, 115), 26, CYAN, 'Light', amp=dl * (1 - seg(t, E(75.3), E(75.5))), track=.3)
        u = seg(t, E(75.45), E(75.85))
        if u > 0 and t < E(80.7):
            T_(G, 'Δ', (960, 200), 130, WHITE, 'Bold', amp=dl * min(1, 3 * u), scale=max(.05, back(u)), halo=.8, sblur=8)
            pop_text(G, 'DELTA = CHANGE', (960, 318), 30, AMBER, t, E(79.27), 'Medium', amp=dl * (1 - seg(t, E(80.5), E(80.7))))
        if t >= E(80.7):
            seq_line(G, [('ΔX', E(80.88), WHITE), ('=', E(82.08), CYAN), ('CHANGE', E(82.70), WHITE)], 960, 170, 80, t, amp=dl)
            pop_text(G, '= DISPLACEMENT', (960, 290), 44, AMBER, t, E(85.48), 'Bold', amp=dl * (1 - seg(t, E(93.1), E(93.3))))
            pop_text(G, 'CHANGE IN POSITION', (960, 290), 44, AMBER, t, E(93.35), 'Bold', amp=dl)

# ================================================================ test: the pitch drawing, then the 3D pitch
def ink_mask(fr, box=None):
    hsv = cv2.cvtColor((fr * 255).astype(np.uint8), cv2.COLOR_BGR2HSV)
    m = ((hsv[..., 0] > 95) & (hsv[..., 0] < 135) & (hsv[..., 1] > 60) & (hsv[..., 2] < 210)).astype(np.uint8) * 255
    if box:
        k = np.zeros_like(m); x0, y0, x1, y1 = box; k[y0:y1, x0:x1] = 255; m &= k
    return m
def ov_test(t, ct, img, G, E, L, fr):
    if L == 'f': return
    g = env(t, E(6.5), E(15.4), .8, .4)
    if g > 0:
        m = ink_mask(fr); sweep = (YY < 150 + 900 * ease(seg(t, E(6.5), E(7.8)))).astype(np.uint8) * 255; glow(G, cv2.bitwise_and(m, sweep), CYAN, .5, .6, 5, g * .55)
    for box, s, at, col, xy in (((760, 120, 1010, 240), 'BATSMAN', E(9.72), CYAN, (1330, 185)), ((740, 820, 1140, 1000), 'BOWLER', E(11.62), CYAN, (1330, 910)),
                                ((780, 230, 1000, 810), '20 M', E(13.98), AMBER, (1330, 520))):
        a = env(t, at, E(15.4), .3, .4)
        if a <= 0: continue
        glow(G, cv2.dilate(ink_mask(fr, box), np.ones((3, 3), np.uint8)), col, 1, 1.3, 7, a)
        m = M(); dashed(m, (box[2] + 20, (box[1] + box[3]) / 2), (xy[0] - 110, xy[1]), 10, 8, 2); glow(G, m, col, .8, .6, 3, a * seg(t, at, at + .4))
        pop_text(G, s, (xy[0] + 40, xy[1]), 56 if s == '20 M' else 40, WHITE if col is CYAN else col, t, at, 'Bold', amp=a)

# ================================================================ paths: three paths, one arrow
PJ = json.load(open(f'{D}/paths.json')); START, END = (675, 728), (1353, 330)
PATHS = [('black', WHITE, 'PATH 1'), ('blue', BLUE, 'PATH 2'), ('teal', TEAL, 'PATH 3')]
def ov_paths(t, ct, img, G, E, L, fr):
    if L == 'f': return
    dim = seg(t, E(19.5), E(20.3))
    for c, tt, col in ((START, E(4.6), GREEN), (END, E(5.4), VIOLET)):
        a = env(t, tt, E(19.8), .3, .5); pop_ring(G, c, 62, t, tt, col, 3, a)
    for k, (key, col, lab) in enumerate(PATHS):
        t0 = E((8.38, 8.74, 9.16)[k]); a = env(t, t0, E(19.8), .2, .5)
        if a <= 0: continue
        q = np.array(PJ[key]['pts'], np.float32); u = ease(seg(t, t0, t0 + 1.6)); n = max(2, int(len(q) * u))
        m = M(); cv2.polylines(m, [q[:n].astype(np.int32)], False, 255, 4, cv2.LINE_AA); glow(G, m, col, 1, 1.1, 6, a)
        if u < 1: d = M(); cv2.circle(d, P(q[n - 1]), 10, 255, -1, cv2.LINE_AA); glow(G, d, WHITE, 1, 2, 8, a)
    b = env(t, E(12.6), E(19.8), .4, .5)                                       # distance vs displacement bars (top left)
    if b > 0:
        card(img, G, 40, 40, 470, 470, CYAN, b, seg(t, E(12.6), E(13.0)))
        T_(G, 'DISTANCE', (70, 85), 22, CYAN, 'Light', 'lm', amp=b, track=.25)
        mx = max(PJ[k]['len'] for k, *_ in PATHS)
        for k, (key, col, lab) in enumerate(PATHS):
            u = ease(seg(t, E(12.92) + k * .25, E(12.92) + k * .25 + .7)); y = 130 + k * 42
            T_(G, str(k + 1), (78, y), 24, col, 'Bold', amp=b * seg(t, E(12.92), E(13.2)))
            m = M(); cv2.line(m, (110, y), (int(110 + 320 * PJ[key]['len'] / mx * u), y), 255, 12, cv2.LINE_AA); glow(G, m, col, .9, .9, 5, b)
        T_(G, 'DISPLACEMENT', (70, 280), 22, AMBER, 'Light', 'lm', amp=b * seg(t, E(17.12), E(17.5)), track=.25)
        for k in range(3):
            u = ease(seg(t, E(17.12) + .2 + k * .15, E(17.12) + .8 + k * .15)); y = 320 + k * 32
            m = M(); cv2.line(m, (110, y), (int(110 + 320 * PJ['red']['len'] / mx * u), y), 255, 10, cv2.LINE_AA); glow(G, m, AMBER, .9, .9, 5, b)
        pop_text(G, 'SAME FOR ALL 3', (255, 430), 24, WHITE, t, E(18.06), 'Bold', amp=b)
    r = env(t, E(17.12), E(19.8), .3, .5)
    if r > 0:
        q = PJ['red']['pts']; m = M(); arrow(m, q[0], q[-1], 6, .07); glow(G, m, AMBER, 1, 1.3, 7, r)
    c1 = env(t, E(20.1), E(47.5) + 1, .5, .01)                                 # the two rules
    if c1 > 0:
        T_(G, 'TWO RULES', (960, 120), 30, WHITE, 'Light', amp=c1 * seg(t, E(20.14), E(20.6)), track=.4)
        a = seg(t, E(23.6), E(24.0))
        if a > 0:
            card(img, G, 260, 180, 1660, 470, CYAN, c1, a)
            T_(G, 'RULE 1', (960, 235), 24, CYAN, 'Light', amp=c1, track=.35)
            seq_line(G, [('DISTANCE IS', E(24.10), WHITE), ('NEVER NEGATIVE', E(25.78), WHITE)], 960, 320, 56, t, amp=c1)
            pop_text(G, '−3 KM WALKED?', (920, 410), 34, AMBER, t, E(27.52), 'Medium', amp=c1)
            u = seg(t, E(29.32), E(29.7))
            if u > 0: m = M(); cross(m, (1215, 410), 40 * back(u), 6); glow(G, m, (.4, .4, 1.0), 1, 1.2, 6, c1)
        a = seg(t, E(31.4), E(31.8))
        if a > 0:
            card(img, G, 260, 540, 1660, 890, AMBER, c1, a)
            T_(G, 'RULE 2', (960, 595), 24, AMBER, 'Light', amp=c1, track=.35)
            seq_line(G, [('DISPLACEMENT', E(32.88), WHITE), ('≤', E(35.4), AMBER), ('DISTANCE', E(34.84), WHITE)], 960, 680, 56, t, amp=c1)
            pop_text(G, 'EQUAL ONLY ON A STRAIGHT LINE', (960, 775), 32, CYAN, t, E(39.13), 'Medium', amp=c1)
            pop_text(G, 'NOT EVEN ONE TURN', (960, 835), 30, AMBER, t, E(44.89), 'Bold', amp=c1)
            u = ease(seg(t, E(39.13), E(40.3)))
            if u > 0: m = M(); partial_line(m, (700, 860 - 0), (1220, 860), u, 2); glow(G, m, CYAN, .8, .7, 4, c1 * (1 - seg(t, E(44.6), E(44.9))))

OV = {'room': ov_room, 'maths': ov_maths, 'test': ov_test, 'paths': ov_paths}
GRADE = {'maths': (.5, .65), 'test': (.5, .65), 'paths': (.48, .62)}
CUT = {'test': ('cricket', 14.9)}

_src = {}
def frame_at(beat, t, vids):
    clip = CLIP[beat]; p, ct = clip_at(beat, t); E = lambda c: T(beat, c)
    if beat in CUT and t >= E(CUT[beat][1]) + .5:                               # inside the 3D cutaway
        v = vids[CUT[beat][0]].at(t - E(CUT[beat][1]))
        if v is not None: return (np.clip(v, 0, 1) * 255 + .5).astype(np.uint8)
    if beat == 'room':
        n = int(round(ct * FPS)) + 1
        fr = cv2.imread(f'{D}/rvm/{clip}/frames/{n:05d}.jpg').astype(np.float32) / 255
        a = cv2.imread(f'{D}/rvm/{clip}/masks_rvm/{n:05d}.png', 0)
        a = np.zeros((H, W), np.float32) if a is None else a.astype(np.float32) / 255
        bg = dark_grade(fr, .40, .6); person = dark_grade(fr, .95, .9, False) * np.array((1.04, 1.0, .96), np.float32)
        G = np.zeros_like(bg); ov_room(t, ct, bg, G, E, 'b', fr)
        a3 = a[..., None]; img = bg * (1 - a3) + person * a3; G *= 1 - .92 * a3
        ov_room(t, ct, img, G, E, 'f', fr)
    else:
        if clip not in _src: _src[clip] = Src(clip)
        fr = _src[clip].get(ct); g = GRADE[beat]
        dim = 1 - .55 * seg(t, E(19.5), E(20.3)) if beat == 'paths' else 1.0
        if beat == 'maths': dim = 1 - .2 * env(t, E(70.9), E(95.3) + 1, .6, .01)
        img = dark_grade(fr, g[0] * dim, g[1]); G = np.zeros_like(img)
        OV[beat](t, ct, img, G, E, 'b', fr)
    out = finish(img, G, t, .3).astype(np.float32) / 255
    t0, _ = beat_span(beat)
    if beat == 'room': out *= ease(seg(t, t0, t0 + .4))                    # from the void into the room
    if beat in CUT:
        tc = E(CUT[beat][1])
        if t >= tc:
            v = vids[CUT[beat][0]].at(t - tc)
            if v is not None: k = ease(seg(t, tc, tc + .5)); out = out * (1 - k) + v * k
    return (np.clip(out, 0, 1) * 255 + .5).astype(np.uint8)

def vids_for(beat): return {CUT[beat][0]: Vid(f'{D}/r3d/{CUT[beat][0]}.mp4')} if beat in CUT else {}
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
            _src.clear(); cv2.imwrite(f'{out}_{k}.jpg', frame_at(beat, tt, vids), [cv2.IMWRITE_JPEG_QUALITY, 85])
    else: render_range(beat, out, int(round(t0 * FPS)), int(round(t1 * FPS)))
