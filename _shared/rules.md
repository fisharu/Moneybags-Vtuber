# Generic rules

These apply to every character and every run. Character-specific rules live in `characters/<name>/rules.md`. A rule that names a character, a game, a file path, or a destination does not belong here.

1. **Game sources are read-only.** Work from `sources/` through the extraction tools; never edit a source.
2. **Extracted game data is never committed or redistributed.** Captures and extracted assets stay outside git.
3. **Back up before a large edit.** Copy the file to `_backups/` (or the stage's `output/` backup) with a label, then edit a copy.
4. **Revert first.** If a change degrades the output, revert before trying something else.
5. **Never key logic on polygon or vertex indices.** They shift between builds; select by geometry or by name.
6. **Every build ends at the gate runner.** It fails closed and reports real numbers. Do not report "should be fine."
7. **Blender viewport for geometry judgements.** Headless renders are for bulk runs and pixel-exact passes, not for deciding where geometry sits. A headless render is not acceptance.
8. **One writer at a time** for any `.blend`, `.glb`, or `.vrm`. Work on a candidate copy, not the approved file.
9. **Overwrite nothing that is pinned.** A baseline is pinned by hash; if the hash moves, stop and explain.
10. **The user tests in the destination app.** Prefer an honest "that didn't work" over optimism.
11. **Keep the pipeline generic.** No character-specific code, no hardcoded output paths. Paths come from the stage contract or the character folder.
12. **Gates fail closed and are not waived by default.** A gate with no reference cannot judge and fails. A known failure can be accepted only by the owner, written into `check.md` with the reason.
13. **Check each gate with a known-bad input.** A gate that has only passed good input has not been tested.
14. **State the evidence.** Every claim names which check, measurement or viewing produced it, and says "not tested" when it wasn't.
