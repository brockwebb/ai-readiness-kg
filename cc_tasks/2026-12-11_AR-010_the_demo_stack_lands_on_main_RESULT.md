# RESULT — AR-010: the demo stack lands on main

**Every check passed.** Part A: `test -f demo/2026-12-11/run_census.sh`, `test -f demo/2026-12-11/all_agencies_2026-12-11.md`, `test -f scripts/traffic_summary.py`, `git diff --quiet main -- cc_tasks/2026-12-11_AR-008_…_corrected_check.md` and `pytest tests/test_traffic_summary.py -q` (4 passed). Part B: `test -f docs/evidence/ar010/landed.md`. `make gate-task` exited 0. Both Parts are recorded with `seldon dispatch part-complete` (101,596 tokens at Part B, under the 0.2M cap).

**What AR-008's session changed in its own task file: nothing.** None of the 15 commits on `worktree-vast-wandering-quill` touches `cc_tasks/2026-12-11_AR-008_all_sixteen_run_again_today_with_the_corrected_check.md`. The file is byte-identical on that branch, on main and here. The `spec_modified` refusal came from the dispatcher's `_spec_modified` (seldon `commands/dispatch_worktree.py`). It compares the file's spec hash with the hash registered in the graph, which is `6e163633d328b1de…`, `hash_scope: spec`, from the registration event for `3df3da39` in `seldon_events.jsonl`. That is the spec hash of the first committed version, `3c4a8423`. Desktop committed the file twice more without registering it again. `a5a1c723` removed the line `**After:** 266c8ffd`. `5b0c14c0` (10:20 EST, before the 11:19 EST launch) added step 4 (keep `run_all_output_2026-12-11.txt`), the five `check:` lines and the section "Why the checks above matter". The session ran that third version unchanged, and the merge round compared it with the first version's hash. This task's premise ("its session changed its own task file") was wrong; §3 has the details.

