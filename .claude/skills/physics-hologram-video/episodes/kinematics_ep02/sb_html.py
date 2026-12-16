import html
P = [
 ("0:00 – 0:22", "Opening", "இன்னிக்கு காலைல… வாக்கிங் போயிருந்தேன்… ஃபைவ் கிலோமீட்டர்", "This morning I went for a walk… my phone says 5 km",
  "You on the dark stage ('welcome back'). On the walk line, cut to a 3D hologram neighbourhood: your route glows as it loops around a park and ends back at your front door, while the hologram phone counts 0.00 → 5.00 KM.", "Low swell as the map builds; soft ticking shimmer while the counter runs."),
 ("0:22 – 0:34", "Opening", "ரொம்ப பெருமையா இருந்தது… நீ ஜீரோ கிலோமீட்டர் தான்… எங்குமே போலன்னு", "I felt proud… teacher: you went zero km, you went nowhere",
  "Back to you. Two cards appear beside you (never over your face): MY PHONE 5.00 KM (cyan) and PHYSICS TEACHER 0 KM (amber).", "Bloom when each card opens."),
 ("0:34 – 1:00", "Part 2 · Guess", "யார் இங்க கரெக்ட்?… வீடியோ பாஸ் பண்ணுங்க… ஒரு ஹிண்ட்", "Who is right? Pause the video… a hint",
  "Heading card first. 'WHO IS RIGHT?' with a pulsing pause symbol on 'pause'. On 'hint': card TWO DIFFERENT QUESTIONS.", "Short hush on 'pause'; sparkle on the hint."),
 ("1:00 – 1:40", "Part 3 · See it", "ஒவ்வொரு ஸ்டெப்பையும், டர்னையும்… ஆட் பண்ணும்… ஒரு ஆரோ", "The phone adds every step, every turn… the teacher wants one arrow",
  "You move to the left third; the 3D route plays on the right. First the path lights up (distance). Then an amber arrow from START to you stretches out as you walk.", "Swish as the arrow appears; it stretches with a rising tone."),
 ("1:40 – 2:10", "Part 3 · See it", "டிஸ்டன்ஸ் பாத், டிஸ்பிளேஸ்மென்ட் ஷார்ட்கட்… ஜீரோ மீட்டர்", "Distance = path, displacement = shortcut… zero metres",
  "Card DISTANCE = PATH / DISPLACEMENT = SHORTCUT. The arrow shrinks back to the door and pops to 0 KM with a ring.", "Falling tone as the arrow shrinks; soft 'pop' at zero."),
 ("2:10 – 2:30", "Part 3 · Room demo", "இந்த டேபிளுக்கு அந்த ஸ்விட்ச் போர்டுக்கு… டோட்டல் நைன்டி", "Table to switch board… total ninety (inches)",
  "Room darkened to the stage look. Your pink tape lights up as a glowing measuring line; card 60 + 30 = 90 IN (≈ 2.3 M).", "Tape 'zip' shimmer as it lights."),
 ("2:30 – 3:00", "Part 3 · Room demo", "நைன்டி பிளஸ் நைன்டி… ஒன் எய்ட்டி… டிஸ்பிளேஸ்மென்ட் ஜீரோ", "90 + 90 = 180… displacement zero",
  "As you walk to the switch board and back, a glowing track along the bottom fills in each direction. Counters: DISTANCE 90 + 90 = 180 IN, DISPLACEMENT 0 IN.", "Footstep-paced soft ticks; bloom on the zero."),
 ("3:00 – 4:22", "Part 4 · Say it in maths", "இனிஷியல் பொசிஷன்… பைனல்… மைனஸ் த்ரீ மைனஸ் டூ… மைனஸ் பைவ்", "Initial +2, final −3… −3 − 2 = −5",
  "Your board, darkened. Number line ticks glow (fitted to your ticks). Ring on +2 (INITIAL), coin trail to −3 (FINAL), amber arrow 5 m pointing LEFT. Card builds as you speak: ΔX = FINAL − INITIAL = −3 − (+2) = −5 M. On 'delta': big Δ = CHANGE.", "Glass tone per step of the formula; swish leftward with the arrow."),
 ("4:22 – 5:05", "Part 5 · Test it", "ஒரு பேட்ஸ்மேன்… டுவென்டி மீட்டர்… டூ ரன்ஸ்… ஜீரோ… பார்ட்டி மீட்டர்", "A batter… 20 m… two runs… zero… forty metres",
  "Your pitch drawing glows, then it turns into a 3D hologram pitch. The batter runs two runs. Counters: DISTANCE climbs 0 → 20 → 40 M; DISPLACEMENT goes 0 → 20 → 0 M, with an amber arrow that grows and shrinks.", "Running whoosh; small 'tick' at the turn; ring at the finish."),
 ("5:05 – 5:30", "Part 6 · See it again", "மூணு டிரெண்ட் பாத்… டிஸ்டன்ஸ் டிஃபரண்ட்… டிஸ்பிளேஸ்மென்ட் சேம்", "Three different paths… distances differ… displacement the same",
  "Your three drawn paths are traced exactly and light up one by one, each with a glowing dot running along it and its own distance: PATH 1 30 M, PATH 2 12 M, PATH 3 25 M. Your red displacement arrow glows amber: 10 M · ALL 3.", "A different soft tone per path; one shared chord for the arrow."),
 ("5:30 – 5:50", "Part 6 · See it again", "டிஸ்டன்ஸ் எப்பவுமே நெகட்டிவ் வராது… ஸ்ட்ரெயிட் லைன்ல போனா மட்டும்தான்", "Distance is never negative… equal only on a straight line",
  "Board dims; two rule cards: RULE 1 DISTANCE IS NEVER NEGATIVE (−3 KM WALKED? ×) and RULE 2 DISTANCE ≥ DISPLACEMENT (EQUAL ONLY ON A STRAIGHT LINE, NO TURNS).", "Bloom per rule card."),
 ("5:50 – 6:10", "Part 7 · Wonder again", "ஒரு நிமிஷம் ஆச்சா இல்ல ஒரு மணி நேரம் ஆச்சா?", "Did it take a minute or an hour?",
  "You on the left; a 3D hologram stopwatch builds on the right and races, ONE MINUTE? ONE HOUR? Then it freezes with a white ripple.", "Ticking that speeds up, then a hush on the freeze."),
 ("6:10 – 6:26 (+2 s hold)", "Part 7 · Wonder again", "உசைன் போல்ட் நிஜமாலே பாஸ்டா தான் மூவ் பண்றார்?… ஹாப்பி லேர்னிங்", "Is Usain Bolt really that fast?… happy learning",
  "A hologram sprinter crosses a finish line and breaks the tape; HOW FAST? Then HAPPY LEARNING stays up. Outro: hold 2 s, fade to black.", "Whoosh and tape snap; soft final bloom."),
 ("between sections", "Heading cards", "", "",
  "Section rule from Ep 1: hold the last frame 1 s with a glow-out, then a heading card (2–2.5 s, held at least 1.5 s), then a 0.5 s dissolve into the section. Six cards: GUESS · SEE IT · SAY IT IN MATHS · TEST IT · SEE IT AGAIN · WONDER AGAIN.", "Soft bloom and wide swish under each card."),
]
cards = []
for i, (t, sec, ta, en, vis, snd) in enumerate(P, 1):
    q = f'<div class="ta">"{html.escape(ta)}"</div><div class="en">{html.escape(en)}</div>' if ta else ''
    cards.append(f'<div class="card"><img src="p{i:02d}.jpg"><div class="meta"><div class="top"><span class="num">{i}</span><span class="time">{t}</span><span class="tag">{sec}</span></div>{q}<div class="row"><b>Visual:</b> {html.escape(vis)}</div><div class="row"><b>Sound:</b> {html.escape(snd)}</div></div></div>')
head = open('/home/user/AI-Video-Editor/.claude/skills/physics-hologram-video/templates/storyboard_final.html').read().split('</style>')[0] + '</style></head><body>'
body = ('<h1>Storyboard — Kinematics Ep 2: "5 km nadandhum engayum pogala!"</h1>'
        '<div class="sub">About 6:26 of speech plus heading cards (~7:00) · 1920×1080 · you cut out on the dark stage (Robust Video Matting; these panels are quick mock-ups) · '
        'Lemon Milk for all text · no subtitles · subtle wide sound, no music bed · 3D hologram scenes for the walk map, cricket pitch, stopwatch and sprinter</div>'
        '<div class="grid">' + ''.join(cards) + '</div></body></html>')
open('sb/storyboard.html', 'w').write(head + body)
