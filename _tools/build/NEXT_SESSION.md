# Next session: Moneybags rig, state after v31

Target: match the in-game look (f008 rest, f034/f036/f096 blink, f069 full body, f134/f288 speech) in every decision.
Reference stills: `01_capture/output/frames/f000..f446.png` (447 frames, 2389x1792, git-ignored). Left/right in this project = the viewer's (camera) view of the character.

## Latest (v31): aa at game size, oh/ou separated by opening level (owner follow-up on v30)
Current candidate: `03_model/output/moneybags_v31.vrm` (rig_v31.blend; `sculpt_visemes_v31.py` run on rig_v29, NOT on v30). In the bench slot. Evidence: `03_model/output/evidence_v31/` (v31 vs game sheet, aa-scale comparison, three mouth contact sheets of the game).
- aa size: `--aa_scale` 0.70 (v30 was the full jaw drop = 1.0). Matched BY EYE on crops normalised to the same mouth width: game f030 / f044 (frontal open) look like model aa x0.6, game f232 (widest, head turned) like x0.85, x1.0 is longer than any game frame. 0.70 sits between them. Numeric attempts failed twice (colour masks pick up the lip crease, philtrum or vest instead of the opening), so no h/w number is claimed. CORRECTION of the v30 note: "aa h/w about 0.41" compared the centre lip gap with the width, a different quantity from the game numbers.
- SEARCH of the references for an oh/ou difference: 140 frames (every 4th, f016-f444) as mouth-crop contact sheets (`ms0-2.png`). The game mouth is ALWAYS a wide crescent at about muzzle width; only the opening level changes: closed line (f016-f024, f420-f444), thin slit with tongue edge (f092, f100, f372), medium opening with tongue (f044, f068, f084), wide open with teeth (f032, f036, f052, f232, f244; f048-f060 and f348 are wide openings seen with the head turned). No small round or pursed mouth appears anywhere, so no frame supports a different SHAPE for oh vs ou. The generic guide in `_shared/guides/01_moneybags_warudo_guide` mentions "O" and "E" sprites, but it is an unverified write-up (LLM-style) and the footage does not contain them.
- So v31 separates them by opening level: centre lip gap (rest 0.031 m): aa 0.112 > oh 0.075 > ee 0.068 > ih 0.057 > ou 0.051. oh sx .94 fy .02 (6 % narrower); ou sx .88 fy .04 (12 % narrower, lips pushed slightly forward; that push is the one cue NOT in the game and can be zeroed with --ou_fy=0). ee and ih unchanged from v30 (owner: fine if they match the references; they do match the small-opening frames).
- ARKit-style keys: owner agreed to leave them out (the references do not show shapes that need them).
- Seen in Warudo (frozen tracker, front camera): aa = wide crescent with tongue and upper teeth like f030/f032; oh = medium wide opening; ou = small wide opening, lips slightly forward. Not seen: live tracked mouth with the owner's face.
- Gates v31: same as v30. `characters/moneybags/rules.md` rule 7 labels (rounded O 080, narrow E 110) still contradict the frames; NOT edited.

