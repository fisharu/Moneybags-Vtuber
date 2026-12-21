# _tools - scripts the stages call

## Ported
- `gates/gates.py`: fail-closed gate runner for 04_export. Writes `gate_report.md` and `check.md`.
- `gates/check_vrm.py`: structural VRM 0.x/1.0 check. No default bone count; pass `--expect-bones`.
- `gates/eye_ray.py`: needs `SCLERA_MATERIAL`, `IRIS_MATERIAL` and `VRM_SPEC` (gates.py sets all three; a missing one fails closed). The ray starts on the side the spec faces: 0.0 -> +Y, 1.0 -> -Y. Alpha-BLEND materials (the monocle glass `tex1`) are skipped and each skip is printed (owner decision (a), v20 session); OPAQUE/MASK still occlude (falsified with the glass set OPAQUE: FAIL).
- `gates/spikes.py`, `gates/mouth_shells.py`, `gates/vertex_compare.py`: Blender gates, run with `BLENDER` set.
- `gates/stretch_probe.py`: skinning stretch probe. Needs `STRETCH_REF` (any VRM to compare against; with none it fails closed). Stretch is human-controlled for Moneybags: the numbers are reported, the owner judges by eye (rules.md rule 8).

## Not ported
- Old `gates.py` baseline pinning (`Data/baseline.json`, `--check-baseline`): dropped, because gate baselines are not baselines.
- Old `check_vrm0.py` wrapper: folded into `gates.py` via `--vrm-spec 0.0`.

## Build scripts (`build/`, run with `blender -b <in.blend> --python <script> -- <out.blend> <out.vrm> <report.json>`)
- Chain v7-v31 is listed in `build/NEXT_SESSION.md` (script per step, new file per step). Newest: `rebuild_lids_v28.py` (independent lid sets per blink key), `fix_neck_weights_v26.py` (shoulder weights, used for v27), `sculpt_visemes_v29.py` / `_v30.py` / `_v31.py` (mouth shapes; v31 runs on rig_v29, takes `--aa_scale` and `--ou_fy`), plus earlier `repair_v17.py`, `mirror_x_v18.py`, `rebuild_eyes_v19.py`, `arms_v20.py` (4th arg = sleeve scale), `unmap_jaw_v22.py`, `mouth_keys_v23.py`.
- `build/render_views.py`, `build/render_visemes.py`, `build/pose_jaw.py`: evidence renders and jaw probes.
- `build/make_bench_images.py <Warudo Images dir>`: writes the wall ruler and floor grid images used by the Warudo scene "Moneybags Test Bench".
- `build/NEXT_SESSION_PROMPT.md`: copy/paste prompt to start the next session.

## Planned
- Blender build and export scripts for 03_model and 04_export.
- `links.py` (ICM link checker, from the icm-architect skill).
