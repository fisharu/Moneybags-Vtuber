# Setup questionnaire - configure the factory once

Answers get written into `_shared/` (generic) or `characters/<name>/` (character-only). Every future run reads them; no run should re-ask them.

Status: answered 2026-12-19 by the owner, except where marked "to confirm".

1. **Who is this workspace for, and what does a finished deliverable look like?** For now the owner runs it alone. A finished deliverable is one VRM 1.0 avatar per character, whose `04_export/output/check.md` starts with `pass` and whose `05_warudo_test/output/check.md` records a passing test by the owner in Warudo. Goes to `_shared/definition-of-done.md`.
2. **Voice and tone:** not applicable to avatar production. Skipped.
3. **Hard constraints that never bend:** confirmed. See `_shared/rules.md` (generic) and `characters/moneybags/rules.md` (character).
4. **What does someone always check before anything ships?**
   - The owner tests in Warudo (stage 05). This is the only check that is a person; the owner does it.
   - Every gate runs and must pass. A failing gate stops the stage. Nothing is waived by default.
   - Stretch: human-controlled (owner decision 2026-12-21). `stretch_probe` is still run and its numbers are reported, but the owner judges skinning stretch by eye in Warudo (stage 05 item 5, extremes) and records the verdict in `check.md`. No automated pass is required, and no reference VRM is needed.
   - Known-bad input: each gate is run once on a known-bad file to confirm it writes `fail:` (to confirm when the first gate run happens).
5. **What already exists that runs should reuse?** The guides in `_shared/guides/`, the frames in `01_capture/`, and the gate scripts in `_tools/gates/` (ported). The old project's baseline files are not reused.

## Decisions recorded from this questionnaire
- Stage 05 tester: the owner, for now.
- Gate failures: no waiver. A fail stops the run. If the owner ever accepts a known failure, it is written into `check.md` with the reason; that is an owner decision, not a silent pass.
- Stretch: owner-judged, no approved reference VRM needed. `characters/moneybags/reference/Seed-san.vrm` (generic, not committed) is only the probe input.
