"""Storyboard panels for Kinematics Ep 2 (mock composites from real plates + 3D stills). usage: python3 sb_ep02.py"""
import os, sys, json, math
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fx
from fx import W, H, CYAN, AMBER, WHITE, GREEN, M, glow, T_, card, P, arrow, dashed, dotted, finish, dark_grade, void, fireflies, floor_rings
D = fx.D; OUT = f'{D}/sb'; os.makedirs(OUT, exist_ok=True)
BLUE = (1.0, .55, .25); TEAL = (.75, 1.0, .45); RED = (.35, .45, 1.0)
def rd(p): return cv2.imread(f'{D}/{p}').astype(np.float32) / 255
def screen(img, r, x=0, y=0, amp=1.0):
    h, w = r.shape[:2]; reg = img[y:y + h, x:x + w]; img[y:y + h, x:x + w] = 1 - (1 - reg) * (1 - r * amp)
def pres(plate, shift=0, zoom=1.0, face=(960, 260)):
    """mock of the RVM cut-out on the dark stage: spotlight on the presenter, room crushed to navy"""
    im = rd(f'plates/{plate}.jpg')
    Mx = np.float32([[zoom, 0, (1 - zoom) * W / 2 + shift], [0, zoom, (1 - zoom) * H / 2]]); im = cv2.warpAffine(im, Mx, (W, H))
    fx_, fy_ = face[0] * zoom + (1 - zoom) * W / 2 + shift, face[1] * zoom + (1 - zoom) * H / 2
    k = np.exp(-(((fx.XX - fx_) / 430) ** 2 + ((fx.YY - fy_ - 260) / 620) ** 2))[..., None]
    g = dark_grade(im, .95, .8)
    return void(fx_, H * .55, 750, .5) * (1 - k) + g * k * 1.05
def holo_floor(G, cx, t=1.0): floor_rings(G, cx, 1000, t, .45, 520)
def save(n, img, G, t=1.3):
    fireflies(G, t * 3, .35); cv2.imwrite(f'{OUT}/p{n:02d}.jpg', finish(img, G, t), [cv2.IMWRITE_JPEG_QUALITY, 88])
def counter(img, G, x, y, label, val, col=CYAN, w=380):
    card(img, G, x, y, x + w, y + 128, col); T_(G, label, (x + 28, y + 36), 22, col, 'Light', 'lm', track=.22)
    T_(G, val, (x + 28, y + 88), 54, WHITE if col is CYAN else (.75, .9, 1.0), 'Bold', 'lm')

