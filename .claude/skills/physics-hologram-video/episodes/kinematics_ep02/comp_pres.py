"""Ep 2 presenter beats (opening, guess, see, ending): RVM cut-out on the dark stage + holograms + 3D panels/cutaways.
usage: python3 comp_pres.py <beat> <out.mp4> [stills t1,t2,... | frames:a-b]"""
import sys, math, os
import numpy as np, cv2
from fx import *

CLIP = {'opening': 'E02_A_0100_guess', 'guess': 'E02_A_0100_guess2', 'see': '2See_', 'ending': 'Wonder_again_END'}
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

# ------------------------------------------------------------------ overlays
def ov_opening(t, img, G, face, E, L):
    if L == 'f': return
    floor_rings(G, face[0], 1035, t, .5 * seg(t, .6, 1.6)); fireflies(G, t, .45 * seg(t, .8, 2))
    a = env(t, E(8.1), E(16.9), .6, .6)                                    # title (right)
    if a > 0:
        u = seg(t, E(8.1), E(9.1)); s = 'KINEMATICS'; k = max(1, int(len(s) * eout(u)))
        T_(G, s[:k], (1560, 430), 58, WHITE, 'Bold', amp=a, track=.22)
        m = M(); cv2.line(m, (int(1560 - 300 * eout(u)), 485), (int(1560 + 300 * eout(u)), 485), 255, 2, cv2.LINE_AA); glow(G, m, CYAN, .9, .8, 4, a)
        T_(G, 'EPISODE 2', (1560, 525), 30, AMBER, 'Regular', amp=a * seg(t, E(8.9), E(9.4)), track=.2)
        T_(G, 'DISTANCE & DISPLACEMENT', (1560, 575), 24, CYAN, 'Light', amp=a * seg(t, E(9.3), E(9.9)), track=.16)
    r = env(t, E(9.85), E(16.9), .5, .6)                                  # recap (left)
    if r > 0:
        x0, x1 = 70, 520; card(img, G, x0, 330, x1, 650, CYAN, r, seg(t, E(9.85), E(10.3))); cx = (x0 + x1) / 2
        T_(G, 'LAST EPISODE', (cx, 385), 22, CYAN, 'Light', amp=r, track=.3)
        pop_text(G, 'MOTION', (cx - 95, 465), 40, WHITE, t, E(11.19), 'Bold', amp=r); pop_text(G, 'REST', (cx + 120, 465), 40, WHITE, t, E(11.99), 'Bold', amp=r)
        T_(G, '·', (cx + 40, 465), 40, CYAN, amp=r * seg(t, E(11.99), E(12.3)))
        pop_text(G, 'BOTH DEPEND ON', (cx, 545), 24, AMBER, t, E(13.35), 'Medium', amp=r)
        pop_text(G, 'WHO IS WATCHING', (cx, 590), 30, AMBER, t, E(13.6), 'Bold', amp=r)
    q = env(t, E(18.9), E(21.5), .4, .4)                                  # a question
    if q > 0:
        u = seg(t, E(18.9), E(19.4)); T_(G, '?', (1560, 470), 170, AMBER, 'Bold', amp=q, scale=max(.05, back(u)), halo=.8, sblur=8)
        T_(G, 'A QUESTION', (1560, 640), 30, WHITE, 'Medium', amp=q * seg(t, E(19.2), E(19.6)), track=.25)
    ph = env(t, E(29.4), E(40.62) + 1, .5, .01)                          # phone vs teacher
    if ph > 0:
        b = seg(t, E(29.4), E(29.9)); bump = 1 + .08 * pulse(t, [E(27.41) + 0, E(29.9)])
        stat_card(img, G, 70, 300, 530, 'MY PHONE', '5.00 KM', ('DISTANCE WALKED', 1), CYAN, ph, b, vscale=bump)
    tc = env(t, E(33.1), E(40.62) + 1, .5, .01)
    if tc > 0:
        b = seg(t, E(33.1), E(33.6)); z = seg(t, E(36.55), E(36.95))
        stat_card(img, G, 1390, 300, 1850, 'PHYSICS TEACHER', '', ('YOU WENT NOWHERE', seg(t, E(38.95), E(39.4))), AMBER, tc, b)
        if z > 0: T_(G, '0 KM', (1620, 450), 86, (.8, .92, 1.0), 'Bold', amp=tc * min(1, z * 3), scale=max(.05, back(z)))
        else: T_(G, '?', (1620, 450), 70, AMBER, 'Bold', amp=tc * .6)

