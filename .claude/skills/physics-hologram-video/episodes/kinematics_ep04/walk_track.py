"""Track the walk B-roll (moving_towards_table): RVM mask centroid x per frame, smoothed -> walk_track.json.
Phases (walk-clip seconds) were read off the plot: move, stop, move back, stop."""
import numpy as np, cv2, os, json, sys
D = sys.argv[1] if len(sys.argv) > 1 else '.'
d = f'{D}/rvm/moving_towards_table/masks_rvm'; t, x = [], []
for f in sorted(os.listdir(d)):
    tt = (int(f[:5]) - 1) / 25
    if not (4.3 <= tt <= 13.5): continue
    ys, xs = np.nonzero(cv2.imread(f'{d}/{f}', 0) > 128); t.append(tt); x.append(float(xs.mean()))
x = np.convolve(np.r_[[x[0]] * 4, x, [x[-1]] * 4], np.ones(9) / 9, 'valid').tolist()
json.dump(dict(t=t, x=x, t0=4.4, t1=13.4, phases=[(5.4, 8.4), (8.4, 9.5), (9.5, 11.8), (11.8, 13.4)],
               labels=['MOVE', 'STOP', 'MOVE BACK', 'STOP']), open(f'{D}/walk_track.json', 'w'))
print(len(t), min(x), max(x))
