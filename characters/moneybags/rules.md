# Moneybags: character rules

Applies only to the Moneybags character. Generic rules are in `_shared/rules.md`.

1. **Destination is VRM 1.0.** Warudo loads 1.0. A 0.x build is produced only when VSeeFace is the destination (VSeeFace v1.13.38c rejects 1.0).
2. **Gaze uses blendshapes, with no eye bones.**
3. **Source:** the Spyro: A Hero's Tail (USA) PS2 disc, at `sources/Spyro - A Hero's Tail (USA).iso`, read-only.
4. **Mouth approach:** the captured-frame route (game pixels, not redrawn). Status: approved by the user, not yet built.
5. **Gate baselines are not references.** The user has said they are not baselines. Do not use them as references.
6. **Reference frames:** captured game frames are in `01_capture/output/`. The mouth reference set is `02_references/output/`.
7. **Frame labels:** closed 070, wide open 030, rounded O 080, narrow E 110 (user-approved).
8. **Stretch reference:** a separate reference VRM, supplied by the owner, at `characters/moneybags/reference/` (git-ignored). Not the candidate under test. Status: not yet supplied, so the stretch gate fails closed until it is.
9. **Stage 05 tester:** the owner.
10. **Eye material names** (for `eye_ray`): sclera `eye_sclera`, iris `eye_iris`. Read from the old project's test fixture, not yet confirmed on a Moneybags build; confirm on the first candidate.
