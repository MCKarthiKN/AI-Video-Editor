"""Render the Ep 2 three.js beats, timed to the edit (fx.T maps clip words -> timeline). usage: python3 gfx_render.py [name ...]"""
import sys, os, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fx
E = fx.T; D = fx.D
def r(x): return round(x, 2)
S_OP, S_SE, S_CR, S_EN = E('opening', 21.6), E('see', 10.4), E('test', 14.9), E('ending', 12.4)
se = lambda c: r(E('see', c) - S_SE); cr = lambda c: r(E('test', c) - S_CR); en = lambda c: r(E('ending', c) - S_EN)
JOBS = {
  'route_open': (f'route.html?mode=walk&phone=1&kf=0:0,1.3:0,7.0:1', r(E('opening', 29.45) - S_OP) + .4, S_OP),
  'route_see': (f'route.html?mode=walk&phone=0&w=900&h=1000&cards=1.0&kf=0:0,1.2:0,{se(17.56)}:1,{se(24.5)}:1,{se(24.5) + .02}:0,{se(33.6)}:0.47,{se(54.6)}:0.47,{se(66.17)}:1'
                f'&arrow={se(24.5) + .02}&len={se(42.78)}&dir={se(44.46)}&zero={se(66.17)}', r(fx.beat_span('see')[1] - S_SE) + .2, S_SE),
  'cricket': (f'cricket.html?t0={cr(20.4)}&t1={cr(22.85)}&t2={cr(25.3)}&pf={cr(30.4)}&ps={cr(31.3)}&pz={cr(34.98)},{cr(40.64)}&pd={cr(43.68)}',
              r(fx.beat_span('test')[1] - S_CR) + .2, S_CR),
  'finish': (f'finish.html?w=760&h=1000&ts=0.3&tf={en(20.14)}&tr={en(21.48)}&tx={en(27.6)}&th={en(33.0)}', r(E('ending', 37.9) - S_EN) + 1.0, S_EN),
}
json.dump({k: dict(url=v[0], dur=v[1], start=v[2]) for k, v in JOBS.items()}, open(f'{D}/r3d/jobs.json', 'w'), indent=1)
for name in (sys.argv[1:] or JOBS):
    url, dur, st = JOBS[name]; out = f'{D}/r3d/f_{name}'
    print(name, 'start', r(st), 'dur', dur, url, flush=True)
    subprocess.run(f'rm -rf {out}; NODE_PATH=/opt/node22/lib/node_modules node {D}/gfx/rec.js "http://127.0.0.1:8766/gfx/{url}" {out} 0 {dur} 25 | tail -1', shell=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '25', '-i', f'{out}/%05d.png', '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', f'{D}/r3d/{name}.mp4'])
    print('done', name, flush=True)
