# AR-009: a branch whose task file has no check line is still gated, and the three stranded tasks are closed

**Status:** proposed
**Author:** Desktop thread, 2026-12-11 10:19 EST, on the operator's word: "Yes, I want you to fix it. It's not a bad thing that the system we built is working. Something is not recorded or properly done to provide that knowledge."
**Repo:** ai-readiness-kg. L4: commit on the task branch; the dispatcher merges on green.
**Governing:** AR-006's RESULT section 1 (why a branch is blocked `ungated`: no `check:` line in the task file and no `dispatch.gate_command` in this repository) and section 5 (the recipe); seldon filing `c9b931e4`; Issues of type `merge_blocked` for AR-005 (`d239a75e`), AR-006 and AR-007.
**Model:** primary
**Spend:** est. 0.1M tokens. Basis: one configuration key with its test (0.05M); closing three tasks and their Issues with the kit's own commands (0.05M). HARD CAP 0.2M.
**Network:** none
**Framework layer served (DN-005 §5 rule 1):** none (machine infrastructure).
**Exclusive:** yes
**Touches:** seldon.yaml, tests/, docs/, cc_tasks/
**Parts:** A 0.5, B 0.5.

Glob and read every sibling `*AR-009*ADDENDUM*.md` before starting. Run this only after AR-008 (`3df3da39`) has ended; if it is still running, stop and say so.

## Why

Three tasks in two days (AR-005, AR-006, AR-007) did their work, passed their tests, and were left in kept worktrees because their task files had no `check:` line. The gate did its job. What was missing is a floor: a gate the merge round runs by itself when a task file names none. A Desktop thread that forgets the line should cost a slower merge, not a stranded branch.

## Part A: the repository declares a gate for the merge round

1. Read how Seldon's merge round uses `dispatch.gate_command` (`~/GitHub/seldon`, `seldon/commands/dispatch_worktree.py`, the `ungated` branch and `_r26_evidence`). Add the key to `seldon.yaml` with the kit's own command where one exists (`seldon dispatch adopt --dry-run` shows what it would write; a key already present is never rewritten). The command is this repository's fast tier, `make gate-fast`, unless the source shows the round needs another form; say which and why.
2. One test that reads `seldon.yaml` and fails if the key is absent or empty.
3. Write five plain lines in `docs/adopt/writing_a_task_file.md`: a task file's Parts each carry an `Acceptance:` list of `check:` lines; what happens with none (the merge round runs the repository's gate); one worked example copied from `cc_tasks/2026-12-02_AR-004_main_is_green_again_and_the_two_factory_filings_are_answered.md`.

Acceptance:
- `check: grep -q gate_command seldon.yaml` passes.
- `check: test -f docs/adopt/writing_a_task_file.md` passes.

## Part B: the stranded tasks are closed

1. See whether AR-008's branch merged to main (it carries the commits of AR-005, AR-006 and AR-007). Check that `demo/2026-12-11/run_census.sh`, `scripts/traffic_summary.py` and the sitemap index change are on main.
2. If they are: close AR-005 (`796e69e7`), AR-006 (`6fbe9989`) and AR-007 (`266c8ffd`) as landed by AR-008, and resolve their `merge_blocked` Issues, with the kit's commands (the forms are in AR-006's RESULT section 5, steps 3 and 4). Leave the kept worktrees to the dispatcher's sweep.
3. If they are not: change nothing, and write in the RESULT's first line exactly what is on main and what is not, and the one action that would land it.
4. Write `docs/evidence/ar009/landed.md`: one line per task, where its work is now.

Acceptance:
- `check: test -f docs/evidence/ar009/landed.md` passes.

## What NOT to do

- No change to any check, rule, run or result.
- No merge, push or `seldon cc complete` by hand for this task; the dispatcher does those.

RESULT's first lines: whether the gate key is declared and what it runs; whether the stack is on main; each of the three tasks' state.
