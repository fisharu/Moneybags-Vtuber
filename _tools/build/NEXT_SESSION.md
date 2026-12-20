# Next session: Moneybags rig, state after v10 (local only, no push)
Latest build: 03_model/output/moneybags_v10.vrm (sha256 00fb9217..., git-ignored). v10 = v8 + `_tools/build/fill_holes_v10.py` (63 loops filled, +116 faces, 14 face-front openings kept: eye rims, mouth/chin midline, lid corners). Report fill_v10_report.json.
v10 Warudo check (front, back, side): side hole GONE; back solid; front reads as Moneybags. REST MOUTH still open (teeth/tongue at rest) = open item 2. Blink, look-at, oh/ou/ih still untested on v10.
Older chain (v9 kept for reference):
- v7 (build_rig.py, centroid winding) -> v8 (`_tools/build/fix_winding_v8.py`, 284 faces reversed, UV vote, report winding_v8_report.json)
- v9 (`_tools/build/fill_holes_v9.py`, caps 57 of 77 open loops, +109 faces, keeps 20 face-front loops open, report fill_v9_report.json)
Backups: 03_model/output/backup_v7/ (rig_v7.blend, moneybags_v7.vrm).
Rebuild v7: blender -b 03_model/output/stage1_v5.blend --python _tools/build/build_rig.py -- <abs rig.blend> <abs out.vrm>

## Status (Warudo bench, Fishbowl Tuber scene)
- Back view v9: solid (v7/v8 dark wedges on vest, shoulders, back of head gone).
- Front v9: reads as Moneybags; eyes white with green iris (matches f069 eyes).
- REST MOUTH OPEN (defect): v9 at rest shows teeth and tongue. Game rest state (f069) is closed smile. Cause: kept face-front openings (20 loops, y<-0.10, 0.95<z<1.45) are visible at rest. Needs a rest-closed lip seam.
- Blink: lids close but eyes read as dark slits (hole behind eyeball?). Not resolved.
- Mouth: aa opens with tongue; ee opens lower jaw with cavity (teeth not clearly visible). oh/ou/ih not captured.
- Look-at: LookAtTarget accepts camera asset id (enabled, reverted to off). Side view inconclusive; not verified.
- Side-head hole: a large dark triangle between ear, cheek and eye on the side of the head (look-at off, camera (0.9,1.2,0.5)). Missing-face region, not winding. Not fixed.
- Small gaps: hat top, left brow/cheek sliver, right hand. Not fixed.

## Open items, in order
1. Side-head hole (ear/cheek/eye triangle): identify its open loop(s) and decide intentional opening vs missing triangles.
2. Rest mouth: close the lip seam at rest while keeping the jaw cavity for aa/ee/oh/ou/ih. Compare with f034 (open) and f069 (rest).
3. Blink dark slit: check whether the eyeball part leaves a gap behind the lid.
4. Look-at: test with a GameObject target or tracker-driven gaze; judge pupil direction against a fixed target.
5. Mouth shapes oh/ou/ih: capture on v9 (front close-up camera (0,1.15,0.7), lookAt (0,1.15,0)).
6. Remaining small gaps (hat top, brow/cheek sliver, right hand).
7. Stretch gate needs an approved reference VRM (not supplied; fails closed).

Rules: no push; do not commit game data/outputs; don't edit ps2_edb.py; new outputs get new filenames; back up before edits; temp scripts under the project path and deleted after.
Warudo: lease max 600 s, acquire with {"seconds":600} only; tool_call args go under "arguments". Scene: Moneybags v9 enabled at origin; v7 and v8 disabled; test characters disabled. Bench camera "Camera 1" (bc77a8de...), front (0,1.1,1.3)->(0,1.1,0), back (0,1.0,-1.6)->(0,1.0,0).
