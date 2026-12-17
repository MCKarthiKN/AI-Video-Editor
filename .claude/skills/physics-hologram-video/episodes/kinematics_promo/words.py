"""print word timings (start-end) on an episode's edited timeline. usage: python3 words.py ep01|ep02 a b"""
import sys, os, json
ep, a, b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
D = f'/tmp/claude-0/-home-user-AI-Video-Editor/3aea553a-f241-5f32-b6a7-8789b01ce93d/scratchpad/{ep}'
sys.path.insert(0, D); os.chdir(D); import fx
TR, out = {}, []
for p in fx.EDL['pieces']:
    if p['t'] + (p['o'] - p['i']) < a or p['t'] > b: continue
    fn = f"tr/{p['clip']}.json"
    if p['clip'] not in TR: TR[p['clip']] = json.load(open(fn))['segments'] if os.path.exists(fn) else []
    for s in TR[p['clip']]:
        for w in s['words']:
            if p['i'] <= w['s'] < p['o']:
                t = p['t'] + w['s'] - p['i']; e = p['t'] + min(w['e'], p['o']) - p['i']
                if a <= t <= b: out.append(f"{t:.2f}-{e:.2f}:{w['w'].strip()}")
    out.append(f"|cut@{p['t'] + p['o'] - p['i']:.2f}")
print(' '.join(out))
