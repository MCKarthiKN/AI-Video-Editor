# matte only the storyboard frames (45-frame warm-up each) while the full RVM pass is still running
S=/home/user/AI-Video-Editor/.claude/skills/physics-hologram-video/scripts; export FX_MODELS=/root/fx_models FGR_EXT=jpg
cd $(dirname $(readlink -f $0))
for c in see_2:12.0,21.0,34.0,47.0,50.2 Say_it_in_maths:9.0,13.5,25.0,49.5,58.5,104.8,115.5,136.9 Test:10.5,17.0,27.0,36.5,45.5,57.0,67.9; do
  clip=${c%%:*}; d=rvm/$clip; mkdir -p $d/frames
  [ -f $d/frames/.ok ] || { ffmpeg -nostdin -v error -y -i proxy/$clip.mp4 -q:v 2 $d/frames/%05d.jpg && touch $d/frames/.ok; }
  for t in $(echo ${c#*:} | tr ',' ' '); do n=$(python3 -c "print(round($t*25)+1)"); python3 $S/matte_rvm.py $d $n $((n+1)) 45 < /dev/null > /dev/null 2>&1; echo "$clip $t"; done
done; echo STILLSDONE
