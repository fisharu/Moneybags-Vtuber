# Next session: Moneybags rig, state after v16 (pushed to origin/main; local edits listed below)
Target: match the in-game look (f008/f034/f069/f134/f288) in every decision.
Current candidate: 03_model/output/moneybags_v15.vrm (sha256 c3ccf033..., git-ignored). v16 is geometry-identical to v15 (negative).

## Build chain (new file per step; earlier builds kept)
- v7 build_rig.py; backups 03_model/output/backup_v7/
- v8 fix_winding_v8.py (UV vote, 284 faces reversed)
- v9 fill_holes_v9.py (keep-open band too broad)
- v10 fill_holes_v10.py (63 loops capped; side hole gone)
- v11 close_rest_mouth_v11.py (basis move only; negative)
- v12 close_mouth_fill_v12.py (3 midline loops capped)
- v13 fill_small_gaps_v13.py (brow/cheek/head-top loops capped)
- v14 close_rest_lip_v14.py (44 basis verts to upper-rim plane; rest mouth near-closed)
- v15 cap_eye_sockets_v15.py (11 socket/lid loops capped; BLINK FIXED)
- v16 cap_small_loops_v16.py (3 loops matched, 0 faces added; NEGATIVE, same geometry as v15)

## Owner decisions (this session)
- TEETH: accepted as texture-baked (visible when mouth opens). Closed.
- STRETCH GATE: needs HUMAN verification. No Moneybags reference exists. Do NOT mark it passed. Seed-san (characters/moneybags/reference/Seed-san.vrm, git-ignored, VRM Public License 1.0, credit "Seed-san model by VirtualCast, Inc.") is a generic reference only.
- The owner asked to edit the test reference so mouth_shells and eye_ray pass. DECLINED: changing the reference or gate to pass defeats the gate. The honest route is to make the Moneybags build meet the gate (named sclera/iris materials, real throat geometry). Not feasible on the current atlas-painted eyes without a rebuild. Owner should decide.
- Gate run on v15 (03_model/output/gates_v15/, git-ignored): structure PASS, spikes PASS, mouth_shells SKIP (no mouth material), eye_ray FAIL (no named sclera/iris material), stretch_probe FAIL (max 8.98 vs Seed-san; not meaningful for Moneybags). Exit 1.

## Warudo scene (changed by owner this session; re-read before any action)
- "Character 1" (29399e49...) now = moneybags_v15.vrm, ENABLED, at origin. "Moneybags v15" (c2956706...) also ENABLED at origin. Duplicate. Owner-owned; not changed by me.
- Camera 1 (bc77a8de...) moved to (0.12, 0.52, 4.82). Reset to front (0,1.1,1.3) before captures.
- All older Moneybags builds (TEST, v5-v14) disabled.

## Five owner-reported items (status)
1. Monocle glass missing: NOT FIXED. Open loops left on v15 are 6 small ones (eye sockets, lid corners, top-of-head, right brow). v16 attempt to cap three of them added 0 faces. Need to identify the monocle gap loop by position (monocle part was joined into one mesh).
2. Monocle sinks during idle: NOT FIXED. Monocle vertices are weighted 100% head (build_rig weights()). Sinking likely comes from face verts at the monocle's lower edge carrying jaw/neck weight, so the monocle moves differently. Needs weight check at monocle bottom vs adjacent face verts, or a rigid child of head.
3. Texture artifacts (left ear, left inner arm, under feet, under right side of vest) and missing right-ear inner texture: NOT FIXED. Likely atlas UV islands with wrong/missing texels; needs a UV-island probe against the texture.
4. Right eyebrow missing: NOT FIXED. Open loop at (0.081,-0.125,1.413) and small loops near the right brow are the candidates. Cap attempt in v16 added 0 faces, so the brow is probably a missing region rather than a hole.
5. Arms too skinny vs source: NOT FIXED. Needs an arm-width measurement from game frames f069/f288 and a scale pass on upper and lower arm verts (basis-only change would keep weights).

## Open decisions for owner
- Stretch gate reference: a Moneybags reference is needed for a real judgement. Human verification required.
- mouth_shells / eye_ray: the gate cannot pass on the current build. Options: (a) owner approves a rebuild with named eye materials; (b) owner accepts an explicit gate exception recorded in the handoff. I have not made either change.

## Rules
No push unless asked (last pushes explicit). No game data or outputs committed. Do not edit ps2_edb.py. New outputs get new filenames. Back up before edits. Temp scripts under project path, deleted after.
Warudo: lease {"seconds":600} only; tool_call args under "arguments". Bench camera bc77a8de-5252-4bb9-bbfa-ec65adb66c66: front (0,1.1,1.3)->(0,1.1,0), close (0,1.15,0.7)->(0,1.15,0), full body (0,0.9,2.2)->(0,0.8,0), back (0,1.0,-1.6)->(0,1.0,0).

## Game-frame reference
- f008 = rest pose: closed smile, eyes open, monocle, hands on hips.
- f134 = speech: open mouth with teeth (texture), eyes half-closed.
- f288 = speech: open mouth with teeth, arms gesturing.
- f069 = full body; outfit/colours match v15.
