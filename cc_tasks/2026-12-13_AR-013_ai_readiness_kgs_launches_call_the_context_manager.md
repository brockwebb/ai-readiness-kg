# AR-013: ai-readiness-kg's launches call the context manager: recall.context_command in ai-readiness-kg's seldon.yaml (factory plan W17)

**Status:** proposed
**Author:** factory OODA-408 (the coordinator's check-in), 2026-12-13, from change 3: factory's plan `cc_tasks/plans/2026-12-13_the_context_manager_is_built_in_dn_029s_order.md` item W17 is ready (it waits on W13, factory FAC-431, merged: factory's own launches call the unit; exit 0 in 10.2 s).
**Repo:** ai-readiness-kg. L4: commit on the task branch; the dispatcher merges on green.
**Plan:** factory:cc_tasks/plans/2026-12-13_the_context_manager_is_built_in_dn_029s_order.md#W17
**After:** factory:adc1d396
**Prior art:** DN-029 section 2 (factory `docs/design/2026-12-10_DN-029_the_context_manager_is_a_factory_unit_operation.md`: "seldon calls the unit through one configured command in each repository's `seldon.yaml` (`recall.context_command`), on the pattern of `dispatch.gate_command`"); seldon SEL-246's `recall.context_settings`, which reads the key from the repository's own `recall:` block as written and never through `ref:` (seldon `seldon/core/recall.py`, `context_settings`); seldon's entry and its timeout basis (seldon `seldon.yaml` `recall.context_command`, `recall.context_timeout_s: 30`, from factory FAC-426's 8.5 s and SEL-246's 8.6 s); factory FAC-431, which set the same two keys in factory's `seldon.yaml` and read one launch back (factory `docs/evidence/context_manager_factory_key/`). Nothing new is designed: this copies that entry.
**Framework layer served (DN-005 §5 rule 1):** none (machine infrastructure: factory's context manager unit, called from this repository's launches).
**Model:** primary
**Spend:** est. 0.2M tokens. Basis: factory FAC-431, the same two keys and one read-back, in the smallest class of factory `scripts/estimate.py`.
**Network:** none
**Exclusive:** no
**Touches:** seldon.yaml, docs/evidence/context_manager_key/
**Parts:** A 1.0.
**Premises:**
- premise: ai-readiness-kg's seldon sessions grant for this allowance week is not spent (FAC-30, F-045) | check: /opt/anaconda3/bin/python /Users/brock/GitHub/factory/scripts/cost_manager.py status --project ai-readiness-kg --unit seldon_sessions --stop-only | at: launch

Glob and read every sibling ADDENDUM of this file's own stem first (the number may have been changed at filing).

## Why

Since seldon `e15ad88f` (SEL-246) a launch calls factory's context manager only when its repository's own `recall:`
block names `context_command`; a `ref:` or a copied block without the key records `context_command: unset`. factory set
its key in FAC-431 and its call works (exit 0, 10.2 s, inside the 30 s timeout). The plan's W6 (H1's reading) waits on
100 pushed sessions, and each repository that calls the unit adds to that count once a lesson scoped to it is held.
ai-readiness-kg's `recall:` block is at about line 210 of its `seldon.yaml`.

## Part A: the key in ai-readiness-kg's block, and one launch's call read

1. Read seldon's `recall.context_command` and `recall.context_timeout_s` entry and its comment (`../seldon/seldon.yaml`),
   `context_settings` and `context_launch` in `../seldon/seldon/core/recall.py`, factory's entry and its comment
   (`../factory/seldon.yaml`, `recall:` block), and ai-readiness-kg's own `recall:` block.
2. Add `context_command` and `context_timeout_s` to ai-readiness-kg's own `recall:` block, the same command line as seldon's and
   factory's (`/opt/anaconda3/bin/python /Users/brock/GitHub/factory/scripts/context_manager.py launch`, the primary
   checkout's script, so a launch from any worktree runs the unit as merged on factory's main), with a comment citing
   DN-029 section 2, SEL-246, factory FAC-431 and the timeout's basis. No new number: the timeout is seldon's, for the
   same command. If the block is a `ref:`, add the keys beside it, as factory did.
3. Read the key back as the dispatcher will: load ai-readiness-kg's `seldon.yaml` with seldon's config loader
   (`seldon.config.load_project_config`) and call `recall.context_settings` on it; then call `recall.context_launch`
   once on this task's own file with a session log directory under `docs/evidence/context_manager_key/run/`. factory's
   `docs/evidence/context_manager_factory_key/read_back.py` is the script to copy. Record in `docs/evidence/context_manager_key/launch.md` the
   settings read, the exit, the seconds, the source ids and the sections' headings. No section is expected while no
   lesson is scoped to ai-readiness-kg; say so if that is why. A failure is recorded as it is and the task stops there: do not
   loosen the timeout or wrap the command.
4. Commit, then `seldon dispatch part-complete --part A`. The RESULT is the last commit.

Acceptance:
- `check: test -f docs/evidence/context_manager_key/launch.md` passes.
- `check: grep -q "context_command:" seldon.yaml` passes.

## What not to do

- Do not touch `seldon.yaml`'s `dispatch:` block or any other key of `recall:`.
- Do not set the key in any other repository; each has its own plan item.
- Do not edit factory's `scripts/context_manager.py` or its YAML; a fault found in the unit is recorded in `launch.md`
  and named in the RESULT for factory's check-in.

## RESULT

`cc_tasks/<this file's full stem>_RESULT.md`: the key as set and the launch's exit, seconds and source ids in its first
lines, and a `Recall used:` line.
