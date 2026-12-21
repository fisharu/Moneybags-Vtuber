# Moneybags: character rules

Applies only to the Moneybags character. Generic rules are in `_shared/rules.md`.

1. **Destination is VRM 1.0.** Warudo loads 1.0. A 0.x build is produced only when VSeeFace is the destination (VSeeFace v1.13.38c rejects 1.0).
2. **Goal: the most authentic look to the original PS2 hardware.** Eye, mouth and face method are chosen by what reproduces the game's look (stepped UV/texture swaps, painted features, the game's own geometry and texels), not by a prior rule. Eye bones, blendshapes, UV swaps and jaw bones are all allowed. Pick by evidence against the reference frames; the old "blendshapes only, no eye bones" rule is removed.
3. **Source:** the Spyro: A Hero's Tail (USA) PS2 disc, at `sources/Spyro - A Hero's Tail (USA).iso`, read-only.
4. **Mouth approach:** open. The game itself uses stepped texture/UV swaps plus jaw motion (see `_shared/guides/01_moneybags_warudo_guide/`), so test that route first. The earlier captured-frame decision is a candidate, not a requirement.
5. **Gate baselines are not references.** The user has said they are not baselines. Do not use them as references.
6. **Reference frames:** captured game frames are in `01_capture/output/`. The mouth reference set is `02_references/output/`.
7. **Frame labels:** closed 070, wide open 030, rounded O 080, narrow E 110 (user-approved). FINDING (v30/v31 review, owner to decide, label not changed; candidate frames in the next sentence): f080 shows a thin slit along the lower lip and f110 a nearly closed line, so the frames do not show a rounded O or a narrow E. A search of 140 frames found only wide crescent mouths that differ in opening level. Full scan of all 447 frames (mouth-crop contact sheets, every frame looked at): no round or pursed mouth exists. Closest to "O": f131, f133 (head turned, opening clearly narrower than the muzzle, oval), f164, f165 (short oval under the nose), f376 (small, head turned). Closest to "E": f124, f127, f286, f288, f380 (wide thin opening with the upper teeth row showing). Sheets: `03_model/output/evidence_v31/frames_oh_scan_picks.png`, `frames_ee_scan_picks.png`. 113 frames are closed smiles (f000-019, f070-076, f106-112, f248-251, f291-298, f334-340, f351-364, f407-445); f000 is black and f446 a different scene. Rig v29-v31 mouth shapes follow the frames (oh/ou/ee/ih separated by opening level).
8. **Stretch is human-controlled (owner decision 2026-12-21).** No automated pass is required and no approved Moneybags reference is needed. `_tools/gates` still runs `stretch_probe` against `characters/moneybags/reference/Seed-san.vrm` (generic VirtualCast model, git-ignored, credit "Seed-san model by VirtualCast, Inc.") and reports the numbers (v31: max 1.738), but the owner judges stretch by eye in Warudo and records the verdict in `check.md`.
9. **Stage 05 tester:** the owner.
10. **Eye material names** (for `eye_ray`): sclera `eye_sclera`, iris `eye_iris`. Confirmed on the Moneybags v20 build (materials eye_sclera, eye_iris, plus eye_lid for the sliding eyelids; made by `_tools/build/rebuild_eyes_v19.py`).

## Eye gate notes (added after v20)
- eye_ray direction follows `--vrm-spec` (0.0 faces +Y, 1.0 faces -Y). Moneybags ships VRM 1.0.
- The viewer-left eye (the monocle eye) sits behind the alpha-BLEND `tex1` glass. Owner decision (a): `eye_ray` skips alpha-BLEND materials (printing each skip) because they are see-through in the engine. OPAQUE/MASK materials still occlude. Checked: v20 PASS (glass skipped at 0.0257, iris first at 0.0233), v20 with `tex1` set OPAQUE FAIL, v18 (no sclera) FAIL.
- Eyes: `eye_sclera`, `eye_iris`, `eye_lid` (sliding lid, driven by blink / blinkLeft / blinkRight). Gaze is by eye bones (bone gaze, no look blendshapes), `characters/moneybags/rules.md` rule 2 applies.
