# resumable RVM over rvm_jobs.txt; each launch must fit the 2 h background limit (relaunch to continue)
W=$(dirname $(readlink -f $0)); S=/home/user/AI-Video-Editor/.claude/skills/physics-hologram-video/scripts
export FX_MODELS=/root/fx_models FGR_EXT=jpg
END=$(( $(date +%s) + ${BUDGET:-6800} ))
while read c f0 f1 half; do
  d=$W/rvm/$c; mkdir -p $d/frames
  [ -f $d/frames/.ok ] || { ffmpeg -nostdin -v error -y -i $W/proxy/$c.mp4 -q:v 2 $d/frames/%05d.jpg && touch $d/frames/.ok; }
  left=$(( END - $(date +%s) )); [ $left -lt 120 ] && { echo "budget used"; exit 0; }
  echo "== $c $f0 $f1 (budget ${left}s)"
  [ -n "$half" ] && export RVM_SCALE=0.5 || unset RVM_SCALE
  timeout $left python3 $S/matte_rvm.py $d $f0 $f1 45 < /dev/null 2>&1 | grep --line-buffered -E "frame [0-9]*0 |done"
done < ${JOBS:-$W/rvm_jobs.txt}
echo ALLDONE
