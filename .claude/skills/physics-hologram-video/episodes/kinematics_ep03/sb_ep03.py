"""Ep 3 storyboard: real composite stills (comp_ep03.frame_at) + Tamil line, meaning, visual, sound -> sb/storyboard.html -> sb/E03_storyboard_<n>.jpg"""
import html, os, subprocess, sys
import numpy as np, cv2
from PIL import Image
import comp_ep03 as C
from fx import *

os.makedirs(f'{D}/sb', exist_ok=True)
SEC = ['wonder', 'guess', 'see', 'maths', 'units', 'test', 'ending']           # sections that start with a heading card (after wonder)
SECOF = {'wonder': 0, 'guess': 1, 'see': 2, 'example': 2, 'maths': 3, 'units': 4, 'bolt': 4, 'test': 5, 'ending': 6}
def final_t(beat, ct): return T(beat, ct) + 3.0 * SECOF[beat]
def mmss(s): return f'{int(s // 60)}:{int(s % 60):02d}'
P = [
 ('wonder', 9.0, "லாஸ்ட் வீடியோல… டிஸ்டன்ஸ், டிஸ்ப்ளேஸ்மென்ட்", "Last video: distance and displacement",
  "Lights go out around you; you on the dark stage. Recap card on the left: LAST EPISODE · DISTANCE · DISPLACEMENT.", "Low swell as the room goes dark; a glass tone per word."),
 ('wonder', 21.5, "ஒரு புது விஷயம்… டைம்… பர்லின் 2009", "Something new: time. Berlin 2009",
  "Title on the right: KINEMATICS · EPISODE 3 · + TIME · BERLIN · 2009.", "Soft bloom with the title."),
 ('wonder', 26.0, "உசைன் போல்ட்… நூறு மீட்டர்… 9.58 செகண்ட்ஸ்", "Usain Bolt crossed 100 m in 9.58 s",
  "You slide left; a 3D gold sprinter runs the 100 m on Bolt's real Berlin 2009 split times, with a live speed readout. The clock freezes at 9.58, then WORLD RECORD.", "Starting thud, quickening footfalls, bloom at the line."),
 ('wonder', 48.5, "ஹண்ட்ரட் மீட்டர் டிவைடட் பை 9.58… டென் பாயிண்ட் போர் போர்", "100 ÷ 9.58 ≈ 10.44 m/s",
  "100 M ÷ 9.58 S appears, then ≈ 10.44 M/S. Lower third: THE WHOLE RACE · ALWAYS 10.44 M/S?", "Glass tone on the division, bloom on 10.44."),
 ('wonder', 72.0, "வீடியோ பாஸ் பண்ணுங்க… கமெண்ட் போஸ்ட் பண்ணுங்க", "Pause the video, comment what you think",
  "You back in the centre. Big ? on 'have you ever asked', then a pause symbol and COMMENT YOUR GUESS.", "Falling swish on 'pause'."),
 ('guess', 18.5, "ஒரு தடவையாவது டென் பாயிண்ட் போர் போர் ஓடினாரா?… அதிகமா?… கம்மியா?", "Did he ever run 10.44 m/s? Faster? Slower?",
  "Heading card first. Poll card on the right: DID BOLT EVER RUN 10.44 M/S? with options A · YES, AT SOME MOMENT / B · ALWAYS FASTER / C · ALWAYS SLOWER, popping as you say them.", "A tone per option."),
 ('guess', 26.0, "ஸ்டார்ட்டிங் பாயிண்ட்ல ஸ்பீடு என்ன ஆகும்?", "What happens to the speed at the start?",
  "Hint card: AT THE START LINE · SPEED = ? · DON'T ANSWER YET. Then WAIT TILL THE END · THEN COMMENT.", "Soft bloom on the hint."),
 ('see', 13.0, "ஆவரேஜ் ஸ்பீட்… டோட்டல் டிஸ்டன்ஸ், டோட்டல் டைம்", "Average speed = total distance ÷ total time",
  "Formula card at the bottom right: AVERAGE SPEED = TOTAL DISTANCE ÷ TOTAL TIME.", "Two glass tones."),
 ('see', 26.0, "ஒரே ஸ்பீட்ல ஓடியிருந்தா… அதுதான் ஆவரேஜ் ஸ்பீடு", "If he ran at one speed the whole race, that is the average",
  "Race again with a cyan ghost running a constant 10.44 m/s beside gold Bolt: the ghost leads early, Bolt catches up, and both finish together at 9.58. Lower third: NOBODY RUNS AT ONE SPEED.", "Two sets of footfalls; bloom at the shared finish."),
 ('example', 25.0, "ஒரு ஆள்… நூறு மீட்டர்… நூறு செகண்ட்", "A person runs 100 m in about 100 s",
  "A hologram panel on the right: a 100 m track, a glowing runner dot, TIME counting to 100 S. Then 100 M ÷ 100 S = 1 M/S.", "Soft steps while the dot moves."),
 ('example', 48.0, "ஸ்டார்ட்டிங் ஸ்லோ… நடுவுல ஸ்பீடு ஏறுது… கடைசியா கம்மி", "Slow at the start, faster in the middle, slower at the end",
  "A speed-vs-distance curve draws in: SLOW, FAST, SLOW. Then a dashed flat line AVERAGE · 1 M/S across it, and ONE VALUE FOR ALL OF IT. Lower third: STRENGTH · ONE SIMPLE NUMBER / WEAKNESS · HIDES THE DETAILS.", "Rising tone along the curve; swish for the average line."),
 ('maths', 24.0, "டோட்டல் டிஸ்டன்ஸ் ÷ டைம்… டோட்டல் டிஸ்பிளேஸ்மென்ட் ÷ டைம்", "Distance ÷ time = average speed; displacement ÷ time = average velocity",
  "Heading card first. Two cards on either side of you: AVERAGE SPEED = TOTAL DISTANCE ÷ TIME (gold) and AVERAGE VELOCITY = DISPLACEMENT ÷ TIME (cyan).", "A tone per line."),
 ('maths', 47.0, "ஸ்விம்மிங் பூல்… ஐம்பது மீட்டர்… போயிட்டு திரும்பி வராரு", "A 50 m pool, there and back",
  "You slide left; a 3D hologram pool. The swimmer swims there and back, leaving a gold trace; live counters DISTANCE 0 → 50 → 100 M and DISPLACEMENT 0 → 50 → 0 M, with an arrow that grows and shrinks.", "Soft water noise and a tone at the turn."),
 ('maths', 77.0, "100 ÷ 25 = 4 மீட்டர் பர் செகண்ட்… டிஸ்ப்ளேஸ்மென்ட் ஜீரோ", "100 ÷ 25 = 4 m/s… displacement zero, velocity zero",
  "TIME 25 S pops in on your words. Results: AVERAGE SPEED 100 M ÷ 25 S = 4 M/S and AVERAGE VELOCITY 0 M ÷ 25 S = 0. Lower third: ONE MOTION · TWO VALUES, with a tick on 'both correct'.", "Bloom on 4 m/s; soft low pop on zero."),
 ('units', 47.0, "ஒரு கிலோமீட்டர் ஆயிரம் மீட்டர்… மூனாயிரத்தி அறுநூறு செகண்ட்… 5/18", "1 km = 1000 m, 1 h = 3600 s, so 5/18",
  "Heading card first. Panel on the right: M/S and KM/H chips, then 1 KM = 1000 M, 1 H = 3600 S, 1 KM/H = 1000 M ÷ 3600 S = 5/18 M/S.", "A tone per fact; bloom on 5/18."),
 ('units', 71.0, "5/18 வச்சு மல்டிபிள்… 18/5 வச்சு மல்டிபிள்", "Multiply by 5/18, or by 18/5 to go back",
  "The bridge: KM/H → M/S arrow × 5/18 on top, and M/S → KM/H arrow × 18/5 below, drawing in as you say them.", "A swish in each arrow's direction."),
 ('bolt', 17.5, "டென் பாயிண்ட் போர் போர்… கிட்டத்தட்ட 37.6 கிலோமீட்டர் அவர்", "10.44 m/s ≈ 37.6 km/h",
  "Card: BOLT'S AVERAGE 10.44 M/S × 18/5 ≈ 37.6 KM/H.", "Tones per line; bloom on 37.6."),
 ('bolt', 39.0, "சிக்ஸ்டி டூ எய்ட்டி மார்க்ஸ்… 12.4… ஃபார்ட்டி ஃபைவ் கிலோமீட்டர் அவர்", "Between 60 and 80 m, 12.4 m/s, about 45 km/h",
  "The race again: the 60–80 m zone lights up gold with 12.4 M/S, then ≈ 45 KM/H (12.4 × 18/5). Lower third: A HUMAN BEING · AT 45 KM/H · THINK ABOUT IT.", "Bloom in the top-speed zone."),
 ('test', 8.0, "நிறைய பேர் தப்பான ஆன்சர் தான் சொல்லுவீங்க", "Most people will get this wrong",
  "Heading card first. Card: TEST · MOST PEOPLE GET THIS WRONG · GOT IT? COMMENT.", "Glass tones."),
 ('test', 26.0, "நூத்தி இருபது கிலோமீட்டர்… அறுபது… நாற்பது", "A town 120 km away: go at 60 km/h, come back at 40",
  "You slide left; a 3D hologram map with HOME, TOWN and 120 KM. A car drives there at 60 KM/H (cyan trail) and back at 40 KM/H (gold trail).", "Long soft whoosh per drive."),
 ('test', 97.0, "பிப்டி சொன்னா தப்பு… ரெண்டு அவர்… மூணு அவர்… 48", "50 is wrong; 2 h + 3 h; 240 ÷ 5 = 48",
  "50 KM/H ? gets struck out. 120 + 120 = 240 KM; time bars fill 2 H and 3 H on your words (TOTAL · 5 H); then 240 KM ÷ 5 H = 48 KM/H. Lower thirds: AVERAGE SPEED IS NOT THE AVERAGE OF SPEEDS, USE THE FORMULA, ONLY A SUMMARY.", "Low thud on 'wrong'; bloom on 48."),
 ('ending', 124.0, "சிக்ஸ்டி மீட்டர்ல என்ன ஸ்பீடு ஓடினார்?", "What was his speed at the 60 m mark?",
  "Heading card first. The sprinter runs and freezes at 60 m with a white ripple; his speed tag becomes ? M/S. Lower thirds: AVERAGE SPEED CAN'T TELL · IT IS ONLY A SUMMARY, then NEXT EPISODE · GRAPHS.", "Footfalls, then a hush and a frozen bloom."),
 ('ending', 147.4, "கீப் திங்கிங், கீப் கொஸ்டினிங், ஹாப்பி லேர்னிங்", "Keep thinking, keep questioning, happy learning",
  "You back in the centre: KEEP THINKING · KEEP QUESTIONING, then HAPPY LEARNING. Outro: hold 2 s, then fade to black.", "Soft final bloom and sparkle."),
]
if __name__ == '__main__':
    only = sys.argv[1:]
    vids = {}
    for i, (beat, ct, *_r) in enumerate(P, 1):
        if only and str(i) not in only: continue
        if beat in C.PANEL and C.PANEL[beat][0] not in vids: vids.update(C.vids_for(beat))
        f = C.frame_at(beat, T(beat, ct), vids)
        cv2.imwrite(f'{D}/sb/p{i:02d}.jpg', cv2.resize(f, (960, 540), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 88]); print('panel', i, flush=True)
    cards = []
    for i, (beat, ct, ta, en, vis, snd) in enumerate(P, 1):
        t = mmss(final_t(beat, ct)); sec = {'wonder': 'Part 1 · Wonder', 'guess': 'Part 2 · Guess', 'see': 'Part 3 · See it', 'example': 'Part 3 · See it',
                                            'maths': 'Part 4 · Say it in maths', 'units': 'Part 5 · Units', 'bolt': 'Part 5 · Units', 'test': 'Part 6 · Test it', 'ending': 'Part 7 · Wonder again'}[beat]
        q = f'<div class="ta">"{html.escape(ta)}"</div><div class="en">{html.escape(en)}</div>'
        cards.append(f'<div class="card"><img src="p{i:02d}.jpg"><div class="meta"><div class="top"><span class="num">{i}</span><span class="time">≈ {t}</span><span class="tag">{sec}</span></div>{q}<div class="row"><b>Visual:</b> {html.escape(vis)}</div><div class="row"><b>Sound:</b> {html.escape(snd)}</div></div></div>')
    head = open('/home/user/AI-Video-Editor/.claude/skills/physics-hologram-video/templates/storyboard_final.html').read().split('</style>')[0] + '</style></head><body>'
    body = ('<h1>Storyboard — Kinematics Ep 3: "Usain Bolt evlo fast?"</h1>'
            '<div class="sub">About 8:00 of speech + 6 heading cards (≈ 8:20) · 1920×1080 · real frames from the edit (you cut out with Robust Video Matting) · '
            'Lemon Milk for all text · no subtitles · subtle wide sound, no music bed · 3D hologram scenes: the 100 m race (real Berlin 2009 splits), the 50 m pool, the car trip · '
            'heading card at every section (1 s hold, 2.5 s card, 0.5 s dissolve)</div>'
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
    for k in range(n): im.crop((0, cuts[k], Wd, cuts[k + 1])).save(f'{D}/sb/E03_storyboard_{k + 1}.jpg', quality=88)
    print('pages', n, Wd, Hd)
