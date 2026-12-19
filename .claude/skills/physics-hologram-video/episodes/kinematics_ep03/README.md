# Kinematics Ep 3 - average speed, speed vs velocity, units (~8:19 with headings)

Same pipeline as Ep 2 (see ../kinematics_ep02/README.md). New or different here:

1. **All presenter shots** (8 clips, no B-roll). Story told with 3D side panels and cards around the RVM person.
2. **Usain Bolt race** (`gfx/bolt.html`): rig runs the real Berlin 2009 10 m splits through a monotone cubic
   (T60 = 6.29 s); cyan ghost at the constant 10.44 m/s average; live speed tag; clock freezes at 9.58.
   Modes: ghost, 1 s markers, equation, 60-80 m top-speed zone, freeze at 60 m (`fz60`, tag shows "? M/S").
   After the line he decelerates to a stop and fades so labels never cover him. Portrait panels (`W/H < 1.2`)
   frame wider.
3. **Swimming pool** (`gfx/pool.html`): 2 x 50 m lap, DISTANCE / DISPLACEMENT / TIME counters, results
   100 M / 25 S = 4 M/S and 0 M / 25 S = 0.
4. **Car trip test** (`gfx/trip.html`): 120 km there at 60, back at 40, time bars 2 H + 3 H, struck-out
   "50 KM/H ?", answer 240 KM / 5 H = 48 KM/H. Trails need a new BufferGeometry per frame (setFromPoints on a
   fixed buffer does not grow).
5. Always pass `w=900&h=1000` to panel scenes; `rec.js` otherwise renders 1920x1080 and the panel looks offset.
6. Units bridge (KM/H <-> M/S, x 5/18 and x 18/5) is drawn in the compositor; keep it inside the panel, clear of
   the gesturing hand. Lemon Milk has ÷ × ≈ → but no ⇄.
7. numpy 2: `np.trapz` is gone, use `np.trapezoid`.

Run order: `tr_all.sh` -> `edl.py` -> `run_rvm.sh` (relaunch after "budget used") -> `gfx_render.py` ->
`score_ep03.py` -> `render_all.sh` -> `titled.py` -> mux with `loudnorm=I=-14:TP=-1.5`.