## Earlier (v30): mouth shapes retuned against the game frames (owner live test of v29)
Owner live test of v29: oh and ou pinch the mouth too much, ee does not open enough, aa brings the lip corners in too much.
REFERENCE REVIEW (done before the fix, f070 / f030 / f080 / f110 at the same crop scale, `03_model/output/evidence_v30/visemes_v30_vs_game.png`):
- The game mouth is always about as wide as the muzzle. It only opens vertically. f070 closed = wide crescent smile, corners up. f030 "wide open" = crescent opening, cheek to cheek, h/w about 0.30 (measured 445 x 135 px by colour segmentation), tongue and small lower teeth. f080 (labelled "rounded O") = a thin pink slit along the lower lip, NOT round. f110 (labelled "narrow E") = a nearly closed lip line, NOT narrow. So no round O and no narrow E exist in the game, and `characters/moneybags/rules.md` rule 7 (frame labels closed 070, wide open 030, rounded O 080, narrow E 110) does not match the frames; NOT edited, owner to decide.
- Measured on v29: oh moved the corner vertex to x 0.114 (rest 0.185) = 38 % narrower, ou 0.086 = 54 %; aa dropped corner verts 43/79 by 28 mm (z 1.083 -> 1.055); ee opened only 11 mm. These explain all four complaints.
v30 (`sculpt_visemes_v30.py`, from rig_v29): aa jaw drop is faded out towards the corners (full inside |x| 0.10, none from |x| 0.19, lip zone only; 13 vertices) so the corners stay at rest height (z 1.082 vs 1.083); oh f .55 sx .90 fy .03 (opening 9 % narrower); ou f .30 sx .82 fy .045 (18 % narrower); ee f .32 sx 1.06 dz .03 (opening grew 37 mm, corners up); ih f .22 sx 1.03 dz .012. Seen in Warudo (frozen tracker, front camera, each at 1.0): aa corners reach the face edges, oh = wide crescent opening with tongue and teeth like f030, ou = smaller wide opening, ee = wide smile with a clear opening. Gates v30: same as v29.
KNOWN: aa is taller than the game: opening h/w about 0.41 vs f030's 0.30 (centre gap 0.147 m, jaw drop f=1.0), and the chin elongates a lot. One knob if the owner wants it closer: scale the aa jaw drop (e.g. x0.75). ee and ih look very similar (gap 0.068 vs 0.057 m), which fits the game only having opening levels. Still not built: ARKit-style keys (jawOpen, mouthFunnel/Pucker, smile/stretch); the reference suggests they are not needed for authenticity.

## Earlier (v29): real mouth shapes (owner agreed the proposal)
Current candidate: `03_model/output/moneybags_v29.vrm` (rig_v29.blend; v28 + `sculpt_visemes_v29.py`), in the bench slot. Only the oh / ou / ee / ih keys changed (117 / 117 / 117 / 108 vertices); aa, the blink keys and everything else are byte-for-byte the v28 values.
- Method: each key = Basis + f x (aa jaw drop) then a lip transform about the mouth (width squeeze `sx`, forward push `fy`, corner lift `dz`), weighted to the lip structure only (verts within 7.5 cm of the lip arcs / inner rings / corners; the face outline |x| > 0.22 is pinned so the silhouette does not notch). Parameters: oh f .55 sx .50 fy .05; ou f .28 sx .30 fy .07; ee f .10 sx 1.12 dz .03 fy -.01; ih f .18 sx 1.05 dz .012. aa unchanged (wide jaw drop).
- Seen in Warudo (frozen tracker, front camera aimed at the face, each key at 1.0): oh = round open O; ou = small puckered round mouth; ee = wide thin grin; ih = medium flatter mouth with teeth; aa unchanged. Blender renders: `03_model/output/evidence_v29/visemes_blender_v29.png`.
- NOT done / NOT checked: comparison against the game mouth frames side by side (f080 rounded O, f110 narrow E); how the tracker maps your mouth onto aa/ih/ou/ee/oh (live weights read as 0 when sampled; needs the owner talking while weights are read); ARKit-style extra keys (jawOpen, mouthFunnel, mouthPucker, mouthSmile L/R, mouthStretch L/R) were proposed and NOT built, because it is unknown whether this tracker setup drives them on a VRM; decide after the owner's live test. Rest mouth still shows a slight slit with the baked tongue.
- Gates v29 (`gates_v29/`): same as v28 (structure --expect-bones 21, eye_ray, spikes PASS; stretch_probe FAIL 1.738; others SKIP).

