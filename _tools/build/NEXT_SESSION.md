# Next session: Moneybags rig, state after v16 (pushed to origin/main; local edits listed below)
Target: match the in-game look (f008/f034/f069/f134/f288) in every decision.
Candidates (git-ignored): moneybags_v17.vrm (6bf62e24..., repair of v16) and moneybags_v18.vrm (0742f68e..., v17 mirrored to the game's handedness). v15 = v16 byte-identical geometry (c3ccf033...).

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
- v17 repair_v17.py (monocle glass caps, monocle/ear weights, 3 inside-out islands, cap UVs; 919 verts unchanged, 37 verts reweighted)
- v18 mirror_x_v18.py (X mirror to match the game; rig_v18.blend)

## Owner decisions (this session)
- TEETH: accepted as texture-baked (visible when mouth opens). Closed.
- STRETCH GATE: needs HUMAN verification. No Moneybags reference exists. Do NOT mark it passed. Seed-san (characters/moneybags/reference/Seed-san.vrm, git-ignored, VRM Public License 1.0, credit "Seed-san model by VirtualCast, Inc.") is a generic reference only.
- The owner asked to edit the test reference so mouth_shells and eye_ray pass. DECLINED: changing the reference or gate to pass defeats the gate. The honest route is to make the Moneybags build meet the gate (named sclera/iris materials, real throat geometry). Not feasible on the current atlas-painted eyes without a rebuild. Owner should decide.
- Gate run on v15 (03_model/output/gates_v15/, git-ignored): structure PASS, spikes PASS, mouth_shells SKIP (no mouth material), eye_ray FAIL (no named sclera/iris material), stretch_probe FAIL (max 8.98 vs Seed-san; not meaningful for Moneybags). Exit 1.

## Warudo scene (changed by owner this session; re-read before any action)
- (STALE: scene is now "Fishbowl Tuber" with a different avatar and another MCP client holds the lease; no Moneybags scene is saved. Re-read scene_get.) Earlier: "Character 1" (29399e49...) was = moneybags_v15.vrm, ENABLED, at origin. "Moneybags v15" (c2956706...) also ENABLED at origin. Duplicate. Owner-owned; not changed by me.
- Camera 1 (bc77a8de...) moved to (0.12, 0.52, 4.82). Reset to front (0,1.1,1.3) before captures.
- All older Moneybags builds (TEST, v5-v14) disabled.

## Five owner-reported items (status after v17/v18; Blender renders only, Warudo NOT tested this session)
Evidence renders: 03_model/output/evidence_v17/ (git-ignored). Scripts: repair_v17.py, mirror_x_v18.py.
1. Monocle glass: FIXED in Blender, not yet seen in Warudo. Cause was not a hole: holes_fill (v15) had laid 5 grey, overlapping, back-facing caps (faces 1610-1614, UV 0,0) over the tex1 glass fan (verts 911-918). v17 removes them and adds the one wedge the fan lacks (913,918,916; material 1, the fan's own UVs). Glass is clear, eye visible.
2. Monocle sinks: FIX MADE, not tested in motion. Cause: the monocle rim's 3 lowest verts (805,806,828) were 100% spine (build_rig part 0x21cd0 splits head/spine at z=1.2). Now 100% head. Ears (34 verts) were 100% neck; now head (extra, same defect class). stretch_probe max went 8.98 (v15) -> 1.904 (v17); verdict still FAIL (reference is Seed-san, not meaningful).
3. Texture artifacts: FIXED in Blender for the rainbow stripes (sleeve cuffs, under vest side, soles). Cause: cap faces from v9-v16 carried stretched or zero UVs (52 bad of 159). 5 left as single-texel flat patches (faces 1484,1486,1520,1533,1559: a flat triangle at the back of the vest, viewer-left from behind). Missing right-ear inner texture: the +X ear was inside-out (negative signed volume); flipped. Same cause for the +X brow (item 4) and +X hand: all three flipped whole.
4. Right eyebrow: FIXED in Blender (inside-out, see 3). Not seen in Warudo.
5. Arms too skinny: NOT CHANGED. Measured on f008: game sleeve end/cuff ~0.56 of head width; rig cuff cross-section 0.20 x 0.27 against head 0.43 = 0.47-0.63. No measurable deficit, so no blind scale. Needs the owner's marked screenshot (which part, which pose); the A-pose deformation (sleeve is 100% upperArm with a chest ramp x 0.40-0.52) is the other suspect.

## DEFAULT TEST SCENE: open the saved Warudo scene "Moneybags Test Bench" (details in 05_warudo_test/CONTEXT.md)
Studio lighting (key/fill/rim), 1:1 wall ruler and floor grid, v18 in the Character 1 slot. It is the scene currently open in Warudo; "Fishbowl Tuber" is untouched on disk (a recovery snapshot of its live state was taken when the scene was switched).

## Warudo bench (v18, this session, owner-authorised lease)
Added asset "Moneybags v18 bench" (c228cfd2...), now DISABLED, at (0,-2.0334,0); Character 1 re-enabled and Camera 1 restored to its Orbit values. moneybags_v17.vrm and _v18.vrm copied into Warudo_Data/StreamingAssets/Characters/.
Seen in Warudo: monocle viewer-LEFT, tassel viewer-left, pouch viewer-right (all match f008); both brows, both ear insides, clear monocle glass; blinkLeft closes the viewer-right (character-left) eye; with the head rotated 20/20 deg the monocle stays on the face.
Not seen: the live idle animation sinking over time, mouth open (aa) on the bench, hands/arms in the game poses (f288). Faint brown smudge around the blinking eye (squashed eyeball under skin) - pre-existing, not fixed.

## NEW finding: the whole build is X-mirrored against the game
f008/f288: monocle, fez tassel, belt pouch and vest colour split are on the opposite side to the build (side-by-side: evidence_v17/cmp_f008_v17.png vs cmp_f008_v18.png). The earlier note "no side mismatch" is wrong: in f008 the monocle is on the viewer's LEFT (character's right eye). v18 = v17 mirrored (x -> -x on basis and all keys, faces reversed, L/R groups and blinkLeft/blinkRight keys swapped). v18 matches f008 on all four features. FIXED by v18 (owner asked for the mirror fix). v18 is the candidate.

## Open decisions for owner
- Warudo bench for v17/v18: needs a Moneybags scene (or permission to swap an avatar source). Not touched this session.
- v17 (as built) vs v18 (mirrored to the game).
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
