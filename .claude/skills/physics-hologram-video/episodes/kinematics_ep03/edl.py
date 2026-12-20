"""Edit decision list for Kinematics Ep 3 ("Usain Bolt evlo fast?"). Writes edl.json: ordered pieces with clip, in, out, beat
and timeline start. Manual ranges drop retakes / false starts / stammers; long pauses inside kept ranges are tightened automatically."""
import json, os
D = os.path.dirname(os.path.abspath(__file__))
WO, GU, SE, SX, SM, KM, UB, TE = ('Wonder', 'Guess', 'See', 'See_Example', 'Say_it_in_Maths', 'Say_it_in_Maths_Km_m_conversion',
                                  'Say_it_in_Maths_Usain_bolt_moment', 'Test_and_End')
# (clip, beat, [(in, out), ...]) - clip seconds
PLAN = [
    (WO, 'wonder',  [(4.6, 34.05), (38.43, 57.25), (58.4, 64.2), (68.7, 76.3)]),   # 'chinna calculation' retake cut; 'pause + comment' best takes
    (GU, 'guess',   [(5.1, 35.25), (36.5, 37.95)]),          # 'appo neenga wait pannunga' cut
    (SE, 'see',     [(6.4, 37.35)]),
    (SX, 'example', [(6.0, 8.9), (17.55, 65.0)]),             # false start 'oru paiyan...' cut
    (SM, 'maths',   [(4.7, 24.2), (28.25, 81.6), (85.45, 90.85)]),  # repeated 'average velocity solluvom' cut           # first 'oru value...' take cut
    (KM, 'units',   [(3.7, 40.85), (45.75, 72.75), (81.95, 87.0)]),  # repeated 'getting' + 'romba simple avlodhan' cut
    (UB, 'bolt',    [(4.7, 12.55), (15.3, 19.45), (22.39, 47.4)]),  # gap before 'aana Usain Bolt' cut; 'think about it' tail kept  # '37 point' + 'aana Usain Bolt' stammers cut
    (TE, 'test',    [(3.7, 31.2), (35.2, 41.1), (45.4, 115.75)]),  # 'varin' restart + first 'fifty hour' take cut
    (TE, 'ending',  [(116.15, 148.6)]),                     # full 'happy learning' + 1 s tail (cut before head turn)
]
TIGHT = {}
if __name__ == '__main__':
    sil = {}
    for line in open(f'{D}/silences.txt'):
        c, r, _ = line.split(' ', 2); a, b = map(float, r.split('-')); sil.setdefault(c, []).append((a, b))
    pieces, T = [], 0.0
    for clip, beat, ranges in PLAN:
        thr = TIGHT.get(beat, 0.55)
        for a, b in ranges:
            cuts = [(s0 + .15, s1 - .15) for s0, s1 in sil.get(clip, []) if s1 - s0 > thr and s0 > a + .2 and s1 < b - .2]
            cur = a
            for c0, c1 in cuts + [(b, b)]:
                if c0 - cur > 0.04:
                    pieces.append(dict(clip=clip, beat=beat, i=round(cur, 3), o=round(c0, 3), t=round(T, 3))); T += c0 - cur
                cur = c1
    json.dump(dict(pieces=pieces, duration=round(T, 3)), open(f'{D}/edl.json', 'w'), indent=1)
    by = {}
    for p in pieces: by.setdefault(p['beat'], [0, 0, p['t']]); by[p['beat']][0] += p['o'] - p['i']; by[p['beat']][1] += 1
    for k, (d, n, t0) in by.items(): print(f'{k:9s} starts {int(t0 // 60)}:{t0 % 60:04.1f}  {d:6.1f}s  {n} pieces')
    print(f'total {int(T // 60)}:{T % 60:04.1f}  ({len(pieces)} pieces)')
