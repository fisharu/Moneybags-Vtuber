# Next session: Moneybags rig, state after v12 (local only, no push)
Target: match the in-game look (f008/f034/f069/f134/f288) in every decision.
Latest build: 03_model/output/moneybags_v12.vrm (sha256 57dae1e6..., git-ignored).
Chain (all new files; earlier builds kept):
- v7 (build_rig.py, centroid winding), backups in 03_model/output/backup_v7/
- v8 `_tools/build/fix_winding_v8.py`: 284 faces reversed, UV vote, report winding_v8_report.json
- v9 `_tools/build/fill_holes_v9.py`: caps 57 loops (keeps whole face band open; too broad)
- v10 `_tools/build/fill_holes_v10.py`: caps 63 loops, +116 faces; keeps 14 face-front openings (eye rims, midline, lid corners). Side hole gone.
- v11 `_tools/build/close_rest_mouth_v11.py`: moved 37 Basis verts up to upper rim z=1.07. Did NOT close the mouth (faces still open). Negative result, kept for record.
- v12 `_tools/build/close_mouth_fill_v12.py`: caps 3 midline mouth loops (9 faces). Rest mouth now a closed smile, teeth hidden.

## Warudo check, v12 (bench, front close-up (0,1.15,0.7))
- Rest: closed smile, matches f069 mouth/eyes. Thin pink strip and dashed white line at the lip edge remain (leftover interior wedges, lip-edge strips = item 3).
- aa=1: opens to dark cavity, stretched orange skin at lip corners. Reads as open mouth, not a clean match to f034 (not formally compared).
- Not yet tested on v12: oh, ou, ih, ee (ee on v10 opened jaw with cavity), blink, look-at.

## Open items, in order
1. Rest lip edge: remove leftover pink/white strips at the lip line (mouth-edge stray strips, notes item 4).
2. Mouth shapes oh/ou/ih/ee on v12; compare each to f034 / mouth reference frames.
3. Blink: eyes read as dark slits in v9/v10; check whether lids/eyeball leave a gap.
4. Look-at: verify with a fixed target; side view on v10 was inconclusive.
5. Small gaps: hat top, left brow/cheek sliver, right hand.
6. Formal game-frame comparison (f008, f034, f069, f134, f288) with annotated captions.
7. Stretch gate needs approved reference VRM (not supplied; fails closed).

Rules: no push; do not commit game data or outputs; don't edit ps2_edb.py; new outputs get new filenames; back up before edits; temp scripts under project path and deleted after.
Warudo: lease `{"seconds":600}` only; tool_call args under "arguments". Scene "Fishbowl Tuber": Moneybags v12 enabled at origin; v11, v10, v9, v8, v7 disabled. Bench camera "Camera 1" bc77a8de-5252-4bb9-bbfa-ec65adb66c66; front (0,1.1,1.3)->(0,1.1,0), close (0,1.15,0.7)->(0,1.15,0), back (0,1.0,-1.6)->(0,1.0,0). Look-at off.
