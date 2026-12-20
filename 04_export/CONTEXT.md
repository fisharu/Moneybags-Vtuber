# 04_export - export VRM 1.0 and run the gates

One job: export the candidate to VRM 1.0 and run the gate runner on it.

## Inputs
- Working (this run): `../03_model/output/candidate.blend` (and its check)
- Reference (every run): `../_shared/rules.md`
- Reference (every run): `../characters/moneybags/rules.md`

Do NOT load: the other stages' outputs beyond their check files.

## Process
1. If `03_model/output/check.md` does not start with `pass`, stop and say so.
2. Export the glb from the candidate, then package it as VRM 1.0.
3. Run the gate runner: `python _tools/gates/gates.py <vrm file> --out output --vrm-spec 1.0 --expect-bones <N> --stretch-ref <approved vrm>`. Report the real numbers. `--expect-bones` and `--stretch-ref` come from `characters/moneybags/rules.md`; the first approved candidate sets the stretch reference.
4. If a gate fails, stop. Do not tune around it here.

## Outputs
- `output/<name>.vrm` (VRM 1.0)
- `output/gate_report.md` (the runner's real output)
- `output/check.md` (first line `pass` or `fail: <why>`, written from the gate result)

## Check
`_tools/gates.py` decides. Its exit code sets the first line of `check.md`.
