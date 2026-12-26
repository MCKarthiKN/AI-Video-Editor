"""Robust Video Matting (ONNX) over a frame range.
usage: python3 matte_rvm.py <work_dir> <first> <last_exclusive> [warmup_frames]
reads work_dir/frames/NNNNN.jpg (1-indexed files, 0-indexed frame numbers)
writes work_dir/masks_rvm/NNNNN.png (alpha) and work_dir/fgr_rvm/NNNNN.png (foreground colour; FGR_EXT=jpg saves disk)
Resumable: frames whose mask already exists are skipped (the run restarts at the first missing frame, with warm-up).
~0.35 fps at 1080p on 4 CPU threads - split long ranges so each run fits a 2 h background slot.
"""
import sys, os, time
import numpy as np, cv2, onnxruntime as ort

D, f0, f1 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
warm = int(sys.argv[4]) if len(sys.argv) > 4 else 45
M = os.path.join(os.environ.get('FX_MODELS', os.path.expanduser('~/fx_models')), 'rvm_resnet50_fp32.onnx')
so = ort.SessionOptions(); so.intra_op_num_threads = 4
sess = ort.InferenceSession(M, so, providers=['CPUExecutionProvider'])
os.makedirs(f'{D}/masks_rvm', exist_ok=True); os.makedirs(f'{D}/fgr_rvm', exist_ok=True)
rec = [np.zeros((1, 1, 1, 1), np.float32)] * 4
EXT = os.environ.get('FGR_EXT', 'png')
SC = float(os.environ.get('RVM_SCALE', '1'))   # e.g. 0.5 for clips that only need an occlusion matte (4x faster)
while f0 < f1 and os.path.exists(f'{D}/masks_rvm/{f0 + 1:05d}.png'): f0 += 1
if f0 >= f1: print('done (nothing to do)'); sys.exit(0)
ds = np.array([0.4], np.float32)
t0 = time.time()
for n in range(max(0, f0 - warm), f1):
    bgr = cv2.imread(f'{D}/frames/{n + 1:05d}.jpg'); fh, fw = bgr.shape[:2]
    if SC != 1: bgr = cv2.resize(bgr, None, fx=SC, fy=SC, interpolation=cv2.INTER_AREA)
    src = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB).astype(np.float32).transpose(2, 0, 1)[None] / 255
    fgr, pha, *rec = sess.run(None, {'src': src, 'r1i': rec[0], 'r2i': rec[1], 'r3i': rec[2], 'r4i': rec[3], 'downsample_ratio': ds})
    if n >= f0:
        a = (pha[0, 0] * 255 + 0.5).clip(0, 255).astype(np.uint8)
        f = cv2.cvtColor((fgr[0].transpose(1, 2, 0) * 255 + 0.5).clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)
        if SC != 1: a = cv2.resize(a, (fw, fh), interpolation=cv2.INTER_LINEAR); f = cv2.resize(f, (fw, fh), interpolation=cv2.INTER_LINEAR)
        cv2.imwrite(f'{D}/masks_rvm/{n + 1:05d}.png', a)
        cv2.imwrite(f'{D}/fgr_rvm/{n + 1:05d}.{EXT}', f, [cv2.IMWRITE_JPEG_QUALITY, 95] if EXT == 'jpg' else [])
    if n % 30 == 0:
        print(f'frame {n}  {time.time() - t0:.0f}s', flush=True)
print('done', flush=True)
