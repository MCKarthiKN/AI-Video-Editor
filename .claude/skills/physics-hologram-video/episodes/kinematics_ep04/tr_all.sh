export WHISPER_MODEL=$(ls -d /root/fx_models/hf/hub/models--mohankumars26--whisper-tamil-medium-ct2/snapshots/*)
S=/home/user/AI-Video-Editor/.claude/skills/physics-hologram-video/scripts
cd $(dirname $(readlink -f $0))
for b in Wonder Guess See see_2 Books_Forming_slope moving_towards_table ring_sloping_doen Say_it_in_maths Test Wonder_again; do
  echo "=== $b"; python3 $S/transcribe_chunks.py audio/$b.16k.wav silences.txt $b tr/$b.json < /dev/null
done
echo ALLDONE
