# 01_capture - collect source frames and the source model

One job: collect the game frames and the source model for one character.

## Inputs
- Working (this run): `../sources/Spyro - A Hero's Tail (USA).iso` (read through extraction tools only)
- Reference (every run): `../_shared/rules.md`
- Reference (every run): `../characters/moneybags/rules.md`

Do NOT load: `02_references/`, `03_model/`, prior runs, or the whole `_shared/guides/`.

## Process
1. If the source ISO is missing, stop and say so.
2. Capture the cutscene frames in order (frame-step with a keypress watcher). Crop to the game area.
3. Extract the source model from the ISO. Write it to `output/`.
4. List what is present and what is missing.

## Outputs
- `output/frames/frame_NNN.png` (the captured frames)
- `output/source_model/` (extracted meshes and textures)
- `output/manifest.md` (frame count, crop size, notes on missing frames)

## Check
A person reviews the frame set and the manifest, then records pass or fail in `output/check.md`. Frames from scene transitions are discarded by the person, not the script.
