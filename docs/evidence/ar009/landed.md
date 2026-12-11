# AR-009: where each stranded task's work is now

Every commit below is on `main`. AR-010 (`af834a6a`, completed) cherry-picked them from AR-008's kept branch, and `docs/evidence/ar010/landed.md` maps each one back to its source commit. AR-009 superseded each task with a `superseded_by af834a6a` edge and resolved each `merge_blocked` Issue with `REMEDIATED_BY af834a6a`. The kept worktrees are left for the dispatcher's sweep.

- **AR-005** (`796e69e7`, now `superseded`; Issue `d239a75e` resolved): on main as `e316fc69`, which contains the request log, `scripts/traffic_summary.py`, the Census dry run and `demo/2026-12-11/` with `run_census.sh`.
- **AR-006** (`6fbe9989`, now `superseded`; Issue `fa86d1a2` resolved): on main as `80f5e649` (`--agency-hosts-only`), `61af120d` (second Census run, pack rebuilt), `0bd53d6f` (race fix in `test_traffic_summary`) and `ac0d79da` (RESULT).
- **AR-007** (`266c8ffd`, now `superseded`; Issue `7e5c51b9` resolved): on main as `977a9c15` (the sitemap collector follows a sitemap index: `assessment/harness/scan/collectors/sitemap.py`), `3869b647`, `75346bad`, `843545d6`, `6a7b464f` and `0c4e4613` (RESULT).
- **AR-008** (`3df3da39`, now `superseded`; Issue `c6470b54` resolved): on main as `0b769735`, `97ed7e94`, `639a5890` and `a61b6177` (RESULT). AR-009's task named three tasks to close, but AR-010's RESULT left this fourth one to AR-009 as well. Its `spec_modified` block came from Desktop editing the task file after it was registered, not from anything the session changed.
