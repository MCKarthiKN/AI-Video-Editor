# Kinematics launch promo - 5 countdown teasers (Dec 27-31, series out Jan 1 2027)

Vertical 1080x1920 @25 for Reels / Shorts / Status, ~25-32 s each, cut from the finished Ep 1 and Ep 2.

**Structure** (every day): chrome 3D countdown opening (5.4 s) -> 1-2 hooks with the episode's own voice -> end card (3.6 s).
Day 1 adds a 6-shot montage (1.5 s per shot, hits on every cut) between its hooks and ends on "TOMORROW".

| file | what |
|---|---|
| `../../templates/three/promo.html` | opening + end card. `mode=open|end`, `n` = days to go, `w`/`h`. Chrome Lemon Milk TextGeometry on a custom dark studio env (gradient dome + thin emissive strips -> PMREM), light sweep injected with `onBeforeCompile`, numeral -> particles -> title morph (`MeshSurfaceSampler`), anamorphic flare, warp streaks, holo floor, bloom. |
| `rend_open.sh n` | renders `r/open_n.mp4` + `r/end_n.mp4` (also keeps the PNG frames, which `promo.py` reads losslessly). |
| `promo.py N` | teaser compositor. `DAYS` holds each hook: source, in/out on the episode timeline, framing, top question, keyword pops (timeline times from word timings). `--stills r1,r2` for checks. |
| `promo_audio.py N` | episode voice (Ep1 final mix / Ep2 mix.wav) + cues from `promo_sfx.py`, two-pass linear loudnorm to -14 LUFS, mux. |
| `sb_promo.py` | storyboard sheet (opening, two hooks, end card per day). |
| `words.py ep a b` | word timings (start-end) on an episode's edited timeline, with cut markers. |

Layout (safe zones for platform UI): header 170, question 300, footage band 390-1390, keyword 1490, nothing below ~1580
and nothing important under the right-hand button rail. Footage framing per hook:
`('c', cx)` native 1:1 1080x1000 crop, `('pan', [(t, cx), ...])` eased pan in source time, `('fit', x, y, w, h)` region
scaled to width over a blurred backdrop, `FULL` for sources already rendered at 1080x1000.

Lessons:
- Wide 3D scenes (cricket pitch, walk route) lose their side cards in a 9:16 crop: re-render them natively with
  `vert=1&w=1080&h=1000` (`cricket.html` three-quarter camera `ca/cr/ch/ly`, cards side by side on top; `route.html`
  phone HUD moved in, `px/py/ps/lx/rr`).
- Cut hooks at the quietest 60 ms near a sentence end (RMS scan), 30 ms fade in / 70 ms out.
- Ep 2 slides the presenter left when a panel opens: check the framing on both sides of that moment (use `fit` or `pan`).
- Opening cues: boom on the flare, riser into the numeral, ting on the light sweep, sparkle + riser on the particle burst,
  big boom + bloom on the title. End card: boom + bloom + ting. Montage: boom + whoosh per cut over one long riser.
