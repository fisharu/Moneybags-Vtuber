# _tools - scripts the stages call

Scripts are ported from the old project only when useful, then rewritten to fit ICM: generic paths, no character names, and a stage contract that names the command.

Status: none ported yet. Planned:
- `gates.py`: the fail-closed gate runner for 04_export. Needs a rewrite to take paths from arguments.
- Blender build and export scripts for 03_model and 04_export.
- `links.py` (ICM link checker, from the icm-architect skill).
