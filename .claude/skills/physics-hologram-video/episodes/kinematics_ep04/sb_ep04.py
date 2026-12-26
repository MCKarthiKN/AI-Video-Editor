"""Ep 4 storyboard: real composite stills (comp_ep04.frame_at) + Tamil line, meaning, visual, sound -> sb/storyboard.html -> sb/E04_storyboard_<n>.jpg"""
import html, os, subprocess, sys
import numpy as np, cv2
from PIL import Image
import comp_ep04 as C
from fx import *

os.makedirs(f'{D}/sb', exist_ok=True)
SECOF = {'wonder': 0, 'guess': 1, 'see': 2, 'walk': 2, 'story': 2, 'maths': 3, 'test': 4, 'wagain': 5}
def final_t(beat, ct): return T(beat, ct) + 3.0 * SECOF[beat]
def mmss(s): return f'{int(s // 60)}:{int(s % 60):02d}'
P = [
 ('wonder', 21.0, "லாஸ்ட் வீடியோல… உசைன் போல்ட் 10.44 ஆவரேஜ்… முழு கதை சொல்லாது", "Last video: Bolt's 10.44 average doesn't tell the whole story",
  "Lights go out around you. Recap card on the left: LAST EPISODE · USAIN BOLT · AVERAGE 10.44 M/S · NOT THE WHOLE STORY.", "Low swell as the room goes dark; a glass tone per line."),
 ('wonder', 33.0, "இந்த லைன் ஒருத்தரோட சண்டே மார்னிங்… ஒரு words கூட use பண்ணல", "This line is someone's Sunday morning, without a single word",
  "You slide left; a panel opens: KINEMATICS · EPISODE 4 · SUNDAY MORNING. The mystery line draws itself (rise, flat, sudden drop). Chip: NO WORDS · NO PICTURES.", "Rising shimmer while the line draws."),
 ('wonder', 50.5, "அவர் எங்க போனாரு… எப்ப வீட்டுக்கு வந்தாரு… சொல்ல முடியும்", "By the end you'll tell where he went and when he came home",
  "Rings on the line: WHERE DID HE GO? and WHEN DID HE COME HOME? Lower third: ONE LINE · THE WHOLE STORY.", "A tone per question."),
 ('guess', 18.5, "பிளாட்டா இருக்க லைனுக்கு என்ன அர்த்தம்… டக்குனு கீழ இறங்கினா?", "What does a flat line mean? A sudden drop?",
  "Heading card first. The same line; the flat part glows amber with FLAT = ?, then the drop with SUDDEN DROP = ?. Lower third: PAUSE · WRITE IT DOWN · CHECK IT AT THE END.", "Tone on each part; falling swish on the drop."),
 ('see', 15.0, "கீழ டைம் ஓடுது… சைடுல பொசிஷன்… வீட்லருந்து எவ்வளவு தூரம்", "Time along the bottom, position up the side: distance from home",
  "Heading card first. Panel: POSITION-TIME GRAPH; the time axis and position axis draw in as you name them; DISTANCE FROM HOME.", "Two soft swishes."),
 ('see', 24.5, "ஒரு ஒரு நிமிஷம்… ஒரு டாட் வச்சு", "Every minute, I put a dot",
  "Dots appear one by one: ONE DOT · EVERY MINUTE.", "A tiny glass tone per dot."),
 ('see', 38.0, "டாட் எல்லாத்தையும் ஜாய்ன் பண்ணா ஒரு லைன்… முழு கதையும் சொல்லும்", "Join the dots and you get a line that tells the whole walk",
  "The dots join into the line: JOIN THE DOTS, then THE WHOLE WALK. Lower third: A GRAPH · A STORY IN ONE PICTURE.", "Shimmer while the line joins; bloom after."),
 ('walk', 61.0, "அந்த ஆளா நானே… மூவ் பண்றேன்… ஸ்டாப்… திருப்பி மூவ் பண்றேன்", "I'm the person: I move, stop, and move again",
  "Your walk clip in a glowing frame on the left (room dimmed, you bright); a dot follows you along a POSITION ruler, and MY WALK · LIVE draws your real position-time graph on the right: MOVE, STOP, MOVE BACK, STOP. Your voice plays over the walk, timed so each word lands on the matching move.", "Soft footsteps while you walk; a tone when you stop."),
 ('story', 21.0, "ஃபர்ஸ்ட் பார்ட் லைன் ஸ்டெடியா மேல போகுது… வீட்டை விட்டு வெளிய", "Part 1 rises steadily: leaving home",
  "Sunday graph; part 1 lights amber: 1 · RISING · LEAVING HOME.", "Glass tone."),
 ('story', 34.0, "செகண்ட் பார்ட் பிளாட்… கடைக்குள்ள", "Part 2 flat: inside a shop",
  "Part 2 lights: 2 · FLAT · INSIDE A SHOP, with an arrow: POSITION SAME.", "Glass tone."),
 ('story', 47.0, "ஸ்டீப்பா கீழ இறங்குது… ஐஸ்கிரீம் உருகுறதுக்குள்ள", "Steep drop: rushing home before the ice cream melts",
  "Part 3 lights: 3 · STEEP DROP · RUSHING HOME · ICE CREAM! Lower third: YOUR GUESS · HOW CLOSE WERE YOU?", "Falling swish, sparkle on ice cream."),
 ('maths', 13.5, "ஸ்டீப்னா ஃபாஸ்ட்… இந்த ஸ்டீப்னஸ்க்கு ஒரு நம்பர்", "Steep means fast, but steepness needs a number",
  "Heading card first. Panel: YOUR TEACHER SAYS · STEEP = FAST · BUT HOW STEEP? · STEEPNESS → A NUMBER.", "Two glass tones."),
 ('maths', 49.5, "போர் மீட்டர் அக்ராஸ்… டூ மீட்டர் மேல… டூ டிவைட் போர் 0.5", "4 m across, 2 m up: 2 ÷ 4 = 0.5",
  "A road ramp draws in with a dashed triangle: 4 M ACROSS, 2 M UP; then UP ÷ ACROSS and 2 ÷ 4 = 0.5. A steeper road follows: STEEPER ROAD → BIGGER NUMBER.", "Tone per measurement; bloom on 0.5."),
 ('maths', 64.0, "என் டேபிள் செட்டப்… ரெண்டு புக்கு மேல ஒரு புக்கு", "My table: one book leaning on two",
  "Cut to your ring clip (the setup, the ring sliding down the book) under your voice. Lower third: MY TABLE · ONE BOOK LEANING ON TWO.", "Soft swell and a sliding swish."),
 ('maths', 88.5, "16 சென்டிமீட்டர் அக்ராஸ்… 8 சென்டிமீட்டர் மேல… 8 ÷ 16 = 0.5", "16 cm across, 8 cm up: 8 ÷ 16 = 0.5",
  "Your still book shot. Hologram lines on the book: 16 CM ACROSS along the bottom, 8 CM UP the side; card: STEEPNESS 8 ÷ 16 = 0.5 · SAME AS THE ROAD.", "Tone per line; bloom on 0.5."),
 ('maths', 104.8, "ஸ்லோப் கண்டுபிடிச்சிட்டீங்க… ரைஸ் ஓவர் ரன்", "You found the slope: rise over run",
  "Back to you: CONGRATS! · STEEPNESS = SLOPE · RISE ÷ RUN.", "Sparkle, then bloom."),
 ('maths', 136.9, "பொசிஷன்-டைம் கிராப்… ரைஸ், ரன்… அதுதான் வெலாசிட்டி", "On a position-time graph rise is position change, run is time change: the slope is velocity",
  "A line on a position-time graph with a rise/run triangle: RISE · CHANGE IN POSITION, RUN · CHANGE IN TIME; SLOPE = POSITION CHANGE ÷ TIME CHANGE; = VELOCITY. Lower third: SLOPE OF A POSITION-TIME GRAPH · IS THE VELOCITY.", "Tones on rise and run; bloom on velocity."),
 ('test', 27.0, "மீரா 5 நிமிஷத்துல 300… ராகுல் 8 நிமிஷத்துல 400… அதிக டிஸ்டன்ஸ், அவன் ஃபாஸ்ட்டா?", "Meera 300 m in 5 min, Rahul 400 m in 8 min: farther means faster?",
  "Heading card first. TWO FRIENDS · TO SCHOOL: Meera's cyan line to (5 min, 300 m), Rahul's amber line to (8 min, 400 m). FARTHER = FASTER ? gets a red cross on 'thappu'.", "Swish per line; low thud on the cross."),
 ('test', 45.5, "மீரா 300 ÷ 5 = 60… ராகுல் 400 ÷ 8 = 50", "Meera 60 m/min, Rahul 50 m/min",
  "Slope triangles under both lines; MEERA · 300 ÷ 5 = 60 M/MIN, RAHUL · 400 ÷ 8 = 50 M/MIN.", "Tone per result."),
 ('test', 67.9, "மீரா தான் ஃபாஸ்ட்… ஸ்டீப்னஸ் அதிகம்… கிராப், அரித்மெட்டிக் அக்ரி", "Meera is faster: her line is steeper; graph and arithmetic agree",
  "MEERA IS FASTER, her line pulses: STEEPER LINE. Lower third: GRAPH AND ARITHMETIC · AGREE with a tick.", "Bloom and sparkle."),
 ('wagain', 12.0, "ஸ்பீடோமீட்டர்… ஒவ்வொரு செகண்ட் ஒவ்வொரு ஸ்பீடு… நெக்ஸ்ட் வீடியோல", "The speedometer shows a speed every second; answer next video",
  "Heading card first (PART 6 · WONDER AGAIN). Then your torch-lit clip exactly as you shot it: no hologram, no grade. Only your two retakes are trimmed. Outro: hold 2 s, then fade.", "Your own audio only, normalised."),
]
if __name__ == '__main__':
    only = sys.argv[1:]
    vids = {}
    for i, (beat, ct, *_r) in enumerate(P, 1):
        if only and str(i) not in only: continue
        f = C.frame_at(beat, T(beat, ct), vids)
        cv2.imwrite(f'{D}/sb/p{i:02d}.jpg', cv2.resize(f, (960, 540), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 88]); print('panel', i, flush=True)
    cards = []
    for i, (beat, ct, ta, en, vis, snd) in enumerate(P, 1):
        t = mmss(final_t(beat, ct)); sec = {'wonder': 'Part 1 · Wonder', 'guess': 'Part 2 · Guess', 'see': 'Part 3 · See it', 'walk': 'Part 3 · See it', 'story': 'Part 3 · See it',
                                            'maths': 'Part 4 · Say it in maths', 'test': 'Part 5 · Test it', 'wagain': 'Part 6 · Wonder again'}[beat]
        q = f'<div class="ta">"{html.escape(ta)}"</div><div class="en">{html.escape(en)}</div>'
        cards.append(f'<div class="card"><img src="p{i:02d}.jpg"><div class="meta"><div class="top"><span class="num">{i}</span><span class="time">≈ {t}</span><span class="tag">{sec}</span></div>{q}<div class="row"><b>Visual:</b> {html.escape(vis)}</div><div class="row"><b>Sound:</b> {html.escape(snd)}</div></div></div>')
    head = open('/home/user/AI-Video-Editor/.claude/skills/physics-hologram-video/templates/storyboard_final.html').read().split('</style>')[0] + '</style></head><body>'
    body = ('<h1>Storyboard — Kinematics Ep 4: position-time graphs</h1>'
            '<div class="sub">About 5:00 of speech + 5 heading cards (≈ 5:20) · 1920×1080 · real frames from the edit (you cut out with Robust Video Matting) · '
            'Lemon Milk for all text · no subtitles · subtle wide sound, no music bed · your slope clips (ring + book) play under your explanation voice · '
            'your walk clip with a live graph · the Wonder-again clip placed as it is, no hologram · heading card at every section</div>'
            '<div class="grid">' + ''.join(cards) + '</div></body></html>')
    open(f'{D}/sb/storyboard.html', 'w').write(head + body)
    subprocess.run(f'node /home/user/AI-Video-Editor/.claude/skills/physics-hologram-video/templates/shot.js {D}/sb/storyboard.html {D}/sb/storyboard.png', shell=True)
    im = Image.open(f'{D}/sb/storyboard.png').convert('RGB'); Wd, Hd = im.size; n = max(1, round(Hd / 2600))
    cuts = [0]
    for k in range(1, n):                                               # split on a blank band between card rows
        y = int(Hd * k / n); a = np.asarray(im.convert('L'))[:, Wd // 2]
        best = min(range(max(0, y - 400), min(Hd, y + 400)), key=lambda yy: abs(yy - y) + (0 if np.asarray(im.crop((0, yy, Wd, yy + 1)).convert('L')).std() < 2 else 10000))
        cuts.append(best)
    cuts.append(Hd)
    for k in range(n): im.crop((0, cuts[k], Wd, cuts[k + 1])).save(f'{D}/sb/E04_storyboard_{k + 1}.jpg', quality=88)
    print('pages', n, Wd, Hd)
