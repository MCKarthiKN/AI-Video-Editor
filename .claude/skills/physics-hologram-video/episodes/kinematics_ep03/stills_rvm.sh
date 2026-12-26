# matte only the storyboard still frames (RVM warm-up 45 frames before each)
W=$(dirname $(readlink -f $0)); S=/home/user/AI-Video-Editor/.claude/skills/physics-hologram-video/scripts
export FX_MODELS=/root/fx_models FGR_EXT=jpg
while read c ts; do
  d=$W/rvm/$c; mkdir -p $d/frames
  [ -f $d/frames/.ok ] || { ffmpeg -nostdin -v error -y -i $W/proxy/$c.mp4 -q:v 2 $d/frames/%05d.jpg && touch $d/frames/.ok; }
  for t in $ts; do k=$(python3 -c "print(round($t*25))"); [ -f $d/masks_rvm/$(printf %05d $((k+1))).png ] || python3 $S/matte_rvm.py $d $k $((k+1)) 45 < /dev/null > /dev/null 2>&1; echo "$c $t"; done
done <<'L'
See 13 26
See_Example 25 48
Say_it_in_Maths 18 24 47 77
Say_it_in_Maths_Km_m_conversion 47 71
Say_it_in_Maths_Usain_bolt_moment 17.5 39
Test_and_End 8 26 97 124 147
L
echo ALLDONE