# 1 opening cutaway: the morning-walk route with the phone counter
img = rd('r3d/sb_walk/00001.png'); G = np.zeros_like(img); save(1, img, G)
# 2 phone vs physics teacher
img = pres('op'); G = np.zeros_like(img); holo_floor(G, 960)
card(img, G, 90, 300, 560, 600, CYAN); T_(G, 'MY PHONE', (325, 360), 26, CYAN, 'Light', track=.25); T_(G, '5.00 KM', (325, 450), 86, WHITE, 'Bold'); T_(G, 'DISTANCE WALKED', (325, 545), 20, CYAN, 'Light', track=.22)
card(img, G, 1360, 300, 1830, 600, AMBER); T_(G, 'PHYSICS TEACHER', (1595, 360), 26, AMBER, 'Light', track=.25); T_(G, '0 KM', (1595, 450), 86, (.8, .92, 1.0), 'Bold'); T_(G, 'YOU WENT NOWHERE', (1595, 545), 20, AMBER, 'Light', track=.22)
save(2, img, G)
# 3 guess: who is right + pause + hint
img = pres('g2'); G = np.zeros_like(img); holo_floor(G, 960)
T_(G, 'WHO IS RIGHT?', (330, 170), 64, WHITE, 'Bold'); m = M(); cv2.rectangle(m, (270, 260), (300, 360), 255, -1); cv2.rectangle(m, (330, 260), (360, 360), 255, -1)
cv2.circle(m, (315, 310), 85, 255, 3, cv2.LINE_AA); glow(G, m, CYAN, .7, .8, 6); T_(G, 'PAUSE · DECIDE', (315, 440), 24, CYAN, 'Light', track=.25)
card(img, G, 1340, 640, 1840, 860, AMBER); T_(G, 'HINT', (1590, 700), 26, AMBER, 'Light', track=.3); T_(G, 'TWO DIFFERENT', (1590, 770), 42, WHITE, 'Bold'); T_(G, 'QUESTIONS', (1590, 822), 42, WHITE, 'Bold')
save(3, img, G)
# 4 see: presenter reframed left, route + displacement arrow on the right
img = pres('se', shift=-420); G = np.zeros_like(img); holo_floor(G, 540)
r = rd('r3d/sb_disp/00001.png'); screen(img, cv2.resize(r, (846, 940)), 1040, 70)
T_(G, 'DISTANCE = EVERY STEP, TURN, DETOUR', (1463, 1030), 22, CYAN, 'Light', track=.18)
save(4, img, G)
# 5 path vs shortcut, ends at the door: 0
img = pres('se', shift=-420); G = np.zeros_like(img); holo_floor(G, 540)
r = rd('r3d/sb_disp/00002.png'); screen(img, cv2.resize(r, (846, 940)), 1040, 70)
card(img, G, 1080, 70, 1840, 270, CYAN); T_(G, 'DISTANCE = PATH', (1460, 135), 46, WHITE, 'Bold'); T_(G, 'DISPLACEMENT = SHORTCUT  →', (1460, 210), 34, AMBER, 'Medium')
save(5, img, G)
# 6 room: tape measured, 60 + 30 = 90 inches
im = rd('plates/rm_tape.jpg'); img = dark_grade(im, .55, .7); G = np.zeros_like(img)
hsv = cv2.cvtColor((im * 255).astype(np.uint8), cv2.COLOR_BGR2HSV); tape = (((hsv[..., 0] > 150) | (hsv[..., 0] < 8)) & (hsv[..., 1] > 70) & (hsv[..., 2] > 120)).astype(np.uint8) * 255
tape[:700] = 0; glow(G, cv2.dilate(tape, np.ones((3, 3), np.uint8)), CYAN, 1.0, 1.4, 7)
card(img, G, 1250, 90, 1840, 330, CYAN); T_(G, 'TABLE → SWITCH BOARD', (1545, 145), 24, CYAN, 'Light', track=.2); T_(G, '60 + 30 = 90 IN', (1545, 230), 60, WHITE, 'Bold'); T_(G, '≈ 2.3 M', (1545, 295), 26, CYAN, 'Light', track=.2)
save(6, img, G)
# 7 room walk: there and back
im = rd('plates/rm_touch.jpg'); img = dark_grade(im, .55, .7); G = np.zeros_like(img)
m = M(); cv2.line(m, (1780, 1015), (150, 1015), 255, 4, cv2.LINE_AA); glow(G, m, CYAN, 1, 1, 6)
m = M(); arrow(m, (1600, 985), (300, 985), 3, .02); glow(G, m, CYAN, .8, .8, 5, .7)
m = M(); arrow(m, (300, 1045), (1600, 1045), 3, .02); glow(G, m, CYAN, .8, .8, 5, .7)
T_(G, 'SWITCH BOARD', (170, 960), 22, CYAN, 'Light', 'lm', track=.2); T_(G, 'TABLE', (1760, 960), 22, CYAN, 'Light', 'rm', track=.2)
counter(img, G, 1300, 80, 'DISTANCE', '90 + 90 = 180 IN', CYAN, 560); counter(img, G, 1300, 235, 'DISPLACEMENT', '0 IN', AMBER, 560)
save(7, img, G)
# 8 number line: +2 -> -3, arrow 5 left, delta x = -5
im = rd('plates/nl_end.jpg'); img = dark_grade(im, .5, .65); G = np.zeros_like(img)
X = {-4: (278, 668), -3: (420, 660), -2: (612, 656), -1: (785, 652), 0: (920, 645), 1: (1058, 650), 2: (1245, 650), 3: (1430, 652), 4: (1612, 650)}
m = M()
for v, (x, y) in X.items(): cv2.line(m, (x, y - 16), (x, y + 16), 255, 3, cv2.LINE_AA)
cv2.line(m, (140, 662), (1680, 648), 255, 2, cv2.LINE_AA); glow(G, m, CYAN, .8, .8, 5, .8)
m = M(); cv2.circle(m, X[2], 34, 255, 3, cv2.LINE_AA); dashed(m, (X[2][0], 600), (X[2][0], 700)); glow(G, m, CYAN, 1, 1, 6)
m = M(); arrow(m, (X[2][0], 760), (X[-3][0], 760), 6, .05); glow(G, m, AMBER, 1, 1.2, 7)
T_(G, '5 M  ←  LEFT', (840, 805), 30, AMBER, 'Medium', track=.15)
T_(G, 'INITIAL +2 M', (X[2][0], 595), 24, CYAN, 'Light', track=.2); T_(G, 'FINAL −3 M', (X[-3][0], 580), 24, AMBER, 'Light', track=.2)
card(img, G, 1230, 120, 1850, 380, AMBER); T_(G, 'ΔX = FINAL − INITIAL', (1540, 185), 34, WHITE, 'Medium'); T_(G, '= −3 − (+2)', (1540, 250), 40, WHITE, 'Bold'); T_(G, '= −5 M', (1540, 325), 56, AMBER, 'Bold')
save(8, img, G)
# 9 cricket test (3D)
img = rd('r3d/sb_cr/00001.png'); G = np.zeros_like(img); save(9, img, G)
# 10 three paths, same displacement
im = rd('plates/tp.jpg'); img = dark_grade(im, .45, .6); G = np.zeros_like(img)
pj = json.load(open(f'{D}/paths.json')); scale = 10.0 / pj['red']['len']
for k, col, lab, at in (('black', WHITE, 'PATH 1', (300, 120)), ('blue', BLUE, 'PATH 2', (1010, 560)), ('teal', TEAL, 'PATH 3', (1180, 990))):
    q = np.array(pj[k]['pts']); m = M(); cv2.polylines(m, [q.astype(np.int32)], False, 255, 4, cv2.LINE_AA); glow(G, m, col, 1, 1.1, 6)
    d = M(); cv2.circle(d, P(q[int(len(q) * .7)]), 10, 255, -1, cv2.LINE_AA); glow(G, d, WHITE, 1, 2, 8)
    T_(G, f'{lab}  {pj[k]["len"] * scale:.0f} M', at, 30, col, 'Bold', 'lm')
