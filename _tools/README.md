# _tools - scripts the stages call

## Ported
- `gates/gates.py`: fail-closed gate runner for 04_export. Writes `gate_report.md` and `check.md`.
- `gates/check_vrm.py`: structural VRM 0.x/1.0 check. No default bone count; pass `--expect-bones`.
- `gates/eye_ray.py`, `gates/spikes.py`, `gates/mouth_shells.py`, `gates/vertex_compare.py`: Blender gates, run with `BLENDER` set.
- `gates/stretch_probe.py`: skinning stretch gate. Needs `STRETCH_REF` (an approved VRM). With no reference it fails closed.

## Not ported
- Old `gates.py` baseline pinning (`Data/baseline.json`, `--check-baseline`): dropped, because gate baselines are not baselines.
- Old `check_vrm0.py` wrapper: folded into `gates.py` via `--vrm-spec 0.0`.

## Planned
- Blender build and export scripts for 03_model and 04_export.
- `links.py` (ICM link checker, from the icm-architect skill).
