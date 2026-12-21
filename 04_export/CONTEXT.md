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
3. Run the gate runner: `python _tools/gates/gates.py <vrm file> --out output --vrm-spec 1.0 --expect-bones <N> --stretch-ref <probe input vrm>`. Report the real numbers. `--expect-bones` and `--stretch-ref` come from `characters/moneybags/rules.md`. Stretch is human-controlled (rule 8): `stretch_probe` runs and is reported, but the owner judges it by eye and records the verdict in `check.md`; the runner itself still exits non-zero while it reports FAIL.
4. If a gate other than `stretch_probe` fails, stop. Do not tune around it here.
5. Copy the build into `output/`, together with `gate_report.md`, and write `output/check.md`. The gated automated checks are structure (bone count, materials, VRM 1.0), eye_ray, spikes, mouth_shells and vertex_compare (the last two SKIP when the build has no mouth material or no `--ref`).

## Outputs
- `output/<name>.vrm` (VRM 1.0)
- `output/gate_report.md` (the runner's real output)
- `output/check.md` (first line `pass` or `fail: <why>`, written from the gate result)

## Run status (Moneybags)
Gates have been run on every candidate from v15 into `../03_model/output/gates_vNN/` (not into `output/` here). Latest: v31, structure / eye_ray / spikes PASS, stretch_probe FAIL (probe against the generic Seed-san file; owner judges stretch by eye). Nothing has been copied into `output/` and no `output/check.md` exists, so this stage has no recorded verdict even though v31 exports and opens in Warudo.

## Check
`_tools/gates.py` decides. Its exit code sets the first line of `check.md`.
