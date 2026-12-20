# Next session: Moneybags rig, state after v7 (commit 1e97441, local only)
Latest build: 03_model/output/moneybags_v7.vrm (git-ignored). Rebuild: blender -b 03_model/output/stage1_v5.blend --python _tools/build/build_rig.py -- <abs rig.blend> <abs out.vrm>
Open items, in order:
1. Leftover missing/inverted triangles: left cheek/brow, chin front, torso bottom, hands. Plan: use UV winding as a second opinion for face orientation instead of island-centroid; check concave parts.
2. Re-test blink + aa/oh/ou/ih/ee + look-at on v7 in the Warudo bench (05_warudo_test/CONTEXT.md).
3. Compare v7 against game frames f008, f034, f069, f134, f288 (01_capture/output/frames).
4. Mouth wedge strips at the lip edge; body holes/stray wedges.
5. Stretch gate needs an approved reference VRM (not supplied; fails closed).
Rules: no push; do not commit game data/outputs; don't edit ps2_edb.py; new outputs get new filenames; back up before edits; temp scripts under the project path and deleted after.
Warudo: lease max 600 s, acquire with {"seconds":600} only; tool_call args go under "arguments". Scene has disabled test characters (TEST, v5, v6) and an enabled "Moneybags v7" at the origin plus Bench Fill Light.
