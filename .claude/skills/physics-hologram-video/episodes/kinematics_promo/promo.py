"""Countdown teasers for the Kinematics series (Dec 27-31, release Jan 1 2027) -> 1080x1920 @25.
usage: python3 promo.py N            render teaser N (days to go) -> out/PROMO_dayN.mp4 (+ audio)
       python3 promo.py N --stills r1,r2,...   write st/dN_<r>.jpg
Plan per day: chrome countdown opening (r/open_N) -> 1-2 hooks from Ep1/Ep2 (episode voice) [-> montage on day 1]
-> end card (r/end_N). Safe zones: nothing below y~1580 or under the right-hand button rail."""
import sys, os, math, subprocess
import numpy as np, cv2
P = os.path.dirname(os.path.abspath(__file__)); S = os.path.dirname(P)
sys.path.insert(0, f'{S}/ep02')
import fx                                    # Ep2 helpers: text_mask, beat_span
FPS, RW, RH, MID0, MIDH = 25, 1080, 1920, 390, 1000
HDR_Y, Q_Y, KW_Y = 170, 300, 1490
CY, AM, WH = (1.0, .85, .45), (.35, .72, 1.0), (1.0, .96, .92)          # BGR
OPEN_D, END_D, MONT_D = 5.4, 3.6, 1.5
bs = lambda b: fx.beat_span(b)[0]
# source name -> (video file, timeline offset: video_t = timeline_t - offset, audio key)
SRC = {'E1': (f'{S}/ep01/E01_X_final.mp4', 0.0, 'E1'),
       'opening': (f'{S}/ep02/out/opening.mp4', bs('opening'), 'E2'), 'maths': (f'{S}/ep02/out/maths.mp4', bs('maths'), 'E2'),
       'ending': (f'{S}/ep02/out/ending.mp4', bs('ending'), 'E2'),
       'route_v': (f'{P}/v/route_v.mp4', 15.3, 'E2'), 'cricket_v': (f'{P}/v/cricket_v.mp4', 272.27, 'E2')}
FULL = ('full',)
H = lambda src, a, b, fr, q, kw, ab=None: dict(kind='hook', src=src, a=a, b=b, ab=ab or b, fr=fr, q=q, kw=kw)
DAYS = {
 5: [H('E1', 9.50, 18.13, ('c', 1180), 'TEN MINUTES. ZERO STEPS.',
       [(9.58, '10 MINUTES', CY), (13.10, 'NOT ONE STEP', CY), (14.38, 'NOT EVEN A STRETCH', CY), (16.02, 'HOW FAR DID I GO?', AM)]),
     H('E1', 30.89, 40.65, ('c', 1000), 'WHERE AM I, REALLY?',
       [(31.02, 'THE PLANET SPINS', CY), (34.06, 'IN THOSE 10 MINUTES…', WH), (37.80, '250 KM!', AM)])],
 4: [H('E1', 69.25, 77.35, ('c', 1020), 'YOUR FRIEND ON A TRAIN',
       [(69.30, 'MOVING… OR NOT?', WH), (72.16, 'FROM YOUR SEAT', CY), (75.40, 'AT REST', CY)]),
     H('E1', 77.35, 87.61, ('c', 1000), 'SAME FRIEND · OTHER VIEW',
       [(78.22, 'FROM THE PLATFORM', CY), (82.98, 'MOVING AT 80 KM/H', AM)])],
 3: [H('route_v', 15.55, 23.11, FULL, 'I WALKED 5 KM THIS MORNING',
       [(15.57, 'THIS MORNING', CY), (19.63, 'MY PHONE SAYS…', WH), (21.11, 'MY PHONE: 5.00 KM', CY)]),
     H('opening', 25.25, 34.29, ('pan', [(25.25, 600), (29.55, 600), (30.35, 1310), (34.3, 1310)]), 'MY PHYSICS TEACHER SAYS…',
       [(26.97, 'MY PHYSICS TEACHER…', WH), (30.25, '0 KM', AM), (32.65, 'YOU WENT NOWHERE.', AM)])],
 2: [H('cricket_v', 276.73, 283.41, FULL, 'TWO RUNS · 20 M PITCH',
       [(277.77, 'RUN 1', CY), (280.22, 'RUN 2', CY), (281.83, 'TWO RUNS!', AM)]),
     H('cricket_v', 289.99, 302.69, FULL, 'HOW FAR FROM THE START?',
       [(290.05, 'BUT HIS DISPLACEMENT…', WH), (292.35, 'DISPLACEMENT: 0 M', AM), (300.43, 'DISTANCE: 40 M', CY)])],
 1: [H('maths', 254.31, 260.01, ('c', 960), 'PHYSICS, THE WAY YOU SEE IT',
       [(255.07, 'ΔX = CHANGE', CY), (258.95, '= DISPLACEMENT', AM)]),
     dict(kind='mont', q='EVERYTHING IS MOVING', shots=[
       ('E1', 29.9, ('c', 960), 'THE EARTH SPINS', CY), ('E1', 82.2, ('c', 1000), '80 KM/H', AM),
       ('route_v', 20.9, FULL, '5.00 KM', CY), ('cricket_v', 279.7, FULL, 'TWO RUNS', CY),
       ('opening', 31.0, ('c', 1310), '0 KM', AM), ('E1', 466.6, ('c', 900), '230 KM/S', AM)]),
     H('ending', 356.57, 365.30, ('fit', 200, 0, 1720, 1080), 'STARTS TOMORROW',
       [(361.48, 'ONE MINUTE…', CY), (363.28, '…OR ONE HOUR?', AM), (364.55, 'HOW FAST?', AM)], ab=364.49)],
}

