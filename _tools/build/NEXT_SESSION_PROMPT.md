# Prompt to start the next session (copy everything in the block)

```
Continue the Moneybags VTuber rig. Project: C:\Users\metal\Documents\AI Projects v2 ICM architecture\Moneybags Vtuber (branch main; local commits may be ahead of origin/main, push only when I ask).

Read first: _tools/build/NEXT_SESSION.md (state after v20, build chain, gate table, open decisions, next steps), then 05_warudo_test/CONTEXT.md. Load the warudo-scene-control and ps2-mesh-to-vrm-avatar skills.

State: current candidate is 03_model/output/moneybags_v20.vrm (git-ignored). The default Warudo test scene is the saved scene "Moneybags Test Bench" (open it with warudo_scene_open; Character 1 slot = v20). The original five items are fixed or addressed; the blink was rebuilt to match the game; eye_ray now follows --vrm-spec and finds the sclera/iris, and it fails only on the monocle eye because the gate counts the alpha-BLEND glass as an occluder.

Rules: back up before edits and give new outputs new filenames; temp scripts go under the project path and are deleted after; never push without my explicit request; commit scripts and docs at natural checkpoints, never game data or 03_model/output; don't edit ps2_edb.py; don't change the stretch reference or gates to make a build pass. Warudo: lease {"seconds":600} only, tool_call args under "arguments", re-read scene_get before touching anything (I edit scenes myself), check Characters-folder file names before reloading (use a new file name per build).

Start with: (1) my decision on the monocle glass vs eye_ray (options a/b/c in NEXT_SESSION.md; I will tell you which), (2) the untested Warudo bench items (mouth shapes, f134 half-closed eyes, f288 arm gesture, back views, the odd wide-open mouth at a large look-at turn), (3) arm fullness against my marked screenshots if I send them. Verify each on the bench against the game frames before claiming it fixed, and report what you tested and what you didn't.

Open decisions for me: how to handle the monocle/eye_ray conflict; a human-verified Moneybags reference for the stretch gate (not yet; leave the stretch gate as is).
```
