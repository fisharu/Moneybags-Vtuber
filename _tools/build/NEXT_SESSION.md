# Next session: Moneybags rig, state after v14 (pushed to origin/main up to 5cf1d23; v14 script local)
Target: match the in-game look (f008/f034/f069/f134/f288) in every decision.
Latest build: 03_model/output/moneybags_v14.vrm (sha256 0a163209..., git-ignored).
- v14 `_tools/build/close_rest_lip_v14.py`: moved 44 front lower-lip Basis verts onto the upper-rim plane (y=-0.242, z=1.07). Rest mouth now near-closed with a dark red band under the lip. `aa` still opens to a cavity (checked). f069 is a full-body frame, so the face is too small for a fair close comparison: rest-mouth match NOT confirmed.
Chain (new files each step; earlier builds kept):
- v7 build_rig.py (centroid winding); backups in 03_model/output/backup_v7/
- v8 `_tools/build/fix_winding_v8.py`: 284 faces reversed (UV vote)
- v9 `_tools/build/fill_holes_v9.py`: too broad a keep-open band (cheek/brow left open)
- v10 `_tools/build/fill_holes_v10.py`: 63 loops capped, +116 faces; side hole gone
- v11 `_tools/build/close_rest_mouth_v11.py`: 37 Basis verts raised to z=1.07. Did not close the mouth (negative result)
- v12 `_tools/build/close_mouth_fill_v12.py`: capped 3 midline loops (9 faces)
- v13 `_tools/build/fill_small_gaps_v13.py`: capped 3 remaining non-opening loops (brow z=1.41, cheek z=1.31, head top z=1.47) via triangle_fill, 6 faces

## Checked on Warudo bench this session
- Mouth shapes on v12 (close camera (0,1.15,0.7)): oh = open dark cavity; ou = narrow pursed slit; ih = slightly wider than rest; ee = jaw drop with cavity; aa = open cavity. Teeth NOT clearly visible in any.
- Blink on v12: eyes close to slits, and black triangular holes open above them at the eyeball sockets (not closed lids). NOT fixed.
- Look-at on v12: enabled with the bench camera at (0.8,1.15,0.8) as target: head turns toward the camera and the pupils aim at it. VERIFIED. Left off.
- Rest mouth: v13 at rest is an OPEN GRIN with tongue and a dashed teeth/lip line. This CORRECTS earlier notes that called it a closed smile. Vision comparison vs f069: the game rest mouth is near-closed with a slight smile; f034 is open with teeth and tongue. NOT matched. The 3 capped midline loops were not enough; the remaining opening is the lip ring + interior faces.
- Lip-edge strips: pink strip and dashed white line along the rest lip line. NOT fixed.
- Small gaps: brow, cheek and head-top loops capped in v13. Right hand not checked.

## Open items, in order
1. Rest mouth: close the lip ring so the rest pose is near-closed like f069. The mouth is still open on v13. Next move: find the lip-ring loops still open at the mouth (not just midline) and cap them, or handle the interior faces that show through. Check f069 again after each step.
2. Lip-edge strips at rest (interior/cavity faces at the lip line).
3. Blink: black holes at eyeball sockets. Likely needs socket faces or the lid part (game part 0x258c0) to be present.
4. Teeth: not clearly visible in any open shape. Compare with f034.
5. Formal game-frame comparison for f008, f134, f288 (only f034 and f069 checked).
6. Right hand: check on bench.
7. Stretch gate needs approved reference VRM (not supplied; fails closed).

## Game-frame reference (viewed this session)
- f008 = REST pose: closed smile, eyes open, monocle, hands on hips. Target for v14 rest mouth. v14 rest (wide front capture) is close: closed mouth, dark lip line, open eyes.
- f134 = speech: mouth open, teeth visible, eyes half-closed (blink state). Target for open shapes (teeth must show).
- f288 = speech: mouth open with teeth, arms gesturing, eyes open.
- f069 = full body; not a face-scale rest reference.

## Open items (status at end of this session)
- Lip-edge strips / dark red band at rest: NOT fixed.
- Blink: black triangular holes at eyeball sockets; game blink (f134) shows clean lids. NOT fixed.
- Teeth: not visible in any open shape. NOT fixed. Compare with f134/f288.
- Right hand: NOT verified (out of frame in the wide capture). Game hands are fist-shaped with knuckle detail.
- Stretch gate: BLOCKED on an approved reference VRM (characters/moneybags/reference/, not supplied).

Rules: no push; no game data or outputs committed; don't edit ps2_edb.py; new outputs get new filenames; back up before edits; temp scripts under project path and deleted after.
Warudo: lease `{"seconds":600}` only; tool_call args under "arguments". Scene "Fishbowl Tuber": Moneybags v13 enabled at origin; v12 and earlier disabled. Bench camera "Camera 1" bc77a8de-5252-4bb9-bbfa-ec65adb66c66; front (0,1.1,1.3)->(0,1.1,0), close (0,1.15,0.7)->(0,1.15,0), back (0,1.0,-1.6)->(0,1.0,0). Look-at off on all characters (asset patch on v9 by mistake, no change).
