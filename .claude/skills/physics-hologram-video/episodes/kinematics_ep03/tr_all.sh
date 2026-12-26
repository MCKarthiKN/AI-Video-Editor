export WHISPER_MODEL=$(ls -d /root/fx_models/hf/hub/models--mohankumars26--whisper-tamil-medium-ct2/snapshots/*)
S=/home/user/AI-Video-Editor/.claude/skills/physics-hologram-video/scripts
cd $(dirname $(readlink -f $0))
for b in Wonder Guess See See_Example Say_it_in_Maths Say_it_in_Maths_Km_m_conversion Say_it_in_Maths_Usain_bolt_moment Test_and_End; do
  echo "=== $b"; python3 $S/transcribe_chunks.py audio/$b.16k.wav silences.txt $b tr/$b.json < /dev/null
done
echo ALLDONE
