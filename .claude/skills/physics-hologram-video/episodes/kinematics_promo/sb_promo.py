"""Storyboard for the five countdown teasers (Dec 27-31): opening numeral, two hook panels, end card per day."""
import sys, os
import numpy as np, cv2
sys.path.insert(0, '/tmp/claude-0/-home-user-AI-Video-Editor/3aea553a-f241-5f32-b6a7-8789b01ce93d/scratchpad/ep02')
import fx
P = os.path.dirname(os.path.abspath(__file__)); S = os.path.dirname(P)
E1 = f'{S}/ep01/E01_X_final.mp4'
def e2(beat): return f'{S}/ep02/out/{beat}.mp4', fx.beat_span(beat)[0]
RW, RH, MID0, MIDH = 1080, 1920, 390, 1000          # safe zones: platform UI top ~150 px, captions bottom ~340 px, right rail
HDR_Y, Q_Y, KW_Y = 170, 300, 1490
CY, AM, WH = (1.0, .85, .45), (.35, .72, 1.0), (1.0, .96, .92)

def grab(path, t):
    c = cv2.VideoCapture(path); c.set(cv2.CAP_PROP_POS_FRAMES, int(round(t * 25))); ok, f = c.read(); return f.astype(np.float32) / 255
def text(G, s, cx, cy, size, col, w='Bold', track=.08, amp=1.0, maxw=RW - 80):
    m = fx.text_mask(s, size, w, track).astype(np.float32) / 255; h, ww = m.shape
    sc = min(1.0, maxw / ww)
    if sc < 1: m = cv2.resize(m, None, fx=sc, fy=sc); h, ww = m.shape
    x0, y0 = int(cx - ww / 2), int(cy - h / 2); L = np.zeros(G.shape[:2], np.float32); L[y0:y0 + h, x0:x0 + ww] = m
    G += (L + cv2.GaussianBlur(L, (0, 0), 5) * .6)[..., None] * np.array(col, np.float32) * amp
def frame_band(f, fr):
    """fr = ('c', cx): native 1:1 crop 1080x1000; ('fit', x, y, w, h): region scaled to band width over a blurred backdrop."""
    if fr[0] == 'c':
        x0 = int(min(1920 - RW, max(0, fr[1] - RW / 2))); return f[30:30 + MIDH, x0:x0 + RW].copy()
    _, x, y, w, h = fr; hh = int(round(h * RW / w)); im = cv2.resize(f[y:y + h, x:x + w], (RW, hh), interpolation=cv2.INTER_AREA)
    bg = cv2.GaussianBlur(cv2.resize(f[:, 420:1500], (RW, MIDH)), (0, 0), 28) * .35
    y0 = (MIDH - hh) // 2; k = np.ones(hh, np.float32); e = min(60, hh // 6)
    k[:e] = np.linspace(0, 1, e); k[-e:] = np.linspace(1, 0, e); k = k[:, None, None]
    bg[y0:y0 + hh] = bg[y0:y0 + hh] * (1 - k) + im * k; return bg
def panel(src, t, fr, q, kw, kcol=CY, day=''):
    f = grab(src, t)
    img = np.zeros((RH, RW, 3), np.float32) + np.array((.07, .03, .015), np.float32)
    img[MID0:MID0 + MIDH] = frame_band(f, fr)
    for y in (MID0, MID0 + MIDH):                     # soft band edges
        k = np.exp(-((np.arange(RH) - y) / 30.) ** 2)[:, None, None]; img = img * (1 - .5 * k)
    G = np.zeros_like(img)
    text(G, f'KINEMATICS · {day}', RW / 2, HDR_Y, 30, CY, 'Regular', .3, .9)
    cv2.line(G, (140, HDR_Y + 42), (940, HDR_Y + 42), (.6, .5, .25), 2, cv2.LINE_AA)
    text(G, q, RW / 2, Q_Y, 50, WH, 'Bold', .06, maxw=940)
    text(G, kw, RW / 2, KW_Y, 64, kcol, 'Bold', .06, maxw=820)
    out = 1 - (1 - np.clip(img, 0, 1)) * (1 - np.clip(G, 0, 1))
    return (out * 255).astype(np.uint8)
def still(p): return cv2.imread(p)

T2 = lambda b, c: fx.T(b, c)
op, opt0 = e2('opening'); te, tet0 = e2('test'); ma, mat0 = e2('maths'); en, ent0 = e2('ending')
DAYS = [
 (5, 'DEC 27', [(E1, 14.0, ('c', 1180), 'TEN MINUTES. ZERO STEPS.', 'HOW FAR DID I GO?', AM), (E1, 39.3, ('c', 1000), 'WHERE AM I, REALLY?', '250 KM!', AM)]),
 (4, 'DEC 28', [(E1, 74.0, ('c', 1020), 'YOUR FRIEND ON A TRAIN', 'AT REST?', CY), (E1, 84.0, ('c', 1000), 'SAME FRIEND · OTHER VIEW', 'MOVING AT 80 KM/H', AM)]),
 (3, 'DEC 29', [(op, 20.5, ('fit', 0, 0, 1640, 1080), 'I WALKED 5 KM THIS MORNING', 'MY PHONE: 5.00 KM', CY), (op, 32.0, ('fit', 40, 0, 1840, 1080), 'MY PHYSICS TEACHER SAYS…', '0 KM. YOU WENT NOWHERE.', AM)]),
 (2, 'DEC 30', [(te, T2('test', 23.0) - tet0, ('fit', 60, 80, 1720, 900), 'TWO RUNS · 20 M PITCH', 'DISTANCE: 40 M', CY), (te, T2('test', 41.0) - tet0, ('c', 540), 'HOW FAR FROM THE START?', 'DISPLACEMENT: 0 M', AM)]),
 (1, 'DEC 31', [(ma, T2('maths', 84.0) - mat0, ('c', 960), 'PHYSICS, THE WAY YOU SEE IT', 'ΔX = CHANGE', CY), (en, 20.0, ('fit', 160, 0, 1600, 1080), 'STARTS TOMORROW', 'HOW FAST?', AM)]),
]
rows = []
for n, date, hooks in DAYS:
    ims = [still(f'{P}/st/' + f'n{n}/00001.png')]
    for src, t, fr, q, kw, kc in hooks: ims.append(panel(src, t, fr, q, kw, kc, f'{n} DAY{"S" if n > 1 else ""} TO GO'))
    ims.append(still(f'{P}/st/e{n}/00001.png'))
    sm = [cv2.resize(i, (270, 480), interpolation=cv2.INTER_AREA) for i in ims]
    lab = np.zeros((44, 1080, 3), np.uint8); cv2.putText(lab, f'{date}  ·  {n} DAY{"S" if n > 1 else ""} TO GO', (12, 31), cv2.FONT_HERSHEY_DUPLEX, .9, (255, 230, 160), 2, cv2.LINE_AA)
    rows.append(np.vstack([lab, np.hstack(sm)]))
    cv2.imwrite(f'{P}/st/day{n}_hook.jpg', ims[1], [cv2.IMWRITE_JPEG_QUALITY, 85])
cv2.imwrite(f'{P}/PROMO_storyboard.jpg', np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88]); print('ok')
