# RESULT — AR-011: AR-009's kept branch lands on main, so this repository declares its merge gate

**All five acceptance checks passed. The standing gate did not come back green.** The declared `gate_command`, run seeded in this worktree, finished `4 failed, 3489 passed, 5 skipped, 41 xfailed` (0 deselected reported). The four failures are `mmdc` subprocess timeouts on the four Mermaid blocks of `E_architecture.md` in `tests/test_brief_pack.py`. This branch changes neither that file nor the test, and the machine's load average was about 230 throughout (§3). Because gate-fast failed, `make gate-task` stopped there and the re-derivation half of the gate tier **did not run**.

- **Commits carried, in order (source on `worktree-virtual-zooming-harp` → this branch):** `c9b08ee5` → `b470cf5b`, `c6ebe15a` → `0e5ea2bd`, `cae15951` → `7ea35582`, `f0120d12` → `12095c24`. Plus `docs/evidence/ar011/landed.md`, committed on its own.
- **`dispatch.gate_command` on this branch:** `bash scripts/seed_worktree_from_primary.sh && make gate-task`
- **Left off:** nothing from AR-009's four commits. The only content that did not carry is the 24 `seldon_events.jsonl` lines in `c6ebe15a`. They were already on main, so the union driver merged that file to no change (§1). AR-009 (`75f34da7`) and Issue `ff4dc5ef-3663-4e79-b347-2c3ed3a800cf` are **not** closed from this branch, per "What NOT to do".

Recall used: none. The task named AR-010's carry-by-cherry-pick method directly. None of the recall hits changed the approach.

## 1. Part A, steps 1–3

- The premise holds: `git rev-parse --verify --quiet worktree-virtual-zooming-harp` gives `f0120d12509d826e3c62f08c30ba400022ebb35a`.
- `git log --reverse main..worktree-virtual-zooming-harp` listed exactly the four named commits, with no merge commit. Each was cherry-picked cleanly onto `99953027` (main at branch time). None needed a hand resolution.
- `seldon_events.jsonl`:
  - The cherry-pick of `c6ebe15a` reported `Auto-merging seldon_events.jsonl`, and the resulting commit touches 2 files, not the source's 3.
  - `git diff --stat main -- seldon_events.jsonl` is empty.
  - All 24 event ids that `c6ebe15a` added are present on this branch.
  - The file has 52,899 lines and 0 duplicated `event_id`s.
- `git diff --name-status main -- cc_tasks/` gives one line: `A cc_tasks/2026-12-11_AR-009_…_closed_RESULT.md`. That is a new file, so no task file that exists on main was restored.

## 2. Acceptance checks (Part A)

| check | result |
|---|---|
| `/opt/anaconda3/bin/python -m pytest tests/test_merge_gate_declared.py -q` | `6 passed in 3.39s`, 0 skipped, 0 xfailed, 0 deselected, EXIT=0 (`logs/ar011_merge_gate_test.log`) |
| `grep -q gate_command seldon.yaml` | pass |
| `test -f scripts/seed_worktree_from_primary.sh` | pass |
| `git diff --quiet main -- cc_tasks/2026-12-11_AR-009_…_closed.md` | pass |
| `test -f docs/evidence/ar011/landed.md` | pass |

`seldon dispatch part-complete --part A` printed `part_complete 9af2ec09 Part A: planned share 1.0, tokens so far 69346, wall 83.4s`, EXIT=0 (`logs/ar011_part_complete.log`).

## 3. Standing gates

