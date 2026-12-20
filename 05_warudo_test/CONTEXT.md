# 05_warudo_test - test in Warudo and record the result

One job: load the exported VRM in Warudo, test it, and record what happened.

## Inputs
- Working (this run): `../04_export/output/<name>.vrm` and `../04_export/output/check.md`
- Reference (every run): `../_shared/rules.md`
- Reference (every run): `../characters/moneybags/rules.md`

Do NOT load: earlier stages' working files.

## Process
1. If `04_export/output/check.md` does not start with `pass`, stop and say so.
2. Load the VRM in Warudo and go through the checklist below, in order.
3. For each item, record pass or fail in `output/test_notes.md`. For any failure, save an annotated screenshot and describe it in one line.

## Checklist (all six must pass)
1. **Loads:** the VRM imports into Warudo with no errors.
2. **Mouth:** each mouth shape moves as the set in `02_references/output/mouth_reference_set.md` shows, with no shape stuck or tearing.
3. **Blink:** both eyes blink together, and the eyes don't drift.
4. **Gaze:** the eyes follow the target by whatever method the build uses (see `characters/moneybags/rules.md` rule 2), with no drift or tearing.
5. **Body tracking:** head, arms, torso, and legs follow your movements with no visible tearing or spiking. Check the extremes, not just the neutral pose.
6. **Notes:** every failure has a screenshot and a one-line description.

## Outputs
- `output/test_notes.md` (each checklist item, its result, and the screenshot paths)
- `output/check.md` (first line `pass` or `fail: <which item>`)

## Check
The owner tests in Warudo and writes the verdict in `output/check.md`. Honest results are recorded, including failures. If any item fails, the verdict is `fail`, and the run stops here.

## Test bench (bridge-driven)
Disable other characters (warudo_asset_enabled false), put the build at (0,0,0), add a DirectionalLight (typeId 8aa033fb-9386-4d04-bec1-2ec67028f326) rotated (15,180,0), camera front (0,1.1,1.3)->(0,1.1,0), back (0,1.0,-1.6). Lease max 600 s. Copy the VRM to Warudo StreamingAssets/Characters, then asset_add with source character://data/Characters/<file>.vrm. Test blendshapes with warudo_character_blendshape; look-at via asset_patch LookAt* fields.