def plan_for(n):
    segs, r = [dict(kind='open', r0=0.0, r1=OPEN_D)], OPEN_D
    for h in DAYS[n]:
        d = len(h['shots']) * MONT_D if h['kind'] == 'mont' else h['b'] - h['a']
        segs.append(dict(h, r0=r, r1=r + d)); r += d
    segs.append(dict(kind='end', r0=r, r1=r + END_D)); r += END_D
    return segs, r

# ---------------------------------------------------------------- drawing helpers
cl = lambda x, a=0., b=1.: min(b, max(a, x))
seg = lambda x, a, b: cl((x - a) / (b - a))
ease = lambda u: u * u * (3 - 2 * u)
def back(u, s=1.7): u -= 1; return 1 + u * u * ((s + 1) * u + s)
YY, XX = np.mgrid[0:RH, 0:RW].astype(np.float32)
BG = (np.ones((RH, RW, 3), np.float32) * np.array((.06, .028, .012), np.float32)
      + np.exp(-((XX - RW / 2) ** 2 + (YY - 880) ** 2) / (2 * 760 ** 2))[..., None] * np.array((.15, .075, .03), np.float32))
BANDF = np.clip(np.minimum(YY - MID0, MID0 + MIDH - YY) / 70, 0, 1)[..., None]       # feather of the footage band
VIG = (1 - .35 * np.clip(((XX - RW / 2) / (RW * .75)) ** 2 + ((YY - RH / 2) / (RH * .72)) ** 2, 0, 1))[..., None]
GRAIN = [np.random.default_rng(i).normal(0, .011, (RH, RW, 1)).astype(np.float32) for i in range(6)]
_tc = {}
def text(G, s, x, y, size, col, w='Bold', amp=1.0, scale=1.0, maxw=900, track=.06):
    if amp <= .003: return
    k = (s, size, w, track, maxw)
    if k not in _tc:
        m = fx.text_mask(s, size, w, track).astype(np.float32) / 255
        if m.shape[1] > maxw: m = cv2.resize(m, (maxw, max(1, int(m.shape[0] * maxw / m.shape[1]))), interpolation=cv2.INTER_AREA)
        _tc[k] = m
    m = _tc[k]
    if abs(scale - 1) > 1e-3: m = cv2.resize(m, None, fx=scale, fy=scale, interpolation=cv2.INTER_LINEAR)
    h, w_ = m.shape; x0, y0 = int(round(x - w_ / 2)), int(round(y - h / 2))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(RW, x0 + w_), min(RH, y0 + h)
    if xb <= xa or yb <= ya: return
    f = np.zeros((RH, RW), np.float32); f[ya:yb, xa:xb] = m[ya - y0:yb - y0, xa - x0:xb - x0]
    G += ((f + cv2.GaussianBlur(f, (0, 0), 6) * .55) * amp)[..., None] * np.array(col, np.float32)

def pan_cx(keys, t):
    if t <= keys[0][0]: return keys[0][1]
    for (t0, c0), (t1, c1) in zip(keys, keys[1:]):
        if t <= t1: return c0 + (c1 - c0) * ease(seg(t, t0, t1))
    return keys[-1][1]
