# 03_model - build the mouth and rig from the picks

One job: build the mouth and rig for the character from the approved reference picks.

## Inputs
- Working (this run): `../02_references/output/mouth_reference_set.md`
- Working (this run): `../02_references/output/picks/`
- Working (this run): `../01_capture/output/source_model/`
- Reference (every run): `../_shared/rules.md`
- Reference (every run): `../characters/moneybags/rules.md`

Do NOT load: `04_export/` or any prior run's blend file except the backed-up source.

## Process
1. Back up the source blend, then work on a candidate copy.
2. Check the mouth-band UVs against the texture: the band must sit inside the region the mouth uses. Record the finding in `output/uv_check.md`.
3. Build the mouth shapes from the picks (UV remap or texture work, as chosen by the person).
4. Review in the Blender viewport. Record what was seen, not what was expected.

## Outputs
- `output/candidate.blend` (the working candidate)
- `output/uv_check.md`
- `output/viewport_notes.md`

## Run status (Moneybags)
The working candidate is versioned, not a single `candidate.blend`: `output/rig_vN.blend` and `output/moneybags_vN.vrm`, each built by one script in `_tools/build/` (chain in `_tools/build/NEXT_SESSION.md`). Latest: v31. Viewport and Warudo bench notes are in `NEXT_SESSION.md` and `05_warudo_test/CONTEXT.md`; `output/check.md` and `output/viewport_notes.md` were never written, so this stage has no formal sign-off.

## Check
A person reviews the viewport notes and the candidate. Recorded in `output/check.md`.
