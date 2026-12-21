# Moneybags: character rules

Applies only to the Moneybags character. Generic rules are in `_shared/rules.md`.

1. **Destination is VRM 1.0.** Warudo loads 1.0. A 0.x build is produced only when VSeeFace is the destination (VSeeFace v1.13.38c rejects 1.0).
2. **Goal: the most authentic look to the original PS2 hardware.** Eye, mouth and face method are chosen by what reproduces the game's look (stepped UV/texture swaps, painted features, the game's own geometry and texels), not by a prior rule. Eye bones, blendshapes, UV swaps and jaw bones are all allowed. Pick by evidence against the reference frames; the old "blendshapes only, no eye bones" rule is removed.
3. **Source:** the Spyro: A Hero's Tail (USA) PS2 disc, at `sources/Spyro - A Hero's Tail (USA).iso`, read-only.
4. **Mouth approach:** open. The game itself uses stepped texture/UV swaps plus jaw motion (see `_shared/guides/01_moneybags_warudo_guide/`), so test that route first. The earlier captured-frame decision is a candidate, not a requirement.
5. **Gate baselines are not references.** The user has said they are not baselines. Do not use them as references.
6. **Reference frames:** captured game frames are in `01_capture/output/`. The mouth reference set is `02_references/output/`.
7. **Frame labels:** closed 070, wide open 030, rounded O 080, narrow E 110 (user-approved).
8. **Stretch reference:** a separate reference VRM, supplied by the owner, at `characters/moneybags/reference/` (git-ignored). Not the candidate under test. Status: not yet supplied, so the stretch gate fails closed until it is.
9. **Stage 05 tester:** the owner.
10. **Eye material names** (for `eye_ray`): sclera `eye_sclera`, iris `eye_iris`. Confirmed on the Moneybags v20 build (materials eye_sclera, eye_iris, plus eye_lid for the sliding eyelids; made by `_tools/build/rebuild_eyes_v19.py`).

## Eye gate notes (added after v20)
- eye_ray direction follows `--vrm-spec` (0.0 faces +Y, 1.0 faces -Y). Moneybags ships VRM 1.0.
- The viewer-left eye (the monocle eye) sits behind the alpha-BLEND `tex1` glass; the gate counts it as an occluder, so eye_ray FAILS on that eye even though the eye is visible. Open owner decision (see `_tools/build/NEXT_SESSION.md`): change the gate to skip BLEND materials with a recorded reason, record an exception, or rebuild the glass. Nothing was changed to make it pass.
- Eyes: `eye_sclera`, `eye_iris`, `eye_lid` (sliding lid, driven by blink / blinkLeft / blinkRight). Gaze is by eye bones (bone gaze, no look blendshapes), `characters/moneybags/rules.md` rule 2 applies.