def band(f, fr, t, z):
    """footage band (MIDH x RW) from source frame f at source-timeline t, zoom z (push-in)."""
    fh, fw = f.shape[:2]
    if fr[0] == 'full': x, y, w, h = 0, 0, fw, fh
    elif fr[0] in ('c', 'pan'):
        cx = fr[1] if fr[0] == 'c' else pan_cx(fr[1], t); w, h = RW, MIDH
        x, y = cl(cx - w / 2, 0, fw - w), 30
    else: _, x, y, w, h = fr
    cx, cy = x + w / 2, y + h / 2; w, h = w / z, h / z
    if w / h <= RW / MIDH + .02:                                    # cover
        A = np.float32([[RW / w, 0, -(cx - w / 2) * RW / w], [0, MIDH / h, -(cy - h / 2) * MIDH / h]])
        return cv2.warpAffine(f, A, (RW, MIDH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    s = RW / w; hh = h * s                                          # fit to width over a blurred backdrop
    small = cv2.resize(f[:, max(0, int(fw / 2 - fh * .54)):int(fw / 2 + fh * .54)], (270, 250), interpolation=cv2.INTER_AREA)
    bg = cv2.resize(cv2.GaussianBlur(small, (0, 0), 7), (RW, MIDH)) * .32
    A = np.float32([[s, 0, -(cx - w / 2) * s], [0, s, -(cy - h / 2) * s + (MIDH - hh) / 2]])
    im = cv2.warpAffine(f, A, (RW, MIDH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    yy = np.arange(MIDH, dtype=np.float32); y0, y1 = (MIDH - hh) / 2, (MIDH + hh) / 2
    k = np.clip(np.minimum(yy - y0, y1 - yy) / 55, 0, 1)[:, None, None]
    return bg * (1 - k) + im * k

def compose(n, segs, r, p, src):
    """one teaser frame at teaser time r inside hook/montage segment p, src = source frame (float BGR)."""
    days = f'{n} DAY{"S" if n > 1 else ""} TO GO'
    hook0 = next(q for q in segs if q['kind'] in ('hook', 'mont'))['r0']
    img = BG.copy(); G = np.zeros_like(img)
    if p['kind'] == 'hook':
        t = p['a'] + r - p['r0']; kws = [(p['r0'] + k - p['a'], s, c) for k, s, c in p['kw']]
        u = (r - p['r0']) / (p['r1'] - p['r0'])
        kick = sum(.025 * math.exp(-((r - k) / .12) ** 2) for k, *_ in kws if 0 <= r - k < .5)
        mid = band(src, p['fr'], t, 1.0 + .045 * u + kick)
    else:                                                           # montage shot
        i = min(int((r - p['r0']) / MONT_D), len(p['shots']) - 1); sh = p['shots'][i]; r_s = p['r0'] + i * MONT_D
        u = (r - r_s) / MONT_D; t = sh[1] + r - r_s
        kws = [(r_s, sh[3], sh[4])]
        mid = band(src, sh[2], t, 1.0 + .09 * ease(u) + .05 * math.exp(-u / .08))
    full = np.zeros_like(img); full[MID0:MID0 + MIDH] = mid
    img = img * (1 - BANDF) + full * BANDF
    # header + rule
    hi = ease(seg(r, hook0, hook0 + .5))
    text(G, f'KINEMATICS · {days}', RW / 2, HDR_Y, 30, CY, 'Regular', amp=.9 * hi, track=.3)
    lw = int(400 * ease(seg(r, hook0 + .1, hook0 + .8)))
    if lw > 2:
        L = np.zeros((RH, RW), np.float32); cv2.line(L, (RW // 2 - lw, HDR_Y + 42), (RW // 2 + lw, HDR_Y + 42), 1.0, 2, cv2.LINE_AA)
        G += (L + cv2.GaussianBlur(L, (0, 0), 4))[..., None] * np.array((.55, .78, 1.0), np.float32) * .6
    # question for this segment
    tq = seg(r, p['r0'] + .05, p['r0'] + .4)
    text(G, p['q'], RW / 2, Q_Y, 52, WH, amp=tq, scale=.86 + .14 * back(tq), maxw=940)
    # keyword pops (latest one wins)
    cur = [k for k in kws if k[0] <= r + 1e-6]
    if cur:
        k0, s, col = cur[-1]; nxt = [k for k in kws if k[0] > r]; end = min(nxt[0][0], p['r1']) if nxt else p['r1']
        a = seg(r, k0, k0 + .18) * (1 - seg(r, end - .12, end) if nxt else 1.0)
        sz = 84 if len(s) <= 12 else 66
        text(G, s, RW / 2, KW_Y, sz, col, amp=a, scale=max(.1, .7 + .3 * back(seg(r, k0, k0 + .32))), maxw=860)
    # cut flash at the start of every segment / montage shot
    cuts = [p['r0']] + ([p['r0'] + i * MONT_D for i in range(1, len(p['shots']))] if p['kind'] == 'mont' else [])
    fl = max((math.exp(-(r - c) / .07) for c in cuts if r >= c), default=0) * (.55 if p['kind'] == 'mont' else .4)
    g = np.clip(G, 0, 2)
    out = 1 - (1 - np.clip(img * VIG, 0, 1)) * (1 - np.clip(g, 0, 1)) + np.clip(g - 1, 0, 1) * .2
    out = out + fl * np.array((1.0, .95, .9), np.float32) + GRAIN[int(r * FPS) % len(GRAIN)]
    return (np.clip(out, 0, 1) * 255 + .5).astype(np.uint8)

# ---------------------------------------------------------------- source frame readers
class Reader:
    def __init__(self, name, t0, dur):
        path, off, _ = SRC[name]; self.fw, self.fh = (RW, MIDH) if name.endswith('_v') else (1920, 1080)
        self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{max(0, t0 - off):.3f}', '-i', path, '-t', f'{dur + .3:.3f}',
                                   '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE); self.last = None
    def next(self):
        b = self.p.stdout.read(self.fw * self.fh * 3)
        if len(b) == self.fw * self.fh * 3: self.last = np.frombuffer(b, np.uint8).reshape(self.fh, self.fw, 3).astype(np.float32) / 255
        return self.last
    def close(self): self.p.kill()
def read_at(name, t):
    r = Reader(name, t, .05); f = r.next(); r.close(); return f
def still_png(d, k): return cv2.imread(f'{P}/r/{d}/{k + 1:05d}.png')

def frames(n):
    """yield every frame of teaser n (uint8 BGR 1080x1920)."""
    segs, dur = plan_for(n)
    for p in segs:
        f0, f1 = int(round(p['r0'] * FPS)), int(round(p['r1'] * FPS))
        if p['kind'] in ('open', 'end'):
            d = f"{p['kind']}_{n}"; cnt = len(os.listdir(f'{P}/r/{d}'))
            for k in range(f1 - f0): yield still_png(d, min(k, cnt - 1))
        elif p['kind'] == 'hook':
            rd = Reader(p['src'], p['a'], p['b'] - p['a'])
            for k in range(f1 - f0): yield compose(n, segs, (f0 + k) / FPS, p, rd.next())
            rd.close()
        else:
            for i, sh in enumerate(p['shots']):
                a0, a1 = int(round((p['r0'] + i * MONT_D) * FPS)), int(round((p['r0'] + (i + 1) * MONT_D) * FPS))
                rd = Reader(sh[0], sh[1], MONT_D)
                for k in range(a1 - a0): yield compose(n, segs, (a0 + k) / FPS, p, rd.next())
                rd.close()

def frame_at(n, r):
    segs, dur = plan_for(n); p = next(q for q in segs if q['r0'] <= r < q['r1'])
    if p['kind'] in ('open', 'end'): return still_png(f"{p['kind']}_{n}", int((r - p['r0']) * FPS))
    if p['kind'] == 'hook': return compose(n, segs, r, p, read_at(p['src'], p['a'] + r - p['r0']))
    i = min(int((r - p['r0']) / MONT_D), len(p['shots']) - 1); sh = p['shots'][i]
    return compose(n, segs, r, p, read_at(sh[0], sh[1] + r - p['r0'] - i * MONT_D))

if __name__ == '__main__':
    n = int(sys.argv[1]); segs, dur = plan_for(n)
    if len(sys.argv) > 2 and sys.argv[2] == '--stills':
        for r in (float(x) for x in sys.argv[3].split(',')): cv2.imwrite(f'{P}/st/d{n}_{r:.2f}.jpg', frame_at(n, r), [cv2.IMWRITE_JPEG_QUALITY, 88])
        print('dur', round(dur, 2), [(q['kind'], round(q['r0'], 2), round(q['r1'], 2)) for q in segs]); sys.exit()
    os.makedirs(f'{P}/out', exist_ok=True); out = f'{P}/out/v_day{n}.mp4'
    wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{RW}x{RH}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-crf', '15', '-preset', 'medium', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    k = 0
    for fr in frames(n): wr.stdin.write(fr.tobytes()); k += 1
    wr.stdin.close(); wr.wait(); print('video', out, k, 'frames', round(dur, 2), 's')
