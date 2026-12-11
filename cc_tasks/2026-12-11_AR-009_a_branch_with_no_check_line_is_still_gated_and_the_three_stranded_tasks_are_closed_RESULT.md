# RESULT — AR-009: a branch whose task file has no check line is still gated, and the three stranded tasks are closed

**The gate key is declared.** `seldon.yaml` `dispatch.gate_command` is `bash scripts/seed_worktree_from_primary.sh && make gate-task`. `seldon dispatch adopt --gate-command` wrote it. The merge round now runs this command whenever a branch reaches it with no gate evidence, where before it blocked the branch `ungated`. The command differs from the task's `make gate-fast` in two places, and §2 gives the reasons: it seeds the worktree first, and it runs `gate-task`.

**The stack is on main.** AR-008's branch never merged; it was blocked `spec_modified`. AR-010 (`af834a6a`, completed) carried all four tasks' commits to main by cherry-pick. `demo/2026-12-11/run_census.sh` and `scripts/traffic_summary.py` are both on main, and so is the sitemap-index change (`977a9c15`, `assessment/harness/scan/collectors/sitemap.py`).

**The tasks' states:** AR-005 (`796e69e7`), AR-006 (`6fbe9989`), AR-007 (`266c8ffd`) and AR-008 (`3df3da39`) went from `blocked` to `superseded`, each with a `superseded_by` edge to `af834a6a`. Their `merge_blocked` Issues are `resolved` with `REMEDIATED_BY af834a6a`: `d239a75e`, `fa86d1a2`, `7e5c51b9` and `c6470b54`. The kept worktrees are left for the dispatcher's sweep.

Recall used: none. The recalled RESULTs cover dispatcher design, cadence, notification and provenance, and none of them bears on the merge gate or the seeding. The approach came from AR-006 RESULT §1 (the cause, and the seeding finding), AR-010's RESULT, and `scripts/jobs/airkg_daily_suite.sh`, which is the prior art for seeding.

## 1. Where it stopped

It did not stop. Both Parts are complete and recorded with `seldon dispatch part-complete`: Part A at 135,547 tokens and Part B at 142,328 tokens. That is over the 0.1M estimate and under the 0.2M cap. The gate, `seldon verify` and the protected-paths check all ran to their EXIT lines before this RESULT was written (§5).

## 2. Part A: the repository declares a gate for the merge round

**How the round uses the key** (seldon `seldon/commands/dispatch_worktree.py`):
- After `gate_evidence`, a branch with no evidence (no Stop-gate check run, no re-gate, no pass record) is blocked `UNGATED` only when `cfg.get("gate_command")` is empty (around line 2500). Otherwise `_gate(..., call_site="merge_gate")` runs it in the task's worktree and merges on green.
- The same key also turns the overlap re-gate on. Without the key, an overlap was blocked `regate_unavailable` (`MR.regate_decision`).
- The key starts nothing else. The scheduled full run (`gate_plan.scheduled_due`) and the Stop gate's scoped plan (`_stop_gate_plan`) both return early unless `dispatch.gate.slices` is declared, and this repository declares none.

**Why the command seeds first.**
- `_gate` runs the command in the task's worktree. That worktree has only tracked files and the three `dispatch.worktree_links`, while the suite also reads gitignored corpus binaries and state.
- Experiment: `make gate-fast` run in this unseeded worktree failed 10 tests, with 3444 passed, 38 skipped and 41 xfailed, EXIT=2 (`logs/ar009_unseeded_gate_fast.log`). Examples: `corpus/pilot/aidrin-hiniduma-2024.pdf is not on disk` and `corpus/kernel/w3c-dwbp-2017.md` missing. This is the same finding AR-006 RESULT §1 recorded.
- Declared bare, the floor would have turned every evidence-less merge into a red `regate_red` instead of an `ungated` block.

**The seed script, `scripts/seed_worktree_from_primary.sh`.**
- Prior art: the daily suite job's seed. It lists the paths with `git ls-files --others --ignored --exclude-standard --directory` in the primary and applies the same `SEED_EXCLUDE`. A test fails if the two exclusion lists drift.
- It reads the primary's path from `SELDON_PRIMARY_CHECKOUT`, which Seldon's `gate_plan.run` sets on every gate it runs. If the variable is unset, the script exits 2 with a message naming it.
- It differs from the daily job in three ways:
  - It copies with `--ignore-existing` and never `--delete`, because a session's files in its own worktree are its record.
  - It skips any destination that is a symlink, or sits under one, and excludes any symlink nested inside a seeded directory. Those are worktree links into the primary.
  - Run in the primary itself, it seeds nothing.

