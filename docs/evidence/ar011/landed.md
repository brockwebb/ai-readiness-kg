# AR-011: AR-009's kept branch carried onto this task's branch

- `b470cf5b` carries `c9b08ee5` (AR-009 Part A: `dispatch.gate_command` declared, seed script, `tests/test_merge_gate_declared.py`, `docs/adopt/writing_a_task_file.md`).
- `0e5ea2bd` carries `c6ebe15a` (AR-009 Part B: `docs/evidence/ar009/landed.md`, `scripts/check_protected_ar009.sh`; its 24 `seldon_events.jsonl` lines were already on main, so the union driver merged that file to no change: `git diff main -- seldon_events.jsonl` is empty, 0 duplicated event ids over 52,899 lines).
- `7ea35582` carries `cae15951` (AR-009: `check_protected_ar009.sh` sources the shared exclusion on line 2).
- `12095c24` carries `f0120d12` (AR-009 RESULT, a new file under `cc_tasks/`; no task file that exists on main is changed).
- `dispatch.gate_command` now reads: `bash scripts/seed_worktree_from_primary.sh && make gate-task`
- AR-009 (`75f34da7`) and its `merge_blocked` Issue `ff4dc5ef-3663-4e79-b347-2c3ed3a800cf` are to be closed as landed by this task (AR-011) once this branch is on main; they are not closed from this branch.
