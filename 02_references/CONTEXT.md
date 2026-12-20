# 02_references - pick mouth and expression frames

One job: choose the reference frames for the mouth and expression shapes, with dialogue timing.

## Inputs
- Working (this run): `../01_capture/output/frames/`
- Working (this run): `../01_capture/output/manifest.md`
- Reference (every run): `../_shared/rules.md`
- Reference (every run): `../characters/moneybags/rules.md`

Do NOT load: `03_model/`, the gate baselines, or other characters.

## Process
1. If the frames folder is missing or empty, stop and say which.
2. Read the dialogue in full-size frames and note the word-to-frame timing in `output/timing.md`.
3. Make contact sheets of candidate frames and let a person choose the shapes.
4. Write the picks to `output/mouth_reference_set.md` with frame numbers and shape labels.

## Outputs
- `output/timing.md`
- `output/mouth_reference_set.md`
- `output/picks/` (copies of the picked frames at full resolution)

## Check
A person confirms the picks against the contact sheets and the timing. Recorded in `output/check.md`.
