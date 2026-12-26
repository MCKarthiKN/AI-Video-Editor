# Kinematics Ep 4 - position-time graphs, slope = velocity (~5:00 before headings)

Same pipeline as Ep 2/3 (see ../kinematics_ep03/README.md). New or different here:

1. **2D hologram graph panels** drawn in the compositor (`comp_ep04.py`): Sunday-morning p-t curve, dots joining
   into a line, road ramp 4 M across / 2 M up, Meera vs Rahul test with slope triangles.
2. **Separate B-roll + explanation voice**: the user shot the slope demos (ring sliding down, a book leaning on
   two books) as silent clips. `BROLL` in `comp_ep04.py` swaps the picture for those clips over set ranges of
   the explanation clip, so the voice keeps running.
3. **Leaning-book wedge** (`ov_books`): the shot is slanted, so the triangle is a 3D wedge in perspective.
   Front face on the book's right edge (A table contact, B top corner, C table point under B); far face on the
   book's left edge (A2/B2/C2, C2 found from the vanishing point of the book's receding edges), hidden edges
   dashed, the book cover is the slope face, faint dotted floor grid, base dotted and faint (user request).
   Labels are drawn flat and warped into the front plane with one affine.
4. **Walk demo**: video window + live graph from the tracked RVM centroid (`walk_track.py` -> walk_track.json),
   phase labels MOVE / STOP / MOVE BACK / STOP; voice muted after the last spoken line of the beat.
5. **Last section played as it is** (user request): the 'Wonder again' selfie gets no hologram, no grade.
6. Overlays are keyed to clip time with `E(c)`; inside `frame_at`, `t` is absolute timeline time, so never
   build an envelope from `env(t, 0, ...)`.

Run: `python3 edl.py && python3 score_ep04.py && bash render_all.sh && python3 titled.py`, then mux `mix.wav`
with `loudnorm=I=-14:TP=-1.5`. `run_rvm.sh` is resumable (relaunch after "budget used").
