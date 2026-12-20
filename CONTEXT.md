# Pipeline: game mesh to checked VRM avatar

One job: take one character from a game capture to a VRM 1.0 avatar that a person has tested in Warudo.

## Stages

| # | Folder | Job | Check |
|---|---|---|---|
| 01 | `01_capture/` | collect source frames and the source model | a person confirms the set is complete and clean |
| 02 | `02_references/` | pick mouth and expression frames, with dialogue timing | a person approves the picks |
| 03 | `03_model/` | build the mouth and rig from the picks | a Blender viewport review (per the rules) |
| 04 | `04_export/` | export VRM 1.0 and run the gates | `_tools/gates` writes `check.md`: `pass` or `fail: <why>` |
| 05 | `05_warudo_test/` | test in Warudo and record the result | a person tests in Warudo and records the outcome |

## Status

Status lives on disk. A stage is done when its `output/` holds its artifacts and its check has passed (`check.md` starts with `pass`, or a person has signed off in the stage's notes).

## Shared inputs

- Generic rules: `_shared/rules.md`
- Character rules: `characters/<name>/rules.md`
- Guides (factory): `_shared/guides/`
