# Prompt to start the next session (copy everything in the block)

```
Continue the Moneybags VTuber rig. Project: C:\Users\metal\Documents\AI Projects v2 ICM architecture\Moneybags Vtuber (branch main; push only when I ask).

Read first: _tools/build/NEXT_SESSION.md (State, then To do), then 05_warudo_test/CONTEXT.md. Load the warudo-scene-control and ps2-mesh-to-vrm-avatar skills.

State: current candidate is 03_model/output/moneybags_v31.vrm (git-ignored; VRM 1.0, 21 bones). Gates: structure, eye_ray, spikes PASS; stretch_probe reported but human-controlled (I judge stretch; no reference VRM needed). Lids and shoulders are confirmed good. Default Warudo scene: the saved scene "Moneybags Test Bench".

Rules: back up before edits and give new outputs new filenames; temp scripts go under the project path and are deleted after; never push without my explicit request; commit scripts and docs at natural checkpoints, never game data or 03_model/output; don't edit ps2_edb.py; don't change the stretch reference or gates to make a build pass. Warudo: lease {"seconds":600} only, tool_call args under "arguments", re-read scene_get before touching anything (I edit scenes myself), use a new file name per build in the Characters folder.

Start with the "To do" list in NEXT_SESSION.md: (1) tracked blink/gaze/mouth with my face, (2) eyebrow tracking (no brow keys exist yet), (3) arms and hand tracking, (4) the head-nod tracker fix I have not re-checked, (5) which frames I pick for rounded O / narrow E. Verify each on the bench against the game frames before claiming it fixed, and report what you tested and what you didn't.
```