def ov_guess(t, img, G, face, E, L):
    if L == 'f': return
    floor_rings(G, face[0], 1035, t, .45); fireflies(G, t, .4)
    a = env(t, E(6.1), E(17.6), .4, .5)
    pop_text(G, 'WHO IS RIGHT?', (290, 150), 52, WHITE, t, E(6.14), 'Bold', amp=a)
    c = env(t, E(7.9), E(11.6), .4, .5)
    if c > 0:
        for (x0, x1, lab, val, col, tp) in ((70, 450, 'MY PHONE', '5 KM', CYAN, E(8.10)), (1470, 1850, 'PHYSICS TEACHER', '0 KM', AMBER, E(9.52))):
            u = seg(t, tp, tp + .4)
            if u <= 0: continue
            card(img, G, x0, 470, x1, 650, col, c, u); bump = 1 + .1 * pulse(t, [tp + .4])
            T_(G, lab, ((x0 + x1) / 2, 515), 22, col, 'Light', amp=c, track=.25)
            T_(G, val, ((x0 + x1) / 2, 590), 58, WHITE if col is CYAN else (.8, .92, 1.0), 'Bold', amp=c, scale=bump)
    p = env(t, E(12.07), E(17.6), .4, .5)
    if p > 0:
        u = back(seg(t, E(12.07), E(12.5))); m = M()
        cv2.rectangle(m, P((315 - 45 * u, 310 - 50 * u)), P((315 - 15 * u, 310 + 50 * u)), 255, -1); cv2.rectangle(m, P((315 + 15 * u, 310 - 50 * u)), P((315 + 45 * u, 310 + 50 * u)), 255, -1)
        cv2.circle(m, (315, 310), int(85 * u), 255, 3, cv2.LINE_AA); glow(G, m, CYAN, .7, .8, 6, p)
        T_(G, 'PAUSE · DECIDE', (315, 440), 24, CYAN, 'Light', amp=p * seg(t, E(13.25), E(13.7)), track=.25)
    h = env(t, E(19.4), E(24.17) + .4, .5, .4)
    if h > 0:
        card(img, G, 1340, 640, 1840, 860, AMBER, h, seg(t, E(19.4), E(19.9)))
        T_(G, 'HINT', (1590, 700), 26, AMBER, 'Light', amp=h, track=.3)
        pop_text(G, 'TWO DIFFERENT', (1590, 770), 42, WHITE, t, E(20.09), 'Bold', amp=h); pop_text(G, 'QUESTIONS', (1590, 822), 42, WHITE, t, E(22.21), 'Bold', amp=h)
    w = env(t, E(27.3), E(36.25) + 1, .5, .01)
    if w > 0:
        card(img, G, 1340, 340, 1850, 620, CYAN, w, seg(t, E(27.3), E(27.8)))
        T_(G, 'WHICH QUESTION', (1595, 410), 38, WHITE, 'Bold', amp=w); T_(G, 'IS EACH ONE ANSWERING?', (1595, 465), 28, WHITE, 'Medium', amp=w * seg(t, E(28.5), E(29.0)))
        pop_text(G, "LET'S SEE", (1595, 560), 40, AMBER, t, E(33.74), 'Bold', amp=w)

