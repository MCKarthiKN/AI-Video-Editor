"""Render the Ep 3 three.js beats, timed to the edit (fx.T maps clip words -> timeline). usage: python3 gfx_render.py [name ...]"""
import sys, os, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fx
E = fx.T; D = fx.D
def r(x): return round(x, 2)
def rel(beat, s0):
    S = E(beat, s0); return S, (lambda c: r(E(beat, c) - S))
P = 'w=900&h=1000'
S_WO, wo = rel('wonder', 22.6); S_SE, se = rel('see', 18.4); S_SM, sm = rel('maths', 34.6)
S_BO, bo = rel('bolt', 22.39); S_TE, te = rel('test', 13.85); S_EN, en = rel('ending', 116.2)
FZ = en(122.26); RT = 1.4
JOBS = {
  'race_wonder': (f'bolt.html?{P}&intro=0&tr={wo(23.0)}&rate=1.5&spd=1&wr={wo(32.0)}&eq={wo(42.32)}&eq2={wo(47.22)}', wo(57.25) + .3, S_WO),
  'race_see':    (f'bolt.html?{P}&intro=0&tr={se(20.21)}&rate=1&ghost=1&spd=1', se(37.35) + .3, S_SE),
  'pool':        (f'pool.html?{P}&t50={sm(43.0)}&ts={sm(42.6)}&te={sm(49.4)}&tt={sm(51.68)}&tsp={sm(63.84)}&tz={sm(70.44)}&tv={sm(76.32)}', sm(90.85) + .3, S_SM),
  'race_top':    (f'bolt.html?{P}&intro=0&tr={bo(22.6)}&rate=1&spd=1&top={bo(27.21)}&clk=1', bo(46.6) + .3, S_BO),
  'trip':        (f'trip.html?{P}&g0={te(22.8)}&g1={te(27.6)}&b0={te(28.85)}&b1={te(37.6)}&w50={te(45.44)}&x50={te(48.84)}&d240={te(65.11)}'
                  f'&bg={te(70.62)}&bb={te(85.11)}&tt={te(88.33)}&ans={te(95.23)}', te(115.75) + .3, S_TE),
  'race_end':    (f'bolt.html?{P}&intro=0&tr={r(FZ - 6.29 / RT)}&rate={RT}&spd=1&fz60={FZ}', en(142.6) + .3, S_EN),
}
if __name__ == '__main__':
    os.makedirs(f'{D}/r3d', exist_ok=True)
    json.dump({k: dict(url=v[0], dur=v[1], start=v[2]) for k, v in JOBS.items()}, open(f'{D}/r3d/jobs.json', 'w'), indent=1)
    for name in (sys.argv[1:] or JOBS):
        url, dur, st = JOBS[name]; out = f'{D}/r3d/f_{name}'
        print(name, 'start', r(st), 'dur', dur, url, flush=True)
        subprocess.run(f'rm -rf {out}; NODE_PATH=/opt/node22/lib/node_modules node {D}/gfx/rec.js "http://127.0.0.1:8766/gfx/{url}" {out} 0 {dur} 25 | tail -1', shell=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '25', '-i', f'{out}/%05d.png', '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', f'{D}/r3d/{name}.mp4'])
        subprocess.run(f'rm -rf {out}', shell=True)
        print('done', name, flush=True)
