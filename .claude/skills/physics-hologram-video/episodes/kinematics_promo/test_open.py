"""opening + end card test clip with sound. usage: python3 test_open.py n"""
import sys, subprocess, numpy as np
from scipy.io import wavfile
import promo_sfx as X
n = sys.argv[1]; D = '/tmp/claude-0/-home-user-AI-Video-Editor/3aea553a-f241-5f32-b6a7-8789b01ce93d/scratchpad/promo'
tr = X.Track(9.0); tr.opening(0); tr.endcard(5.4)
a = tr.mix()[:int(9.0 * X.SR)]; a *= .89 / np.abs(a).max()
wavfile.write(f'{D}/r/test_{n}.wav', X.SR, (a * 32767).astype(np.int16))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{D}/r/open_{n}.mp4', '-i', f'{D}/r/end_{n}.mp4', '-i', f'{D}/r/test_{n}.wav',
  '-filter_complex', '[0:v][1:v]concat=n=2:v=1:a=0[v]', '-map', '[v]', '-map', '2:a', '-af', 'loudnorm=I=-14:TP=-1.5',
  '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-shortest', '-movflags', '+faststart', f'{D}/PROMO_opening_test.mp4'], check=True)
print('ok')