## Earlier (v28): bulging lids + shoulder stretch fixed (owner report after v25)
Current candidate: `03_model/output/moneybags_v28.vrm` (rig_v28.blend; chain v25 -> v27 neck weights -> v28 lids; v26 is an earlier neck attempt kept as evidence). In the bench slot.
- Bulge when blinking while the lids were closed: CAUSE reproduced in Warudo. blink, blinkLeft and blinkRight were three shape keys moving the SAME lid vertices; weights add (tracker/auto-blink send them together), so blink+L+R = 3x the open->closed travel, i.e. the lid shells were extrapolated far past the eyeball and flapped out in front of the face. FIX (`rebuild_lids_v28.py`): two independent lid sets per eye. Set B moves only with `blink` (both eyes), set S only with `blinkLeft` / `blinkRight`. Each key saturates at 1 (tracker clamps each weight), so keys can no longer overshoot; set S sits 0.4 mm outside set B so both closed together do not z-fight. Checked in Warudo with blink=blinkLeft=blinkRight=1 (the exact case that broke v25) from front and with the head turned: clean crease, no bulge, eyeball covered, monocle glass in front. In Blender: blink+L+R=3 gives the same visibility as blink=1; L=1 closes only the left eye (R only the right).
- Gap showing the eyeball when closed: the lid shells were cut at 35 deg from the X axis, narrower than the eyeball. Now 18 deg. Eyeball vertices visible when closed, from 15 directions (yaw +-50, pitch +-30): 1 of 145 on one eye (was 2), 0 on the other. Open-eye check from the front not repeated for 18 deg beyond the first capture (open eyes looked clean at v25's 35 deg; the 18 deg lids were seen closed only). Re-check open eyes at oblique angles.
- Shoulder stretch: 10 collar/shoulder-top vertices (|x| 0.18-0.27 m) were 100% neck (height-only rule in build_rig.py). `fix_neck_weights_v26.py --r0=0.15 --r1=0.20` (v27) moves neck weight outside r=0.15..0.20 m to chest. At a 40 deg neck yaw the shoulder-top vertices moved up to 0.094 m before and 0.0 m after; the neck column itself still turns. Longest edge ratio around them 2.06 -> 1.70. Seen in Warudo with the head turned: vest/collar/shoulders level, no smearing. Live-tracking confirmation by the owner: pending.
- Gates v28 (`gates_v28/`): structure(--expect-bones 21), eye_ray, spikes PASS; stretch_probe FAIL (max 1.738, was 1.904; generic Seed-san reference, unchanged decision); mouth_shells/vertex_compare SKIP.
- Warudo scene state: tracker Body Rotation Type was changed Inverted -> Normal this session (live only). The owner's camera was at pos (-0.0987, 1.0036, 2.9524), rot (3.22, 179.22, 0) and was restored to it.
- Tracker blink inputs: live `blink` was 1.0 while `blinkLeft`/`blinkRight` were ~0.07 (the Face Tracking blueprint contains a GENERATE_HEAD_&_EYES_MOTION node = auto blink that writes `blink`). With v28 it no longer matters that keys are combined.

## Older candidate text (v25)
`03_model/output/moneybags_v25.vrm` (git-ignored), blend `rig_v25.blend`, built by `_tools/build/rebuild_lids_v24.py` from rig_v23 with `--rc=0.0455 --ro=0.0455 --delta=70 --glassdz=0.012 --a0=35` (v24 = same without the normal fix; its lower lid lit dark olive in Warudo because the exported normals were the open-state ones). 21 humanoid bones, 5 materials, loaded in the bench slot (asset "Character" 52f88277).
- Eyelids: per eye an UPPER and a LOWER spherical shell (r 0.0455 about the eyeball centre, 378 verts per eye pair side, head-weighted). blink / blinkLeft / blinkRight rotate each shell 70 deg from open (hidden behind the skin rim) to closed (edges overlap 1.5 deg in the middle). Lid normals come from the closed shape. Texture: orange with a dark crease at the edge.
- Monocle glass: its 8 vertices moved 12 mm towards the camera (all keys) so the closed lid sits behind it; the gold ring is unchanged.
- In-Blender check (ray cast from front and +-15 deg, 5 blink values, in the report `03_model/output/lids_v25_report.json`): lids hidden when open except 11-18 corner vertices, closing is progressive (18 -> 53 -> 115 -> 173 -> 248 visible verts per eye), 0 lid vertices in front of the glass at any state.
- Seen in Warudo (close camera, frozen tracker): open eyes clean (no line above the eyes), blink 0.5 symmetric, blink 1.0 both lids meet in a crease, monocle glass in front. NOT seen: back view of the lid bulge, side views, f034/f036 side by side with the game frames, tracked (live) blinking.
- Gates v25 (`gates_v25/`): structure (--expect-bones 21), eye_ray, spikes PASS; stretch_probe FAIL (1.904, unchanged); mouth_shells/vertex_compare SKIP.

## Owner report 2026-12-21 (v23) and what was done
1. Eyelids: done in v24/v25 (above).
2. Body/shoulders moving against the head: NOT a mesh problem. The MediaPipe Tracker asset had `Body Rotation Type = Inverted` (intensity 0.5), which rotates the body opposite to the head. Changed to `Normal` in the live scene (not saved to disk). In Warudo: select "MediaPipe Tracker" > Body Rotation Type (None / Normal / Inverted / Custom); intensity is "Body Rotation Intensity" (0.5). Also set: Head Movement Intensity [2,2,2] (head translation doubles), Head Rotation Intensity [1,1,1], Body Movement Intensity 0.5. The scene has TWO Face Tracking and TWO Pose Tracking blueprints (orders 2/3 and 4/5), probably from running Setup Motion Capture twice; whether both are live and both point at this character was NOT checked. The owner has not yet confirmed the shoulder behaviour after the change.
3. Mouth shapes (reviewed in Warudo, `03_model/output/evidence_v23/mouth_shapes_warudo.png`, game reference `mouth_game_ref.png`): aa/oh/ou/ih/ee are all the same wide jaw drop at five heights (aa > oh > ou > ih > ee); none changes the mouth width, corners or roundness, so nothing like the game's rounded 'O' (f080) or narrow 'E' (f110) exists. The rest mouth shows a slight slit with the baked tongue. NOT changed yet: owner asked to review first. Proposed next step: sculpt real viseme keys (oh/ou narrower and rounder, ee wide and thin, ih medium), plus the ARKit-style keys the tracker can drive (jawOpen, mouthFunnel, mouthPucker, mouthSmile L/R, mouthStretch L/R); Warudo's face blueprint maps tracker blendshapes to the VRM clips.

`03_model/output/moneybags_v23.vrm` (git-ignored). VRM 1.0, 21 humanoid bones (jaw role unmapped, see v22), 5 materials. Loaded in the bench slot as `moneybags_v23.vrm`. v20 below is the previous candidate (22 bones). Old text: `moneybags_v20.vrm` (sha256 2c3a5886...), 1305 verts, 5 materials
(`tex2` body atlas, `tex1` monocle glass, `eye_sclera`, `eye_iris`, `eye_lid`). Blend: `rig_v20.blend`.
Fallback in Warudo's Characters folder: `moneybags_v18.vrm` (last build with painted eyes).

## Build chain (new file per step; every step is a script in `_tools/build/`, outputs in `03_model/output/`, git-ignored)
- v7 build_rig.py; v8 fix_winding_v8.py; v9-v14 hole/mouth fills (see each script's docstring); v15 cap_eye_sockets_v15.py; v16 cap_small_loops_v16.py (negative, same geometry as v15)
- v17 repair_v17.py: monocle glass (5 grey overlapping caps removed + 1 missing wedge), monocle rim and ear weights spine/neck -> head, 3 inside-out islands flipped (+X hand, brow, ear), 52 bad cap UVs re-derived. 919 verts unchanged.
- v18 mirror_x_v18.py: whole build was X-mirrored against the game; mirrored basis + all keys, L/R groups and blinkLeft/blinkRight swapped.
- v19 rebuild_eyes_v19.py: real eyeballs (R 0.037, iris cap 24 deg tilted 12 deg down), eye bones moved to the eyeball centres, one `eye_lid` dome per eye that slides down for `blink`/`blinkLeft`/`blinkRight`; old painted lens islands and 22 socket-floor faces deleted. 919 -> 1305 verts.
- v21 fix_wedges_jaw_v21.py: fills the outer-corner wedges of both eye-socket skin holes (2 triangles per eye, no new vertices; v19 had deleted the old socket floors) and re-orients the jaw bone to point up. The bone re-orientation did NOT change Warudo's jaw (still 10.29 deg at muscle 0), kept only as harmless.
- v22 unmap_jaw_v22.py: removes the humanoid `jaw` role (bone and weights stay). Warudo's humanoid zero holds a mapped jaw ~10 deg open (Jaw Close +1 closed it), so the default pose was agape; unmapped, the rest mouth is the closed smile of f008. Mouth shapes are shape keys, nothing needs the humanoid jaw.
- v23 mouth_keys_v23.py: oh/ou/ih/ee rebuilt as angle fractions (22/32, 14/32, 10/32, 7/32) of the aa delta. In v7..v22 their deltas were 0.39 / 0.54 / 0.89 / 1.70 m (aa 0.33) and ih collapsed the chin on the bench. Jaw-opening only: no lip pucker for ou/oh, no spread for ee; not compared with the game mouth set beyond opening size.
- v20 arms_v20.py: sleeves x1.3 about a fitted arm axis (ramp |x| 0.36 -> 0.48), applied to the basis and every shape key. Scale is a visual estimate (4th script argument).

## Warudo
- DEFAULT TEST SCENE: saved scene **"Moneybags Test Bench"** (`warudo_scene_open`). Studio key/fill/rim lights, grey ambient, 3 x 2.2 m wall ruler (10 cm grid, marks at 1.0/1.5/1.7/2.0 m), 3 x 3 m floor grid, character slot "Character 1" (29399e49...) at the origin = v20. Camera 1 (bc77a8de...) front view (0,1.15,4.4). Details: `05_warudo_test/CONTEXT.md`. To test another build: copy the VRM into `C:\Program Files (x86)\Steam\steamapps\common\Warudo\Warudo_Data\StreamingAssets\Characters\` under a NEW file name (Warudo caches by name) and repoint the slot with `warudo_asset_source`.
- Warudo's Characters folder holds only moneybags_v18.vrm and moneybags_v20.vrm; older builds were verified byte-identical to the repo copies and deleted. `Fishbowl Tuber` (the owner's scene) is untouched on disk.
- Bridge rules: lease `{"seconds":600}` only; tool_call args under `"arguments"`; re-read `scene_get` before touching anything; `warudo_resource_list type=Prop` crashes the MCP stdio server (no props installed) and a restarted client cannot take the dead client's lease until it expires.
- Evidence: `03_model/output/evidence_v17/` (mirror proof), `evidence_v20/` (blink, gaze, arms; git-ignored).

## Owner-reported items (original five)
1. Monocle glass: FIXED (v17). Seen in Warudo.
2. Monocle sinks in idle: FIXED (v17 weights). Owner confirmed in Warudo.
3. Texture artifacts + right-ear inner texture: FIXED (v17). 5 cap faces (1484,1486,1520,1533,1559) are flat single-colour patches (back of the vest); barely visible.
4. Right eyebrow: FIXED (v17, the +X brow was inside-out).
5. Arms too skinny: v20 scales sleeves 1.3x. Judged by eye against f008/f069/f288; the game also flares the elbows out in its pose, so a hands-on-hips pose still looks narrower. Needs the owner's eye.
Extra fixes this session: whole-build X mirror (v18), blink now matches the game (v19), Warudo Characters folder pruned.

## Gates on v20 (`03_model/output/gates_v20/`, git-ignored; exit 1)
| gate | result | note |
|---|---|---|
| structure | PASS | spec 1.0, 22 bones (v20); v23: run with `--expect-bones 21` (jaw role unmapped), 5 materials |
| spikes | PASS | |
| mouth_shells | SKIP | no mouth material (teeth accepted as texture-baked) |
| eye_ray | PASS | decision (a) applied: alpha-BLEND glass `tex1@0.0257` skipped, `eye_iris@0.0233` first on both eyes |
| stretch_probe | FAIL | max 1.904 vs Seed-san; not meaningful for Moneybags, left as is by owner decision |
| vertex_compare | SKIP | no --ref |
`04_export` check stays `fail` until the stretch reference exists and the monocle/eye_ray question is settled.

### eye_ray gate change (this session, owner approved: direction only)
`eye_ray.py` now takes the camera side from the file's VRM spec (env `VRM_SPEC`, set by `gates.py` from `--vrm-spec`): 0.0 -> ray from +Y, 1.0 -> ray from -Y. Unset or any other value fails closed. It previously always fired from +Y, so every VRM 1.0 file hit the back of the skull. Falsified: wrong spec (0.0 on a 1.0 file) FAIL, unset FAIL, v18 painted eyes (no sclera) FAIL, missing file exit 1, and a scratch control (v20 with the monocle glass faces deleted, not kept) PASS with iris first on both sides. The 0.x direction (+Y) is the old behaviour and was not re-tested on a 0.x file this session. The skip-alphaMode-BLEND-materials change was NOT made (owner only approved the direction).

### Bench results (this session, v23, Camera 1 close + front + back)
Tested in Warudo: eye wedges gone on both eyes; rest mouth closed smile; aa/ih/ou/ee/oh each at 1.0 open cleanly (no tearing); blink 0.5 clean next to the new cap triangles; back of the head solid; whole figure front view OK. Gates v23 (`03_model/output/gates_v23/`): structure/eye_ray/spikes PASS, mouth_shells SKIP, stretch_probe FAIL (1.904, same as v20), vertex_compare SKIP.
NOT tested: MediaPipe tracked blink/gaze/mouth (jaw role is unmapped now, so check whether tracked mouth still drives aa/ih), f134 half-closed eyes, f288 arm gesture, the large look-at turn with an open mouth (probably the old mapped-jaw offset; re-check), arm fullness vs owner screenshots, side views of the new eye cap triangles.

### Correction + second bench pass (v23)
- RESOLVED, no mystery driver: a freshly loaded v23 (copied as `moneybags_v23b.vrm`, read BEFORE any write) has every blendshape at 0 and the rest mouth is the closed smile of f008 (seen on the bench, close front camera). The earlier reading of `ih` = 1.0 with no override was stale renderer state left behind by blendshape override tests: `warudo_character_blendshape clear:true` removes the override but does NOT restore the weight on the mesh. Searching for a tracker/key-binding/lip-sync source was a wrong turn; nothing in the VRM, scene file, expressions, blueprints or tracking sets it.
- Consequence for the owner's 'mouth agape in the default pose' on v20: the v20 session ended with an `ih` override (v20 `ih` key moves verts 0.89 m, so it looked agape), and the stuck weight persisted. v22 (jaw unmapped) was not needed for that; v23's rebuilt keys are still a real fix (v20/v22 oh/ou/ih/ee were oversized).
- To end a mouth/blink test cleanly: set every tested shape to 0 with an override, then clear, then verify with `warudo_character_blendshapes`; or reload the character under a NEW file name.
- Re-done on v23 with `ih` pinned to 0 (each shape at 1.0, front close camera): aa widest, then oh, ou, ih, ee smallest, all clean, no tearing. f134 pairing (blink 0.6 + aa 0.3): lids and mouth close to the game frame. Look-at turn ~45 deg: head and eyes follow, mouth closed (the earlier wide-open mouth at a large turn was the stuck `ih` weight, not look-at or the jaw).
- f288: arm muscles (Arm Down-Up 0.1/0.25, Front-Back 0.9/0.6, Forearm Stretch -0.9/-0.8) give raised, flared elbows and bent forearms with clean sleeve/cuff deformation (no tearing); hands are lower than the game's chest/shoulder height, so NOT an exact match. Arm fullness vs owner screenshots: not tested.
- The jaw-role unmap (v22) was not what closed the mouth; probably unnecessary, harmless, not reverted. Re-test tracked mouth.
- Look-at fields cannot be read through `asset_fields`; `asset_patch` replies include before/after, use them to record originals (this scene: LookAtEnabled false, LookAtTarget null) and restore.
- Bench slot now loads `moneybags_v23b.vrm` (same bytes as v23).

### Bridge lessons (this session)
- `warudo_runtime_logs` crashed the MCP client (like Prop). A restarted client has a new owner id, so `lease_acquire` says LEASE_BUSY until the dead lease expires. Force it with the CLI: `npx.cmd --yes @studioraming/warudo-agent-bridge@latest lease release --owner <dead owner id from warudo_status>` (owner approved forcing), then `warudo_lease_acquire`.
- Calls in one tool_call batch with no dependencies may race; do set then capture in separate calls.

## Open decisions for the owner
1. RESOLVED (owner chose (a); gate edit committed): eye_ray skips alpha-BLEND materials, see `_tools/gates/eye_ray.py` docstring. Old text follows.  eye_ray vs the monocle glass. Options: (a) change the gate so alpha-BLEND materials do not count as occluders (small edit; the glass is see-through in the engine, but that is a rule change to a gate, so it needs a recorded reason); (b) leave the gate and record an exception for this character; (c) rebuild the monocle with a real clear-glass cutout so nothing sits in the ray (changes the look). Recommended: (a) with the reason written into the gate docstring and `characters/moneybags/rules.md`.
2. Stretch gate: a human-verified Moneybags reference VRM is needed (candidate: v20 itself once the owner signs off the look). Do NOT mark it passed before that. Seed-san (git-ignored, VRM Public License 1.0, credit "Seed-san model by VirtualCast, Inc.") is a generic reference only.
3. Arms: is 1.3x right? Send a marked screenshot of the bench against a game frame if not.

## Next steps (suggested order)
1. Resolve decision 1, re-run `python _tools/gates/gates.py 03_model/output/moneybags_v20.vrm --out 03_model/output/gates_v20 --vrm-spec 1.0 --expect-bones 22 --sclera-material eye_sclera --iris-material eye_iris --stretch-ref characters/moneybags/reference/Seed-san.vrm` (set `BLENDER`).
2. Warudo bench items still untested (mouth shapes and blink on v23 are done, see Bench results): MediaPipe tracked blink and gaze (the tracker is in the Fishbowl scene, not in the bench scene); f134 half-closed eyes during speech; f288 arm gesture pose; back view for every change.
3. Investigate: with a large look-at head turn (~40 deg) the mouth opened wide during the bench check. Likely jaw weights or the LookAt body weight; unverified.
4. Mouth interior (teeth/tongue are baked in the texture), brown/odd patch checks at blink 0.5, and the 5 flat cap faces are polish items.
5. When the look is signed off: promote v20 to the stretch reference, run the full gates, write `04_export/output/check.md`, then stage 05 checklist (`05_warudo_test/CONTEXT.md`).
6. Gate/stage files to keep in sync when anything changes: `_tools/README.md`, `characters/moneybags/rules.md`, `05_warudo_test/CONTEXT.md`, this file.

## Rules
No push unless asked. Commit at natural checkpoints (scripts and docs only). No game data or outputs committed (`03_model/output/**` is git-ignored). Do not edit `ps2_edb.py`. Do not change the stretch reference or gates to make a build pass (the one allowed gate change is the spec-direction fix above). New outputs get new filenames. Back up before edits. Temp scripts under the project path, deleted after. Warudo: lease 600 s, re-read the scene first.

## Game-frame reference
- f008 rest pose: closed smile, eyes open, monocle (viewer-left), hands on hips. f034 closed eyes; f036 half closed; f096 closed. f134 speech, open mouth with baked teeth, eyes half closed. f288 speech, arms gesturing. f069 full body.
