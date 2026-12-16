"""Trace the three hand-drawn paths + displacement arrow on the B_0930 board (static overhead camera) -> paths.json"""
import cv2, numpy as np, json, os
from skimage.graph import route_through_array
D = os.path.dirname(os.path.abspath(__file__))
im = cv2.imread(f'{D}/plates/tp_a.png'); hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
H, S, V = [hsv[..., i].astype(int) for i in range(3)]
roi = np.zeros(H.shape, bool); roi[50:1010, 400:1600] = True
masks = {
    'black': (V < 95) & (S < 110) & roi,
    'blue': (H > 100) & (H < 130) & (S > 90) & (V > 40) & roi,
    'teal': (H > 68) & (H < 98) & (S > 55) & (V > 60) & roi,
    'red': ((H < 12) | (H > 165)) & (S > 90) & (V > 80) & roi,
}
ends = {'black': ((632, 668), (1333, 292)), 'blue': ((737, 730), (1368, 388)),
        'teal': ((690, 768), (1380, 372)), 'red': ((724, 690), (1300, 346))}
out = {}; dbg = (im * .45).astype(np.uint8)
cols = {'black': (255, 255, 255), 'blue': (255, 160, 60), 'teal': (180, 255, 80), 'red': (60, 120, 255)}
for k, m in masks.items():
    m8 = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8))
    d = cv2.distanceTransform(1 - m8, cv2.DIST_L2, 3)          # distance to ink
    cost = 1 + np.minimum(d, 40) ** 1.5 * 2.0
    (x0, y0), (x1, y1) = ends[k]
    idx, c = route_through_array(cost, (y0, x0), (y1, x1), fully_connected=True, geometric=True)
    p = np.array([(x, y) for y, x in idx], np.float32)
    # smooth + resample at 2 px
    for _ in range(60 if k == "teal" else 3): p[1:-1] = (p[:-2] + 2 * p[1:-1] + p[2:]) / 4
    seglen = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    s = np.arange(0, seglen[-1], 2.0)
    q = np.c_[np.interp(s, seglen, p[:, 0]), np.interp(s, seglen, p[:, 1])]
    out[k] = dict(pts=np.round(q, 1).tolist(), len=float(seglen[-1]))
    cv2.polylines(dbg, [q.astype(np.int32)], False, cols[k], 3, cv2.LINE_AA)
    print(k, 'length px', round(seglen[-1]), 'cost', round(c))
json.dump(out, open(f'{D}/paths.json', 'w'))
cv2.imwrite(f'{D}/chk/paths_dbg.jpg', dbg)