def ov_see(t, img, G, face, E, vids, L):
    if L == 'b':
        floor_rings(G, face[0], 1035, t, .45); fireflies(G, t, .35)
        t0 = E(10.4); pa = seg(t, t0 - .2, t0 + .5)                      # route panel (right)
        if pa > 0:
            v = vids['route_see'].at(t - t0)
            if v is not None: screen_in(img, v, 1000, 40, pa)
        return
    a = env(t, E(11.0), E(21.0), .4, .5)                                   # every step / turn / detour
    if a > 0:
        card(img, G, 60, 880, 940, 1030, CYAN, a, seg(t, E(11.0), E(11.4)))
        for k, (s, tp) in enumerate((('EVERY STEP', E(11.22)), ('EVERY TURN', E(13.00)), ('EVERY DETOUR', E(14.36)))):
            pop_text(G, s, (200 + k * 300, 930), 28, WHITE, t, tp, 'Bold', amp=a)
        pop_text(G, '= DISTANCE', (500, 995), 40, CYAN, t, E(19.54), 'Bold', amp=a)
    q = env(t, E(21.24), E(34.2), .4, .5)
    if q > 0:
        card(img, G, 60, 880, 940, 1030, AMBER, q, seg(t, E(21.24), E(21.7)))
        T_(G, "THE TEACHER'S QUESTION", (500, 928), 24, AMBER, 'Light', amp=q, track=.22)
        pop_text(G, 'START → END: HOW FAR, WHICH WAY?', (500, 990), 32, WHITE, t, E(26.04), 'Bold', amp=q)
    d = env(t, E(36.9), E(54.4), .4, .5)
    if d > 0:
        card(img, G, 60, 880, 940, 1030, AMBER, d, seg(t, E(36.9), E(37.3)))
        pop_text(G, 'ONE ARROW · START TO END', (500, 928), 26, AMBER, t, E(39.28), 'Medium', amp=d * (1 - seg(t, E(49.3), E(49.6))))
        l2 = d * (1 - seg(t, E(47.1), E(47.4)))
        pop_text(G, 'LENGTH', (360, 990), 36, WHITE, t, E(42.78), 'Bold', amp=l2)
        pop_text(G, '+ DIRECTION', (630, 990), 36, WHITE, t, E(44.46), 'Bold', amp=l2)
        pop_text(G, '= DISPLACEMENT', (500, 990), 40, AMBER, t, E(47.4), 'Bold', amp=d * (1 - seg(t, E(49.3), E(49.6))))
        u = seg(t, E(49.5), E(49.9))
        if u > 0:
            T_(G, 'DISTANCE = PATH', (500, 930), 34, WHITE, 'Bold', amp=d * min(1, 3 * u))
            pop_text(G, 'DISPLACEMENT = SHORTCUT', (500, 990), 34, AMBER, t, E(51.9), 'Bold', amp=d)
    k = env(t, E(68.3), E(77.75) + 1, .4, .01)
    if k > 0:
        card(img, G, 60, 830, 940, 1050, GREEN, k, seg(t, E(68.3), E(68.7)))
        for row, (lab, ans, tp) in enumerate((('PHYSICS TEACHER', 'DISPLACEMENT', E(69.5)), ('MY PHONE', 'DISTANCE', E(72.7)))):
            u = seg(t, tp, tp + .35)
            if u <= 0: continue
            y = 880 + row * 62; m = M(); tick(m, (130, y), 44 * back(u)); glow(G, m, GREEN, 1, 1.2, 6, k)
            T_(G, lab, (185, y), 30, WHITE, 'Bold', 'lm', amp=k * min(1, 3 * u)); T_(G, ans, (900, y), 30, AMBER if row == 0 else CYAN, 'Medium', 'rm', amp=k * min(1, 3 * u))
        T_(G, 'BOTH RIGHT · DIFFERENT QUESTIONS', (500, 1010), 22, GREEN, 'Light', amp=k * seg(t, E(74.0), E(74.5)), track=.18)

