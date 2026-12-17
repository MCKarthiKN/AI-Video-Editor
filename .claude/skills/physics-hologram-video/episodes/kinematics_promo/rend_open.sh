#!/bin/bash
# render the promo opening (per countdown number) and end card frames -> mp4. usage: rend_open.sh n [mode]
cd "$(dirname "$0")/../ep02"; n=$1; U="http://127.0.0.1:8766/gfx/promo.html?w=1080&h=1920&n=$n"
for m in open end; do
  d=../promo/r/${m}_$n; rm -rf $d; dur=$([ $m = open ] && echo 5.4 || echo 3.6)
  NODE_PATH=/opt/node22/lib/node_modules node gfx/rec.js "$U&mode=$m" $d 0 $dur 25 | tail -1
  ffmpeg -v error -y -framerate 25 -i $d/%05d.png -c:v libx264 -crf 14 -pix_fmt yuv420p ../promo/r/${m}_$n.mp4 && echo ok $m $n
done