q = np.array(pj['red']['pts']); m = M(); arrow(m, q[0], q[-1], 5, .06); glow(G, m, AMBER, 1, 1.3, 7)
card(img, G, 1430, 470, 1880, 650, AMBER); T_(G, 'DISPLACEMENT', (1655, 520), 24, AMBER, 'Light', track=.22); T_(G, '10 M · ALL 3', (1655, 595), 46, WHITE, 'Bold')
save(10, img, G)
# 11 two rules
im = rd('plates/tp.jpg'); img = dark_grade(im, .22, .4); G = np.zeros_like(img)
card(img, G, 260, 190, 1660, 470, CYAN); T_(G, 'RULE 1', (960, 250), 26, CYAN, 'Light', track=.35); T_(G, 'DISTANCE IS NEVER NEGATIVE', (960, 335), 60, WHITE, 'Bold'); T_(G, '−3 KM WALKED?  ×', (960, 420), 34, AMBER, 'Medium')
card(img, G, 260, 560, 1660, 880, AMBER); T_(G, 'RULE 2', (960, 620), 26, AMBER, 'Light', track=.35); T_(G, 'DISTANCE ≥ DISPLACEMENT', (960, 705), 60, WHITE, 'Bold'); T_(G, 'EQUAL ONLY ON A STRAIGHT LINE, NO TURNS', (960, 800), 30, CYAN, 'Medium')
save(11, img, G)
# 12 ending: stopwatch
img = pres('en', shift=-420); G = np.zeros_like(img); holo_floor(G, 540)
r = rd('r3d/fin_st/00002.png'); screen(img, r, 1120, 40); save(12, img, G)
# 13 ending: sprinter + HOW FAST? + happy learning
img = pres('en', shift=-420); G = np.zeros_like(img); holo_floor(G, 540)
r = rd('r3d/fin_st/00005.png'); screen(img, r, 1120, 40)
T_(G, 'NEXT · USAIN BOLT', (540, 120), 28, CYAN, 'Light', track=.3); save(13, img, G)
# 14 heading card (between sections)
img = void(960, 540, 600, .35); G = np.zeros_like(img)
m = M(); cv2.line(m, (560, 470), (1360, 470), 255, 1, cv2.LINE_AA); cv2.line(m, (560, 650), (1360, 650), 255, 1, cv2.LINE_AA); glow(G, m, CYAN, .5, .7, 4)
T_(G, 'PART 4 · SAY IT IN MATHS', (960, 430), 30, CYAN, 'Light', track=.35); T_(G, 'ΔX = CHANGE', (960, 560), 104, WHITE, 'Bold'); T_(G, 'IN POSITION', (960, 690), 30, AMBER, 'Light', track=.35)
save(14, img, G)
print('ok')