def ov_ending(t, img, G, face, E, vids, ct, L):
    if L == 'f':
        n = env(t, E(27.3), E(37.9) - .05, .4, .6)
        if n > 0: lower_third(img, G, 'NEXT EPISODE', 'USAIN BOLT', AMBER, n, seg(t, E(27.3), E(27.7)), 60, 900, 880)
        return
    floor_rings(G, face[0], 1035, t, .45); fireflies(G, t, .4)
    a = env(t, E(5.1), E(12.3), .4, .4)
    if a > 0:
        for k, (s, tp) in enumerate((('HOW FAR?', E(5.24)), ('WHERE DID IT END?', E(6.24)))):
            u = seg(t, tp, tp + .4)
            if u <= 0: continue
            y = 380 + k * 110; m = M(); rrect(m, 1300, y - 42, 1880, y + 42, 42, 3); glow(G, m, CYAN, .9, .8, 5, a * min(1, 3 * u))
            T_(G, s, (1565, y), 36, WHITE, 'Bold', amp=a * min(1, 3 * u), scale=max(.05, back(u)))
            uu = seg(t, E(8.26), E(8.6))
            if uu > 0: m = M(); tick(m, (1832, y), 40 * back(uu), 6); glow(G, m, GREEN, 1, 1, 5, a)
        pop_text(G, 'BUT SOMETHING IS MISSING…', (1590, 640), 28, AMBER, t, E(10.34), 'Medium', amp=a)
    t0 = E(12.4); pa = env(t, t0 - .2, E(37.9) - .05, .6, .7)            # stopwatch + sprinter panel (right)
    if pa > 0:
        v = vids['finish'].at(t - t0)
        if v is not None: screen_in(img, v, 1120, 40, pa)
    if 56.0 < ct < 61:                                                    # like
        pop_text(G, 'LIKED IT?', (1500, 470), 44, WHITE, t, E(59.02), 'Bold')
        u = seg(t, E(59.78), E(60.2))
        if u > 0:
            m = M(); rrect(m, 1330, 520, 1670, 610, 45, 3); glow(G, m, AMBER, 1, 1, 6, min(1, 3 * u))
            T_(G, 'HIT LIKE', (1500, 565), 40, AMBER, 'Bold', amp=min(1, 3 * u), scale=max(.05, back(u)))
    if 49.0 < ct < 54:                                                    # sign-off
        pop_text(G, 'SEE YOU IN', (300, 420), 30, CYAN, t, E(49.84), 'Light', track=.2)
        pop_text(G, 'THE NEXT EPISODE', (300, 470), 34, WHITE, t, E(50.12), 'Medium')
        h = eout(seg(t, E(53.0), E(53.0) + .7))
        if h > 0:
            T_(G, 'HAPPY', (300, 580), 60, WHITE, 'Bold', amp=h, track=.12); T_(G, 'LEARNING', (300, 655), 60, AMBER, 'Bold', amp=h, track=.12)

OV = {'opening': ov_opening, 'guess': ov_guess}
CUT = {'opening': [('route_open', 'opening', 21.6, 29.45)]}             # full-frame cutaways (name, beat, clip a, clip b)
SHIFT = {'see': (9.5, 10.4, -420), 'ending': (11.9, 12.8, -420)}        # presenter moves left for the panel (clip s)

def frame_at(beat, t, vids):
    clip = CLIP[beat]; p, ct = clip_at(beat, t); E = lambda c: T(beat, c)
    fr, a, fg = load(clip, ct); fa = face_of(a)
    z, piece = cam_for(beat, t)
    sx = 0.0
    if beat in SHIFT and not (beat == 'ending' and ct > 40):
        s0, s1, dx = SHIFT[beat]; sx = dx * ease(seg(ct, s0, s1))
    bg, person, az, face, A = stage(fr, a, fg, z, fa[0], fa[1], sx)
    def ov(L, img, G):
        if beat == 'see': ov_see(t, img, G, face, E, vids, L)
        elif beat == 'ending': ov_ending(t, img, G, face, E, vids, ct, L)
        else: OV[beat](t, img, G, face, E, L)
    G = np.zeros_like(bg); ov('b', bg, G)                          # holograms behind the presenter
    a3 = az[..., None]; img = bg * (1 - a3) + person * a3; G *= 1 - .92 * a3
    ov('f', img, G)                                                 # lower thirds in front
    if beat == 'opening' and t < 1.2: img = lights_out(img, fr, A, az, seg(t, .1, 1.1))
    out = finish(img, G, t).astype(np.float32) / 255
    for name, b, c0, c1 in CUT.get(beat, []):
        a0, a1 = T(b, c0), T(b, c1)
        if a0 - .01 <= t <= a1 + .01:
            v = vids[name].at(t - a0)
            if v is None: continue
            k = ease(seg(t, a0, a0 + .5)) * (1 - ease(seg(t, a1 - .5, a1)))
            out = out * (1 - k) + v * k
    return (np.clip(out, 0, 1) * 255 + .5).astype(np.uint8)

VIDS = {'opening': ['route_open'], 'see': ['route_see'], 'ending': ['finish']}
def vids_for(beat): return {n: Vid(f'{D}/r3d/{n}.mp4') for n in VIDS.get(beat, [])}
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
            cv2.imwrite(f'{out}_{k}.jpg', frame_at(beat, tt, vids), [cv2.IMWRITE_JPEG_QUALITY, 85])
    else: render_range(beat, out, int(round(t0 * FPS)), int(round(t1 * FPS)))
