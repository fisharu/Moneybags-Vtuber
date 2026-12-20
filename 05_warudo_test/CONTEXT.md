# 05_warudo_test - test in Warudo and record the result

One job: load the exported VRM in Warudo, test it, and record what happened.

## Inputs
- Working (this run): `../04_export/output/<name>.vrm` and `../04_export/output/check.md`
- Reference (every run): `../_shared/rules.md`
- Reference (every run): `../characters/moneybags/rules.md`

Do NOT load: earlier stages' working files.

## Process
1. If `04_export/output/check.md` does not start with `pass`, stop and say so.
2. Load the VRM in Warudo and test: mouth, blink, gaze, body tracking.
3. Record each result with annotated screenshots where something is wrong.

## Outputs
- `output/test_notes.md` (each test, its result, and the screenshot path)
- `output/check.md` (first line `pass` or `fail: <why>`)

## Check
A person tests in Warudo and writes the verdict in `output/check.md`. Honest results are recorded, including failures.
