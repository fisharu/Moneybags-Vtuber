# Next session: Moneybags rig, state after v15 (pushed to origin/main; v15 script local until this commit)
Target: match the in-game look (f008/f034/f069/f134/f288) in every decision.
Latest build: 03_model/output/moneybags_v15.vrm (sha256 c3ccf033..., git-ignored). Current best candidate.
Chain (new files each step; earlier builds kept):
- v7 build_rig.py (centroid winding); backups in 03_model/output/backup_v7/
- v8 fix_winding_v8.py: 284 faces reversed (UV vote)
- v9 fill_holes_v9.py: keep-open band too broad
- v10 fill_holes_v10.py: 63 loops capped; side hole gone
- v11 close_rest_mouth_v11.py: basis move only (negative)
- v12 close_mouth_fill_v12.py: 3 midline loops capped
- v13 fill_small_gaps_v13.py: brow/cheek/head-top loops capped
- v14 close_rest_lip_v14.py: 44 basis verts moved to upper-rim plane (rest mouth near-closed)
- v15 cap_eye_sockets_v15.py: 11 eye-socket / lid-corner loops capped (28 faces)

## Bench results, v15 (Fishbowl Tuber scene, Camera 1)
- BLINK: FIXED. Black socket triangles gone; eyes close to clean lid slits. Eyes still visible at rest (white sclera, green iris, monocle).
- ROUND-TRIP: aa still opens into a cavity (rough wedges inside, no clean teeth).
- REST MOUTH: wide smile, pink interior and a dashed white line along the lip edge (strip issue remains).
- FULL BODY vs f069: outfit, colours, fez, pouch, pants, monocle and hands match. Difference: game stance is 3/4 with an arm out; ours is front-on. Hands solid, no holes.
- LOOK-AT: verified on v12 (head and pupils turn to target). Not re-tested on v15.
- Not tested on v15: oh/ou/ih/ee (tested on v12, same mesh except eye caps), look-at on v15.

## Owner decisions (this session)
- TEETH: accepted as texture-baked (visible when the mouth opens). Closed. Not a geometry task.
- STRETCH REFERENCE: found and downloaded Seed-san (VirtualCast, VRM 1.0, VRM Public License 1.0, credit "Seed-san model by VirtualCast, Inc." required). Source: https://github.com/vrm-c/vrm-specification/tree/master/samples/Seed-san. Saved to characters/moneybags/reference/Seed-san.vrm (git-ignored), sha256 624d0d55..., 51 humanoid bones. Not a same-character approved baseline; the stretch gate uses it only as a generic reference. An owner-approved Moneybags reference is still needed for a real stretch judgement.
- Gate run on v15 (output 03_model/output/gates_v15/, git-ignored): structure PASS, spikes PASS, mouth_shells SKIP, eye_ray FAIL (no named sclera/iris material; eyes are painted in the atlas), stretch_probe FAIL (max 8.98, p99 1.28, over15 1.48%, against Seed-san). Exit 1.

## Owner-reported defects (open, not yet worked)
1. Monocle: part of the glass is missing (gold ring 0x23480 has gaps; likely the same missing-triangle class as the earlier holes).
2. Monocle bottom sinks into the face during idle animation: the monocle is skinned to head only, so the idle head motion moves it relative to the face. Needs the monocle weighted to the head bone with a face-surface offset, or made a rigid child of the head.
3. Texture artifacts: left ear, left inner arm, under the feet, under the right side of the vest. Right ear has no inner-ear texture (left has one). Likely atlas UV islands with wrong or missing texels.
4. Right eyebrow is missing (left present).
5. Arms are too skinny compared with the source material (game arm width). Needs an arm-width pass from the game frames (f069/f288).

## Open items
1. Teeth: NOT in the mesh. The build joined all parts into one mesh (Moneybags, 919 verts / 1587 faces); there is no teeth part. The dashed white strip at the lip is texture on mouth faces, not teeth geometry. DECISION NEEDED: model teeth as geometry, or accept texture-only teeth.
2. Lip-edge dashed strip and dark red band at rest: NOT fixed (interior/atlas strip faces).
3. Stretch gate: BLOCKED on an approved reference VRM (characters/moneybags/reference/, not supplied).
4. Pose: game f069 uses a 3/4 stance with arm out; no pose rig change made (not a model defect).

## Game-frame reference (viewed)
- f008 = REST pose: closed smile, eyes open, monocle, hands on hips.
- f134 = speech: open mouth with teeth, eyes half-closed.
- f288 = speech: open mouth with teeth, arms gesturing.
- f069 = full body; outfit/colours match v15.

Rules: no push unless asked (last pushes were explicit); no game data or outputs committed; don't edit ps2_edb.py; new outputs get new filenames; back up before edits; temp scripts under project path and deleted after.
Warudo: lease {"seconds":600} only; tool_call args under "arguments". Scene "Fishbowl Tuber": Moneybags v15 enabled at origin; earlier builds disabled. Bench camera "Camera 1" bc77a8de-5252-4bb9-bbfa-ec65adb66c66: front (0,1.1,1.3)->(0,1.1,0), close (0,1.15,0.7)->(0,1.15,0), full body (0,0.9,2.2)->(0,0.8,0), back (0,1.0,-1.6)->(0,1.0,0).
