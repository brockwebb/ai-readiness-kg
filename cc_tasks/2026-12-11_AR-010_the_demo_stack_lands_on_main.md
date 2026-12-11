# AR-010: the demo stack lands on main

**Status:** proposed
**Author:** Desktop thread, 2026-12-11 13:45 EST, on the operator's word of 10:19 EST ("Yes, I want you to fix it").
**Repo:** ai-readiness-kg. L4: commit on the task branch; the dispatcher merges on green.
**Governing:** Issues of type `merge_blocked` for AR-005 (`ungated`), AR-006 (`ungated`), AR-007 (`ungated`) and AR-008 (`spec_modified`, file `cc_tasks/2026-12-11_AR-008_all_sixteen_run_again_today_with_the_corrected_check.md`); branch `worktree-vast-wandering-quill` (kept worktree `.claude/worktrees/vast-wandering-quill`), which carries the work of all four.
**Model:** primary
**Spend:** est. 0.1M tokens. Basis: a cherry-pick of existing commits, one file restored, one gate run, four closures. HARD CAP 0.2M. Run nothing against any agency: no network at all.
**Network:** none
**Framework layer served (DN-005 §5 rule 1):** none (machine infrastructure).
**Exclusive:** yes
**Touches:** assessment/, scripts/, tests/, demo/, state/, events/, docs/, mcp/, cc_tasks/
**Parts:** A 0.7, B 0.3.

Glob and read every sibling `*AR-010*ADDENDUM*.md` before starting. DO NOT EDIT THIS TASK FILE OR ANY OTHER TASK FILE THAT EXISTS ON MAIN: a branch that changes a task's own file is refused (`spec_modified`), which is what stopped AR-008.

## Why

Four tasks did their work and passed their tests, and none reached main: three because their task files had no `check:` line, the fourth because its session changed its own task file. Everything they built (the traffic summary, the run that stays on an agency's own hosts, the sitemap index fix, the demo folder, today's runs) sits on one branch. This task puts it on main without running anything again.

## Part A: carry the stack, clean

1. Cherry-pick onto this task's branch every commit that `worktree-vast-wandering-quill` has and main does not, in order (a merge commit is refused by the part gate; AR-006 and AR-007 show the method). Rebuild nothing and run no cycle.
2. Then make sure no task file that exists on main differs from main: `git diff --name-only main -- cc_tasks/` must list only files that are new (RESULT files and the like). For each existing task file it lists, restore main's version on this branch and say in the RESULT what the change had been. In particular the AR-008 task file must be byte-identical to main's.
3. Run `make gate-task`. If something fails because a generated view moved, regenerate it with its own generator, as AR-006 did; fix nothing by hand.
4. Record this Part with `seldon dispatch part-complete` when its checks pass.

Acceptance:
- `check: test -f demo/2026-12-11/run_census.sh` passes.
- `check: test -f demo/2026-12-11/all_agencies_2026-12-11.md` passes.
- `check: test -f scripts/traffic_summary.py` passes.
- `check: git diff --quiet main -- cc_tasks/2026-12-11_AR-008_all_sixteen_run_again_today_with_the_corrected_check.md` passes.
- `check: /opt/anaconda3/bin/python -m pytest tests/test_traffic_summary.py -q` passes.

## Part B: say where everything is

Write `docs/evidence/ar010/landed.md`: one line each for AR-005, AR-006, AR-007 and AR-008, naming the commit on this branch that carries its work, and one line saying what AR-008's session had changed in its own task file. Do not close those tasks or their Issues here: AR-009 does that once this branch is on main.

Acceptance:
- `check: test -f docs/evidence/ar010/landed.md` passes.

## What NOT to do

- No request to any agency site. No new run, no re-judgement, no change to the cycle of record.
- No edit to any task file that exists on main, this one included.
- No merge, push or `seldon cc complete` by hand; the dispatcher does those.

RESULT's first lines: whether every check passed; what AR-008 had changed in its own task file; anything left off main and why.
