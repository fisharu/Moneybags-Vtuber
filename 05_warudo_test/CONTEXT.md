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


## Default test scene: "Moneybags Test Bench" (saved Warudo scene)
Open it first: `warudo_scene_open` name "Moneybags Test Bench" (a recovery snapshot of the current scene is taken). Contents:
- Character slot "Character 1" (29399e49...) at the origin; repoint it with `warudo_asset_source` to the build under test (last loaded: the v31 build, `moneybags_v31.vrm`; v20 was the original). Do not add a second character.
- Lighting: key "Directional Light" (40,205,0) intensity 1.1 with soft shadows; "Bench Fill Light" (20,145,0) 0.45; "Bench Rim Light" (25,0,0) 0.7; neutral grey ambient (Color source 0.55,0.57,0.62).
- Scale: "Bench Wall Ruler" screen 3.0 x 2.2 m at (0,1.1,-0.6): 10 cm grid, ruler on the left, dashed lines at 1.0 / 1.5 / 1.7 (adult reference) / 2.0 m. "Bench Floor Grid" 3 x 3 m flat at y=0.002, 10 cm grid, origin ring at the feet, FRONT label.
- Camera 1: front (0,1.15,4.4) looking at (0,0.9,0): whole figure, wall and floor in one view. Close views: use the poses in the Test bench section above (the character is at the origin, so those coordinates still apply; keep camera z >= 0.7 so it stays in front of the wall).
- Screen PIXEL_SIZE is 1 unit = 1 cm (not 1 mm or 1 px): wall [300,220], floor [300,300]. Images are written by `_tools/build/make_bench_images.py` into Warudo_Data/StreamingAssets/Images.
- The Warudo scene file itself lives in Warudo's Scenes folder, outside this repo.

## Current status (v31 on the bench; handoff: `_tools/build/NEXT_SESSION.md`)
Checklist NOT passed; `04_export/output/check.md` does not exist (stretch is owner-judged, see rules.md rule 8). Seen on the bench (frozen tracker): lids correct and matching the game (owner, after v28), shoulders fixed (owner, v27+), mouth keys aa/oh/ou/ee/ih at 1.0 (v31), head nod with clean neck weights.
Owner-reported fixed, not yet re-checked live: head-nod / body-hump (tracker `HeadMovementIntensity` [2,2,0.5], `BodyRotationDirection` [0,1,0.5], set live in the scene, not saved to disk). The scene has two enabled pairs of Face/Pose Tracking blueprints (orders 2/3 and 4/5).
Still to test: tracked blink / gaze / mouth with the owner's face (checklist items 2-4), eyebrow tracking (no brow keys exist yet), arm/hand tracking (f288 hands were below the game's height in a posed test; arm fullness), body tracking extremes (item 5).
