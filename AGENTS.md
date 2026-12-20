# Moneybags VTuber Workspace

Turns game-sourced meshes into rigged VRM avatars for Warudo. What leaves: one VRM build per character, with a check record.

## Where things live

| Folder | What it holds |
|---|---|
| `01_capture/` … `05_warudo_test/` | the pipeline, in execution order (see `CONTEXT.md`) |
| `_shared/` | factory: generic rules and guides that never change per run |
| `characters/<name>/` | character-specific rules and identity (one folder per character) |
| `sources/` | read-only game sources. Never committed. |
| `_tools/` | scripts the stages call |
| `_templates/` | blank contracts: a new stage or record is a copy |
| `setup/` | one-time factory setup (questionnaire) |

## Route by what just happened

| If | Go to | Then stop at |
|---|---|---|
| starting a new character | `setup/questionnaire.md`, then `characters/<name>/` | the questionnaire answers |
| starting a run | `01_capture/CONTEXT.md` | that stage's check |
| a stage passed its check | the next numbered stage's `CONTEXT.md` | that stage's check |
| asked for status | scan `*/output/` and any `check.md` | report what exists |
| a rule question | `_shared/rules.md`, then `characters/<name>/rules.md` | — |

## The one rule

Nothing moves to the next stage until the last one's check passes.
