export WHISPER_MODEL=$(ls -d /root/fx_models/hf/hub/models--mohankumars26--whisper-tamil-medium-ct2/snapshots/*)
S=/home/user/AI-Video-Editor/.claude/skills/physics-hologram-video/scripts
for b in E02_A_0100_guess E02_A_0100_guess2 2See_ E02_B_0200 E02_B_0430 Test_Batsmen_example E02_B_0930 Wonder_again_END; do
  echo "=== $b"; python3 $S/transcribe_chunks.py audio/$b.16k.wav silences.txt $b tr/$b.json
done
echo ALLDONE
