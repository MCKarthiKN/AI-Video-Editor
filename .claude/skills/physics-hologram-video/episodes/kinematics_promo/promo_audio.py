"""Teaser audio: episode voice (from the finished Ep1 / Ep2 mixes) + cinematic cues, then mux with the video.
usage: python3 promo_audio.py N   (needs out/v_dayN.mp4) -> out/PROMO_dayN_<date>.mp4"""
import sys, os, json, subprocess
import numpy as np
from scipy.io import wavfile
import promo_sfx as X
from promo_sfx import S, boom, riser, ting
from promo import plan_for, SRC, MONT_D, P, S as SD, FPS
SR = X.SR
DATE = {5: 'DEC27', 4: 'DEC28', 3: 'DEC29', 2: 'DEC30', 1: 'DEC31'}
_cache = {}
def track(key):
    if key not in _cache:
        src = f'{SD}/ep01/E01_X_final.mp4' if key == 'E1' else f'{SD}/ep02/mix.wav'
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
        _cache[key] = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
    return _cache[key]

VOICE_DB = -21.0                                  # gated speech RMS (dBFS) for every hook
def speech_db(x):
    m = x.mean(1); h = int(.05 * SR); e = np.sqrt(np.convolve(m * m, np.ones(h) / h, 'same') + 1e-12)
    g = e > e.max() * 10 ** (-30 / 20); return 10 * np.log10(np.mean(m[g] ** 2) + 1e-12)

def build(n):
    segs, dur = plan_for(n)
    tr = X.Track(dur); a = tr.add
    voice = np.zeros((int((dur + 3) * SR), 2))
    tr.opening(0.0)
    for p in segs:
        r0 = p['r0']
        if p['kind'] == 'hook':
            A = track(SRC[p['src']][2]); i0, i1 = int(p['a'] * SR), int(p['ab'] * SR); x = A[i0:i1].copy()
            fi, fo = int(.03 * SR), int(.07 * SR); x[:fi] *= np.linspace(0, 1, fi)[:, None]; x[-fo:] *= np.linspace(1, 0, fo)[:, None]
            x *= 10 ** ((VOICE_DB - speech_db(x)) / 20)            # level every hook's speech to the same RMS
            k = int(r0 * SR); voice[k:k + len(x)] += x
            # the cut into the hook: whoosh + soft low hit (bigger out of the opening)
            first = segs[1] is p
            a(S.swish(.55, 3800, 500, -.5, .5, .5), r0 - .28, -15 if first else -17)
            a(boom(1.6, 64, 32, .35), r0, -11 if first else -16)
            for t, *_ in p['kw']: a(S.shimmer(.35, 2637, n=3, rate=18, air=.4, env=np.exp(-np.linspace(0, 6, int(.35 * SR)))), r0 + t - p['a'], -31)
        elif p['kind'] == 'mont':
            m = len(p['shots'])
            a(riser(m * MONT_D, 200, 7000), r0, -15)
            for i in range(m):
                t = r0 + i * MONT_D
                a(boom(1.3, 78, 33, .26), t, -9); a(S.swish(.45, 4500, 700, (-.6, .6)[i % 2], (.6, -.6)[i % 2], .5), t - .22, -15)
                a(ting(2093 * 2 ** ((i % 3) / 12 * 4)), t + .02, -25)
            a(S.sparkle(1.2, 90), r0 + m * MONT_D - 1.2, -18)
        elif p['kind'] == 'end':
            a(S.swish(.6, 4200, 500, .5, -.5, .5), r0 - .3, -15); tr.endcard(r0, d=p['r1'] - p['r0'])
    out = tr.mix() + voice
    out = out[:int(round(dur * FPS)) * SR // FPS]
    return out, dur

def loudnorm(inp, out_wav):
    lim = inp.replace('.wav', '_lim.wav')            # peak limiter first so the linear gain can reach -14 LUFS
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', inp, '-af', 'alimiter=limit=0.5:attack=3:release=90:level=false', lim], check=True); inp = lim
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', inp, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
          f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', inp, '-af', af, '-ar', str(SR), out_wav], check=True)

if __name__ == '__main__':
    n = int(sys.argv[1]); x, dur = build(n)
    raw = f'{P}/out/a_day{n}_raw.wav'; wavfile.write(raw, SR, x.astype(np.float32))
    norm = f'{P}/out/a_day{n}.wav'; loudnorm(raw, norm)
    final = f'{P}/out/PROMO_day{n}_{DATE[n]}.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{P}/out/v_day{n}.mp4', '-i', norm, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-maxrate', '16M', '-bufsize', '32M',
                    '-profile:v', 'high', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', final], check=True)
    print('ok', final, round(dur, 2))
