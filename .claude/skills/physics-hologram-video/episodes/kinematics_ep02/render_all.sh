#!/bin/bash
# Render every beat in 300-frame chunks on 4 cores, then join each beat. usage: bash render_all.sh [beat ...]
cd "$(dirname "$0")"
BEATS=${@:-opening guess see room maths test paths ending}
python3 - $BEATS > out/jobs.txt <<'PY'
import sys, fx
for b in sys.argv[1:]:
    t0, t1 = fx.beat_span(b); a, z = int(round(t0 * 25)), int(round(t1 * 25))
    tool = 'comp_pres.py' if b in ('opening', 'guess', 'see', 'ending') else 'comp_over.py'
    for s in range(a, z, 300): print(tool, b, f'out/parts/{b}_{s:06d}.mp4', f'frames:{s}-{min(z, s + 300)}')
PY
cat out/jobs.txt | xargs -P 4 -L 1 sh -c 'python3 $0 $1 $2 $3 < /dev/null && echo done $2'
for b in $BEATS; do
  ls out/parts/${b}_*.mp4 | sed 's/^/file /;s/file /file ..\/..\//' > out/parts/$b.txt
  sed -i "s#file ../../out/parts/#file #" out/parts/$b.txt
  ffmpeg -v error -y -f concat -safe 0 -i out/parts/$b.txt -c copy out/$b.mp4 && echo joined $b $(ffprobe -v error -show_entries format=duration -of csv=p=0 out/$b.mp4)
done