**Why `gate-task` and not `gate-fast`.** One command serves every branch, and the round cannot pick a tier by write set. CLAUDE.md "Suite tiers" makes `gate-task` the gate for any write set that touches scan rules, collectors or the record. `gate-task` is therefore the one tier that is correct for every branch. It adds about 10 s of re-derivation (13.27 s here).

**Verified end to end.** The declared command was read from `seldon.yaml` and run as the round runs it, with `SELDON_PRIMARY_CHECKOUT` set (`logs/ar009_gate_command.log`):
- the seed copied 79 ignored paths and left 3 to their worktree links;
- the fast tier gave 3493 passed, 5 skipped, 41 xfailed in 4 min 12 s;
- the re-derivation gave 25 passed in 13.27 s;
- EXIT=0.

The three links were still symlinks afterwards.

**Test: `tests/test_merge_gate_declared.py`, six tests.** It checks that:
- the key is present and not empty (the task's required test);
- the command seeds first and names a real Makefile target;
- the seed's exclusions equal the daily job's;
- in a scratch primary and `git worktree`, the seed copies ignored data and leaves alone the logs, both kinds of link, a session-written file and the primary's tree;
- an unset variable exits 2;
- a run in the primary is a no-op.

**Positive controls** (`logs/ar009_controls.log`; each mutation was restored byte for byte, then 6 passed):

| control | test failed with |
|---|---|
| `gate_command` line deleted | `test_gate_command_is_declared_and_not_empty` FAILED |
| `--ignore-existing` removed | `a session's file was overwritten` |
| `--ignore-existing` removed and the nested-link exclude disabled | `a worktree link was replaced` |

The first run of the controls exposed two defects, and both were fixed before the commit:
- **The script:** `--directory` lists directories with a trailing `/`, which broke the nested-link exclude path. The exclude worked only because openrsync skips an existing symlink under `--ignore-existing`.
- **The test:** the session file and the primary file had the same size, so rsync's size-and-mtime check could hide an overwrite.

`logs/ar009_debug.py` is the diagnostic that found both.

**Docs.** `docs/adopt/writing_a_task_file.md` has five lines:
- Parts carry `Acceptance:` lists of `check:` lines;
- the Stop gate runs those checks;
- with none, the round runs `dispatch.gate_command`;
- the floor is slower than a Part's own checks, which should still be written;
- a worked example, copied from AR-004 Part A.

## 3. Part B: the stranded tasks are closed

The two files are on main (`git cat-file -e main:…`). The sitemap change is `977a9c15`. Main's log carries every AR-005 to AR-008 commit, in the order `docs/evidence/ar010/landed.md` gives. The closing commands are the forms from AR-006 RESULT §5, steps 3 and 4:
- `seldon task supersede <id> --reason "…" --superseded-by af834a6a`, run for each of the four tasks;
- `seldon issue update <full id> --state resolved --resolution-notes "…" --remediated-by af834a6a`, run for each of the four Issues. `issue update` does not resolve an 8-character prefix (`Issue 'd239a75e' not found`), so each call used the full id from `seldon issue list --json`.

Read back from the graph afterwards: all four tasks are `superseded`. One `merge_blocked` Issue remains open, the unrelated executive-summary v4 Issue.

The graph writes appended 24 lines to this worktree's `seldon_events.jsonl`, committed with the branch. `docs/evidence/ar009/landed.md` has one line per task, giving its commits on main, its new state and its resolved Issue.

## 4. Wrong premises in the task file

1. **"See whether AR-008's branch merged to main … close … as landed by AR-008."** AR-008's branch did not merge; it is blocked `spec_modified`. The stack reached main through AR-010 (`af834a6a`), so every `superseded_by` and `REMEDIATED_BY` edge names `af834a6a`. An edge to AR-008 would have pointed at a task that never landed anything.
2. **"The three stranded tasks."** There were four. AR-010's RESULT says "AR-005 to AR-008 and their Issues are not closed: AR-009 closes them", and AR-008 is `blocked` with an open `merge_blocked` Issue (`c6470b54`). It was closed the same way. Leaving it would have left the same stranded state this task exists to close.
3. **"The command is … `make gate-fast`."** The source and the experiment in §2 show the round needs a seeded tree, and the repository's tier rule needs `gate-task` for a command that serves any write set.
4. **Touches.** The task's Touches header lists `seldon.yaml, tests/, docs/, cc_tasks/`. The write set also has two scripts: `scripts/seed_worktree_from_primary.sh`, which is the seeding the declared command needs (item 3), and `scripts/check_protected_ar009.sh`, the per-task protected-paths check. It also has `seldon_events.jsonl`, written by the kit's own commands in Part B. Touches here is a concurrency declaration (`Exclusive: yes`), not an audited write list.

## 5. Verification

| check | outcome | log |
|---|---|---|
| declared `gate_command` as the round runs it: seed, then `make gate-task` (Part A tree) | seed 79 paths, 3 links left; fast tier 3493 passed, 5 skipped, 41 xfailed (4 min 12 s); re-derivation 25 passed, 0 skipped (13.27 s); xdist prints no deselected count; EXIT=0 | `logs/ar009_gate_command.log` |
| `make gate-fast` on the final tree, first run | 1 failed (`test_every_protected_paths_check_sources_the_helper_on_line_two`: the new `check_protected_ar009.sh` lacked the shared-exclusion line 2), 3492 passed, 5 skipped, 41 xfailed; EXIT=2. Fixed in `cae15951` | (overwritten by the rerun; the failure is quoted here) |
| `make gate-fast` on the final tree, `cae15951` | 3493 passed, 5 skipped, 41 xfailed, deselected count not printed under xdist; 5 min 34 s; EXIT=0 | `logs/ar009_gate_fast_final.log` |
| the five skips | `test_kg_questions.py:115`, `test_dispatch_config.py:305` and `:373` (real model calls), `test_scan_harness.py:290`, `test_g1_preservation.py:337`: the same five AR-010 recorded | both gate logs |
| unseeded control, `make gate-fast` | 10 failed, 3444 passed, 38 skipped, 41 xfailed; EXIT=2 | `logs/ar009_unseeded_gate_fast.log` |
| positive controls on the new test | 3 of 3 red as designed; restored; 6 passed | `logs/ar009_controls.log` |
| `seldon verify` | EXIT=1 on 3 warnings and 0 failures. Two standing warnings AR-010 also recorded: STR-001 to STR-003 unverified, and the prior-art graph arm (AD-036-R27). One new warning, expected from the key: "dispatch.gate_command is declared and dispatch.gate.slices is not: every task runs the whole suite" (AD-034-R36, a warning by design) | `logs/ar009_verify.log` |
| protected paths, `scripts/check_protected_ar009.sh` | `PROTECTED PATHS OK (base b11d8a9c…)`, EXIT=0 | `logs/ar009_protected.log` |
| protected-paths positive control (`AR009_BASE=a61b6177`, which puts AR-010's files in the diff) | 3 off-list FAILs, EXIT=1 | `logs/ar009_protected_control.log` |
| acceptance checks | `grep -q gate_command seldon.yaml`, `test -f docs/adopt/writing_a_task_file.md` and `test -f docs/evidence/ar009/landed.md` all pass | inline |

The gate runs seeded this worktree from the primary. The seeded files are gitignored and none is committed. The three dispatcher links are untouched.

## 6. Write set and what is left

Commits `c9b08ee5` (Part A), `c6ebe15a` (Part B), `cae15951` (line-2 fix) and this RESULT. Paths:
- `seldon.yaml`, one key and its comment;
- `scripts/seed_worktree_from_primary.sh`;
- `tests/test_merge_gate_declared.py`;
- `docs/adopt/writing_a_task_file.md`;
- `docs/evidence/ar009/landed.md`;
- `scripts/check_protected_ar009.sh`;
- `seldon_events.jsonl`, append only;
- this RESULT.

No check, rule, run or result changed. No request went to any host.

**For the next OODA to verify first:** the first dispatched task whose file carries no `check:` line should merge with a `gate_run` record at `call_site: merge_gate`, not block `ungated`. If it blocks `regate_red`, read the gate log for a seeding failure before anything else. Not done here: the merge, the push and `seldon cc complete`, which the dispatcher does.
