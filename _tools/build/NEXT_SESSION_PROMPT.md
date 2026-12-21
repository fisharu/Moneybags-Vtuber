# Prompt to start the next session (copy everything in the block)

```
Continue the Moneybags VTuber rig. Project: C:\Users\metal\Documents\AI Projects v2 ICM architecture\Moneybags Vtuber (branch main; push only when I ask).

Read first: _tools/build/NEXT_SESSION.md (start with "Status at a glance"), then 05_warudo_test/CONTEXT.md. Load the warudo-scene-control and ps2-mesh-to-vrm-avatar skills.

State: current candidate is 03_model/output/moneybags_v31.vrm (git-ignored; VRM 1.0, 21 bones). Gates on v31: structure, eye_ray, spikes PASS; stretch_probe FAIL against the generic Seed-san reference (left as is by owner decision); mouth_shells and vertex_compare SKIP. Stages 04/05 have no output and no verdict. The default Warudo scene is the saved scene "Moneybags Test Bench" (Character 1 slot = the build under test). The mouth keys were retuned against the game frames (v29-v31); the game has no round O or narrow E, so oh/ou differ only by opening level.

Rules: back up before edits and give new outputs new filenames; temp scripts go under the project path and are deleted after; never push without my explicit request; commit scripts and docs at natural checkpoints, never game data or 03_model/output; don't edit ps2_edb.py; don't change the stretch reference or gates to make a build pass. Warudo: lease {"seconds":600} only, tool_call args under "arguments", re-read scene_get before touching anything (I edit scenes myself), use a new file name per build in the Characters folder.

Start with: (1) my result from the head-nod / body-hump tracker change (live only: HeadMovementIntensity [2,2,0.5], BodyRotationDirection [0,1,0.5]), (2) my decisions on rule 7 (frame labels vs frames) and the ou forward push, (3) the untested items listed in NEXT_SESSION.md "Next steps" (tracked blink/gaze/mouth, lid back/side views, f288 hands, arm fullness). Verify each on the bench against the game frames before claiming it fixed, and report what you tested and what you didn't.

Open decisions for me: a human-approved Moneybags reference for the stretch gate (Seed-san is only a generic stand-in); rule 7; arm fullness.
```