- **Fast tier, unseeded** (`make gate-fast`, `logs/ar011_gate_fast.log`): `10 failed, 3450 passed, 38 skipped, 41 xfailed`, EXIT=2, 15:38. All 10 failures are gitignored data missing from the worktree (`corpus/kernel/w3c-dwbp-2017.md`, `corpus/bulk/…pdf`, `corpus/pilot/aidrin-hiniduma-2024.pdf`, …). That is the class AR-009's seed script exists to remove, and it reproduces AR-009's own unseeded control run.
- **The declared `gate_command`, seeded** (`bash scripts/seed_worktree_from_primary.sh && make gate-task`, with `SELDON_PRIMARY_CHECKOUT=/Users/brock/GitHub/ai-readiness-kg`; `logs/ar011_gate_command.log`):
  - The seed step printed `79 ignored path(s) seeded …; 3 left to their worktree links`.
  - Gate-fast then finished `4 failed, 3489 passed, 5 skipped, 41 xfailed`, EXIT=2, 20:16.
  - Seeding cleared all 10 data failures.
  - The 4 that remain are `test_every_mermaid_block_parses[E_architecture.md#0..#3]`. In each, `subprocess.TimeoutExpired` fires on `/opt/homebrew/bin/mmdc` at the test's `timeout=120`.
  - Make stopped at gate-fast, so **the re-derivation half of gate-task did not run**.
- **Serial rerun of `tests/test_brief_pack.py` alone** (`logs/ar011_mermaid_rerun.log`): `4 failed, 31 passed`, EXIT=1, 9:12. The same four blocks timed out, and the file's other 31 Mermaid blocks parsed. `uptime` gave load averages of 233.62 / 230.52 / 198.35 at the end of the gate run and 206.54 / 229.30 / 217.19 after the rerun.
  - `git diff --name-only main HEAD -- docs/` lists only the AR-009 and AR-011 evidence pages and `docs/adopt/writing_a_task_file.md`. `tests/test_brief_pack.py` is unchanged.
  - So this branch did not cause the timeouts. I have not shown whether they come from load alone or also fail on main. That is unmeasured here: running main's gate would be a second 20-minute run outside this task's write set.
  - The dispatcher's merge round runs this same command, so its result decides the merge.
- **`seldon verify`** (`logs/ar011_seldon_verify.log`): EXIT=1, with 0 failing checks and 3 warnings.
  - `Requirements`: 3 unverified.
  - `Prior-art own graphs`: the project's graph declares no index.
  - `Gate`: "dispatch.gate_command is declared and dispatch.gate.slices is not: every task runs the whole suite" (AD-034-R36). This warning is **new with this branch**, because the branch is the one that declares `gate_command`. Declaring slices would change what AR-009 built, which this task forbids. It is a candidate for a follow-on task.
- **Protected paths** (`bash scripts/check_protected_ar009.sh`, `logs/ar011_protected.log`): EXIT=1, with one line: `FAIL off-list path (A): docs/evidence/ar011/landed.md`.
  - That path is this task's own declared write (**Touches:** `docs/evidence/ar011/`). AR-009's script was written before this task existed, and this task may not change it.
  - Every other assertion in the script passed: every other path is on its list; `seldon.yaml` gains only `gate_command` and its comment; the event log's base bytes are a prefix of HEAD's.
  - The full branch diff against main is the eight paths of AR-009's write set plus `docs/evidence/ar011/landed.md` and this RESULT. All of them are in this task's **Touches** or are its RESULT.

## 4. Premises the task file got wrong

- Step 2 expected the union driver to "merge the file". It did, and the outcome was **no change**, because main already held all 24 lines, so `c6ebe15a`'s carried commit does not touch `seldon_events.jsonl`. This is consistent with the task's intent and is recorded so the carried commit's smaller stat is not read as a loss.
- The task's acceptance list leaves out what the dispatcher's merge round now runs. The new gate is `seed && make gate-task`, a roughly 20-minute run under today's load, not the one test file the Spend basis assumed. On this machine, at this load, that gate is red on the four Mermaid timeouts above.

## 5. Worktree state not committed

`corpus/crosswalk`, `corpus/measurement_theory` and `state/docling_md` are untracked symlinks into the primary checkout. They were created at worktree setup (22:20), not by this task, and are left uncommitted. The seed step also copied gitignored data into this worktree; none of it is tracked.

## 6. Logs

`logs/ar011_merge_gate_test.log`, `logs/ar011_part_complete.log`, `logs/ar011_gate_fast.log`, `logs/ar011_gate_command.log`, `logs/ar011_mermaid_rerun.log`, `logs/ar011_seldon_verify.log`, `logs/ar011_protected.log`. All are in this worktree (`/Users/brock/GitHub/ai-readiness-kg/.claude/worktrees/tidy-toasting-breeze/logs/`) and gitignored.