**Left off main: nothing of the four tasks' work.** All 15 commits are carried. The kept branch and this branch differ only in main's two newer files (this task's file and `seldon_events.jsonl`). Nothing was rebuilt, re-run or regenerated: the gate needed no regeneration. No request went to any agency or host.

**Not done, and why:** no merge, push or `seldon cc complete`: the dispatcher does those. AR-005 to AR-008 and their Issues are not closed: AR-009 closes them.

Recall used: none. The recalled RESULTs cover hygiene, briefs, guards and consolidation, and none bears on cherry-picking a stack or on `spec_modified`. The approach came from the task's own precedents: AR-006 and AR-007 for the cherry-pick, `scripts/check_protected_ar008.sh` for the protected-paths check, and `scripts/jobs/airkg_daily_suite.sh` for seeding.

## 1. Where it stopped

It did not stop. Part A and Part B are complete. The gate tier, `seldon verify` and the protected-paths check all ran to their EXIT lines before this RESULT was written (§5).

## 2. Part A: the stack carried

`git log main..worktree-vast-wandering-quill` listed 15 commits and no merge commits. They were cherry-picked in order with `git cherry-pick 322a9569 … 8920594a`, with no conflicts and no manual resolution. `docs/evidence/ar010/landed.md` maps each commit on this branch to its source commit. After the pick, `git diff worktree-vast-wandering-quill HEAD` showed exactly two files: this task's file and `seldon_events.jsonl`, both main's commits since the branch point `22ecb0fa`.

Step 2: `git diff --name-status main -- cc_tasks/` lists four added files and nothing modified:

```
A	cc_tasks/2026-12-10_AR-005_friday_demo_pack_traffic_summary_census_run_and_the_demo_folder_RESULT.md
A	cc_tasks/2026-12-10_AR-006_the_demo_run_stays_on_census_hosts_and_the_demo_pack_reaches_main_RESULT.md
A	cc_tasks/2026-12-11_AR-007_the_sitemap_check_follows_a_sitemap_index_and_census_is_run_again_today_RESULT.md
A	cc_tasks/2026-12-11_AR-008_all_sixteen_run_again_today_with_the_corrected_check_RESULT.md
```

No task file needed restoring, because none had been changed. This RESULT and the AR-010 task file are the only other `cc_tasks/` entries; the task file was not edited.

Step 3: `make gate-task` was green on the first run, so nothing was regenerated.

## 3. Wrong premises in the task file

1. **"the fourth because its session changed its own task file."** It did not; see the top of this RESULT. The cause was in the registration: a task file committed again after `seldon cc register` keeps its first registered hash, and the merge round then refuses the session that runs the newer file. The same will happen to any task whose file Desktop edits after registering it. Desktop can avoid it by writing such changes in an ADDENDUM, or by registering the file again. That is a Seldon or Desktop-protocol matter, out of scope here (no code changed), and is left for the next OODA to file.
2. **"For each existing task file it lists, restore main's version."** The list held no existing task files, so there was nothing to restore.

## 4. Part B

`docs/evidence/ar010/landed.md` has one line each for AR-005, AR-006, AR-007 and AR-008, giving each task's commits on this branch and their source commits, plus the line on AR-008's task file above. A dispatcher rebase would change the SHAs on this branch; the file says so and also gives the source SHAs, which do not change.

## 5. Verification

The worktree was copy-seeded (`rsync -a --ignore-existing`, no delete, no new links) from the primary checkout's gitignored `corpus/{bulk,bulk_md,pilot,cisco,kernel,triage,round2,g1eval,scan,noaa_esip,tools,components,staging,quarantine,inbox}` and `state/{substrate_md,biblio_cache,convert_errors,refparse,corpus_index.db,candidate_oa.json,…}`, the set `scripts/jobs/airkg_daily_suite.sh` seeds. The dispatcher's three links (`corpus/crosswalk`, `corpus/measurement_theory`, `state/docling_md`) were left as they were. Nothing seeded is committed.

| check | outcome | log |
|---|---|---|
| `make gate-task`, fast tier (`pytest tests/ assessment/ -n auto --dist loadgroup -m "not slow"`) | 3487 passed, 5 skipped, 41 xfailed; xdist prints no deselected count (the `slow` marker deselects); 4 min 48 s | `logs/ar010_gate_task.log` |
| `make gate-task`, re-derivation (`pytest tests/test_scan_harness_v4.py -k re_derives`) | 25 passed, 0 skipped, 0 xfailed; deselected count not printed under xdist; 9.85 s; EXIT=0 | `logs/ar010_gate_task.log` |
| the five skips | `test_kg_questions.py:115` (corpus epoch moved under the stored answers); `test_dispatch_config.py:305`, `:373` (real model calls); `test_scan_harness.py:290`; `test_g1_preservation.py:337` | `logs/ar010_gate_task.log` lines 95–99 |
| `tests/test_check_protected_lib.py` (covers the new check script) | 5 passed, 0 skipped | run inline after the gate |
| `seldon verify` | EXIT=1 on the 2 standing warnings AR-008 also recorded: 3 requirements unverified (STR-001 to STR-003); the prior-art graph arm cannot read the project's own graph (AD-036-R27). No check failed | `logs/ar010_verify.log` |
| protected paths, `scripts/check_protected_ar010.sh` | `PROTECTED PATHS OK`, EXIT=0 | `logs/ar010_protected.log` |
| positive control for its new task-file rule (one line appended to the AR-008 task file, then `git checkout --`) | `FAIL an existing task file changed: cc_tasks/2026-12-11_AR-008_…`, EXIT=1; file restored, `git diff --quiet main` true afterwards | `logs/ar010_protected_control.log` |

The first protected-paths run used `scripts/check_protected_ar008.sh`. It failed on exactly one path, `docs/evidence/ar010/landed.md`, because AR-008's write set does not include this task's file. Following the per-task precedent, `scripts/check_protected_ar010.sh` copies AR-008's assertions whole and adds AR-010's three paths. It also adds section 2b, which refuses any task file present at the base that is modified, deleted or renamed. Without 2b, the task-file prefixes in the write-set list would accept an edit to a task's own file, which is exactly what `spec_modified` refuses.

## 6. Write set

The 15 carried commits (listed in `landed.md`); `docs/evidence/ar010/landed.md`; `scripts/check_protected_ar010.sh`; this RESULT. Every path is under the **Touches** header.
