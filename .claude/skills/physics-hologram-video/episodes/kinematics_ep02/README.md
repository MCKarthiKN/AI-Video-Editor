# Kinematics Ep 2 - "5 km nadandhum engayum pogala!" (distance vs displacement, ~6:50 with headings)

Same pipeline as Ep 1 (see ../kinematics_ep01/README.md); what was new or different here:

1. **Downloads**: Drive folders list with `gdown.download_folder(..., skip_download=True)`, then fetch each file with
   `curl "https://drive.usercontent.google.com/download?id=<id>&confirm=t"` (the gdown CLI has no list-only flag).
2. **Transcription**: Tamil text hits Whisper's ~224-token cap, so chunks are now <= 12 s (`transcribe_chunks.py`
   CHUNK_MAX) and long speech islands split at the quietest point. `words.py <clip> a b` prints word timings.
3. **RVM** ran on 1080p25 frames (~2 fps); a room shot where the presenter fills the frame used RVM_SCALE=0.5.
   `run_rvm.sh` is resumable; ffmpeg/python inside `while read` loops must not read stdin (`-nostdin`, `< /dev/null`).
4. **3D** (`gfx/`): `route.html` (morning-walk map, phone HUD, keyframed walk `kf=t:p,...`, displacement arrow and
   0 KM pop), `cricket.html` (20 m pitch, two runs, distance/displacement cards, pulses), `finish.html` (stopwatch
   that freezes + sprinter breaking the tape). All timed from word timings by `gfx_render.py` via `fx.T`.
   `rec.js` takes the viewport from the URL (`w`, `h`) so side panels render at their real size.
5. **Compositors**: `comp_pres.py` (presenter on the void) draws overlays in two layers - *back* (cards, panels,
   floor rings) under the RVM person so hands pass in front, *front* (lower thirds over the torso) on top.
   The presenter slides left (`SHIFT`) when a 3D panel opens on the right. `comp_over.py` covers the room demo
   (dark-graded room, RVM person kept bright, tape glow by pink HSV, floor track driven by the matte centroid)
   and the overhead board (number line fitted to the drawn ticks, coin tracked by HSV, ink glow by blue-ink HSV,
   paths traced with skimage `route_through_array` in `trace_paths.py`).
6. Pause tightening splits a kept range into several pieces: key overlay logic to **clip time**, not piece index.
7. `render_all.sh` renders 300-frame chunks on 4 cores and joins them; `score_ep02.py` builds voice + cues;
   `titled.py` adds the heading cards (1.0 s hold + glow-out, 2.0 s card, 0.5 s dissolve; 2 s outro hold + fade).
8. Lemon Milk has no Δ or ✓: `fx.text_mask` draws Δ as a stroked triangle and `fx.tick` draws check marks.
