# Setup questionnaire - configure the factory once

Answers get written into `_shared/` (generic) or `characters/<name>/` (character-only). Every future run reads them; no run should re-ask them.

Status: not yet answered in the new workspace. The answers from earlier conversations are recorded in `characters/moneybags/rules.md`. Confirm or correct them here.

1. Who is this workspace for, and what should a finished deliverable look like? (becomes `_shared/definition-of-done.md`)
2. Voice and tone: not applicable to avatar production. Skip unless you add documentation work later.
3. Hard constraints that never bend: already in `_shared/rules.md` and `characters/moneybags/rules.md`. Confirm.
4. What does someone always check before anything ships? (the stage checks in `CONTEXT.md`). Confirm.
5. What already exists that runs should reuse: the guides in `_shared/guides/`, the frames in `01_capture/`, the old project's tools (to be ported, see `_tools/README.md`).
