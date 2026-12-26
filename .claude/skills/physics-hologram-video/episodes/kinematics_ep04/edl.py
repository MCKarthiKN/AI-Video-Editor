"""Edit decision list for Kinematics Ep 4 (position-time graphs, slope = velocity). Writes edl.json: ordered pieces with clip, in, out, beat
and timeline start. Manual ranges drop retakes / false starts / stammers; long pauses inside kept ranges are tightened automatically."""
import json, os
D = os.path.dirname(os.path.abspath(__file__))
WO, GU, SE, S2, SM, TE, WA = 'Wonder', 'Guess', 'See', 'see_2', 'Say_it_in_maths', 'Test', 'Wonder_again'
# (clip, beat, [(in, out), ...]) - clip seconds
PLAN = [
    (WO, 'wonder', [(17.7, 51.85)]),
    (GU, 'guess',  [(11.38, 24.75)]),                                   # aborted 'ingha rise' take cut
    (SE, 'see',    [(7.4, 49.0)]),
    (SE, 'walk',   [(55.7, 68.1)]),                                     # voice over the walk B-roll (move, stop, move back, stop)
    (S2, 'story',  [(9.9, 13.45), (15.55, 51.05)]),                     # 'first part' restart cut; ends on 'unga guess eppadi irundhadhu'
    (SM, 'maths',  [(6.1, 25.97), (38.5, 59.5), (62.2, 69.05), (75.6, 79.18), (80.72, 93.55), (98.2, 105.75), (108.7, 120.3), (129.95, 137.3)]),
    (TE, 'test',   [(3.9, 49.89), (55.5, 58.16), (60.45, 62.62), (65.45, 68.4)]),
    (WA, 'wagain', [(1.5, 23.9), (33.0, 35.95)]),                       # plain video, no hologram
]
TIGHT = {'walk': 99, 'wagain': 99}   # no pause tightening: walk demo + plain ending clip (avoid jump cuts)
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
