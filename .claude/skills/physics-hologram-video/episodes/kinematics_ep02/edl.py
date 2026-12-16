"""Edit decision list for Kinematics Ep 2 ("5 km nadandhum engayum pogala!"). Writes edl.json: ordered pieces with clip, in, out, beat
and timeline start. Manual ranges drop retakes / false starts / stammers; long pauses inside kept ranges are tightened automatically."""
import json, os
D = os.path.dirname(os.path.abspath(__file__))
OP, G2, SE, RM, NL, BT, TP, EN = ('E02_A_0100_guess', 'E02_A_0100_guess2', '2See_', 'E02_B_0200', 'E02_B_0430',
                                  'Test_Batsmen_example', 'E02_B_0930', 'Wonder_again_END')
# (clip, beat, [(in, out), ...]) - clip seconds
PLAN = [
    (OP, 'opening', [(6.3, 40.62)]),                        # 'welcome back' take (E02_A_0000_opening is the earlier take)
    (G2, 'guess',   [(5.95, 24.1), (27.1, 36.25)]),
    (SE, 'see',     [(7.1, 77.75)]),
    (RM, 'room',    [(3.0, 52.8)]),
    (NL, 'maths',   [(0.6, 86.7), (93.15, 95.3)]),          # drop 'டிஸ்பிளேஷன்' fragment
    (BT, 'test',    [(4.95, 48.3)]),                        # false start 'இந்த கான்செப்ட்… நம்ம' cut; trailing 'நானும்' cut
    (TP, 'paths',   [(1.7, 21.95), (22.36, 47.5)]),         # 'எடிதிங் பிளஸ்' cut
    (EN, 'ending',  [(3.0, 28.08), (31.35, 37.9), (56.6, 60.45), (49.75, 53.6)]),  # 'Usain Bolt' stammer + retake cut; like-line take spliced before the sign-off
]
TIGHT = {'maths': 0.9, 'paths': 0.9, 'test': 0.9, 'room': 0.9}   # overhead / room demo: only tighten long pauses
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
