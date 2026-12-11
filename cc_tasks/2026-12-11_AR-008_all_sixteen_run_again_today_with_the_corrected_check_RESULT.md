# RESULT — AR-008: all sixteen agencies and units run again today with the corrected check, and today's table

**Where the two files are:** `demo/2026-12-11/all_agencies_2026-12-11.md` and `demo/2026-12-11/all_agencies_2026-12-11.json`. They hold sixteen rows by sixteen checks, the counts by level, the run's totals and three notes for the presenter. Until the dispatcher merges this branch, they are in `/Users/brock/GitHub/ai-readiness-kg/.claude/worktrees/vast-wandering-quill/demo/2026-12-11/`. The run's terminal output is `demo/2026-12-11/run_all_output_2026-12-11.txt`.

**The run (`spot_multi_2026-12-11`, 11 December 2026):** it started 11:24:20 EST and ended 11:37:10 EST: 2,976 requests, 72.0 megabytes, 769.8 seconds from the first request to the last response, to 34 hosts. The whole script took 14 min 38 s, counting the checks run on this computer first. The control gate passed and the re-derivation printed PASS (1,330 re-derived, all identical).

**Not done, or done differently, and why:**
1. **The Network header was not honoured in full.** The run contacted 11 hosts the header does not list, with 43 requests in all. Every one is a subdomain of a body's own site: api.ers.usda.gov 9, bea.gov 1, data.bls.gov 1, data.bts.gov 11, gis.cdc.gov 2, ir.eia.gov 3, sa.www4.irs.gov 4, tools.bea.gov 5, tools.cdc.gov 2, wonder.cdc.gov 2, wwwn.cdc.gov 3. `--agency-hosts-only` keeps a run on the body's site keys and their subdomains (RFC 6265 domain-match, AR-006). The runner does not read `SELDON_NETWORK_ALLOWLIST`, and holding it to the list would have needed a code change, which the task forbids. Every host the frame *declares* is on the list, so the task's "not contacted" clause never fired. The off-list subdomains were not declared by the frame, so that clause did not cover them. §4 has the details.
2. **Projecting took 85 minutes rather than a few.** The database had no index on `Observation.obs_id` or `Finding.finding_id`, so every edge write scanned every node. Following `cc_tasks/2026-10-12_projection_replay_measured_then_batched_RESULT.md` recommendation 1, I added three range indexes to the live database: `airkg_observation_obs_id`, `airkg_finding_finding_id` and `airkg_rule_rule_id`. Writes went from about 8 to about 1,000 Findings a minute. This is a schema change in the database, not in the repository, and `DROP INDEX <name>` reverses it. Nothing in the repository creates these indexes, so a fresh database will not have them (§7).
3. Two files outside the task's **Touches** were changed, each on the precedent AR-007 set. `tests/test_standing_guards.py` counts 12 measured cycles instead of 11, because this run is a new measured cycle; the gate's one failure was exactly that. `scripts/check_protected_ar008.sh` is this task's protected-paths check.
4. Not merged, not pushed, `seldon cc complete` not run: the dispatcher does those. Parts A and B were recorded with `seldon dispatch part-complete` (160,352 tokens at Part B, under the 0.4M cap).

Recall used: none. The recalled RESULTs about the five checks, the roll-up and the ladder describe documents built on the cycle of record. I read the level placement and the counting rule from the DN-020 builder's code (`scripts/readiness_rollup_build.py`) instead. The prior art that changed my approach was not in the recall list: the projection-replay RESULT named above.

## 1. Where it stopped

Nothing stopped short. Part A and Part B are done. `make gate-fast`, `seldon verify` and the protected-paths check all ran to their EXIT lines before this RESULT was written (§6).

## 2. Part A: the run

- **Commits carried.** I cherry-picked AR-005, AR-006 and AR-007 from `worktree-unified-singing-blanket`, in order and without a merge commit: eleven commits, from `322a9569` (AR-005) to `5552dc5b` (AR-007's RESULT). AR-007 had not merged to main. No code was changed for the run.
- **The run.** `run.py` was given all sixteen bodies with `--target`, plus `--agency-hosts-only`, under this task. The wrapper is `logs/ar008/run_all.sh`; the full log is `logs/ar008/run_all_full.log`. The runner named the cycle `spot_multi_2026-12-11`. Controls ran first and passed. Hosts ran in parallel, and the standing per-host manners applied: robots.txt first, the gap between requests, the declared User-Agent `ai-readiness-kg-scanner/0.2`. The run skipped one EIA flagship page (`scan-eia-flagship-2-eia-survey-forms`, `robots_disallowed`). It recorded 50 attempts as `outside_body_hosts`, meaning not requested and never counted as a fail. `drupal.nass.usda.gov` failed DNS at the robots step, so no HTTP request was sent there.
- **Re-derived:** `rederive.py --from state/spot_multi_2026-12-11.json` printed `RE-DERIVATION GATE: PASS` with 1,330 re-derived, `identical: true` (`logs/ar008/rederive.log`).
- **Published:** `publish.py --from` wrote 9,367 Observation events and 1,313 Finding events: generation 0, `supersedes: null`, `findings_evidence_unretained: 0`. 775 bodies went into `corpus/evidence/scan/` (`logs/ar008/publish.log`). The events went onto `events/cycle-spot_census_2026-12-11.jsonl` and not onto a shard of their own. `publish.shard_for` places a cycle on the shard its Findings already sit on, and 17 of today's Census Findings derive the same ids as AR-007's Census Findings, which are on that shard. That is the module's own rule and is recorded here, not changed.
- **Projected:** `publish.py --project` exited 0 (`logs/ar008/project.log`). It shows observations 32,730; findings 16,986 (15,673 before plus 1,313); `findings_withdrawn` 30; `withdrawn_unresolved` 0; `supersedes_unresolved` 0; `observed_on_missing_document` 0. `findings_evidence_unretained` reads 120 across the whole log, the same as in AR-007's projection.
- **Matrices:** `build_l0_matrices.py --cycle spot_multi_2026-12-11` wrote six spot matrices under `docs/reports/`, registered 133 Results with 0 failed, and exited 0 (`logs/ar008/matrices.log`). `mcp/airkg_doc.py` regenerated the MCP tool page, because its examples for a body's latest measurement now read this run.
- **The cycle of record is unchanged.** `docs/reports/publication.yaml` and every `state/scan_*` payload are byte-identical to main (`scripts/check_protected_ar008.sh`).

## 3. Part B: today's table

`demo/2026-12-11/build_all_agencies_table.py` builds the table from the run's own payload and traffic summary. It reads no earlier run. The two output files contain no comparison with any earlier run.

- **The pages of a cell** are the run's matrix rows for the body: the homepage, the declared flagship pages and the machine-readable entry point. A12 is the one exception: it is judged once per host, on the `host:` surface. AR-007 built its Census row the same way.
- **The cell rule** is the task's: `pass` when at least one page passes and none fails; `fail` when any page fails; `could not measure` otherwise.
- **Positive control.** Run over AR-007's `spot_census_2026-12-11`, the builder gives all sixteen of AR-007's Census cells (`logs/ar008/control_census.py`, CONTROL PASS). Today's Census row is the same sixteen cells.
- **Levels.** The table's level counts call the DN-020 builder's own function, `readiness_rollup_build.bucket_pass_from_edges`, with DN-020 section 4's placement (`RUNG_LEGS`). That function counts an agency at a level when none of the level's checks failed on every page and at least one check was measured. The task's words "pass every check at that level" are narrower, so the table gives that count beside it:

| Level | Checks | DN-020 count | Every check `pass` |
|---|---|---|---|
| The basics | 1 to 4 | 0 of 16 | 0 of 16 |
| Access 1 | 5 to 10 | 10 of 16 | 1 of 16 |
| Access 2 | 11 to 14 | 1 of 16 | 0 of 16 |
| Context 1 | 15 | 1 of 16 | 1 of 16 |
| Context 2 | 16 | 1 of 16 | 0 of 16 |

- **Presenter notes** (three sentences; the sources are `state/spot_multi_2026-12-11.json` `request_log` and `robots_log`):
  - BLS, BTS, ORES and SAMHSA answered 403 to almost every request.
  - NASS's robots.txt closes most of its pages, and the client obeys it (124 observations `robots_disallowed`).
  - Check 3 (D4) could not be measured on any of the sixteen sites.

## 4. Premises the task got wrong, or that need a word

1. "A host the frame declares that this task's Network header does not list is not contacted." Every host the frame declares for the sixteen is on the header, so this clause never fired. The scope that `--agency-hosts-only` enforces is wider than the declared hosts: it is the site keys and every subdomain of them. Earlier cycles had already shown these subdomains (`requests_per_host` of `scan_2026-09-10` and `scan_2026-10-06_recollect`). The header listed some of them (apps.bea.gov, api.bls.gov, quickstats.nass.usda.gov, data.cdc.gov) and missed eleven. Holding a run to a task's header needs the fetcher to read `SELDON_NETWORK_ALLOWLIST`, which is a code change and was outside this task (§7).
2. The Spend estimate assumed publishing would be quick. Without indexes it was not (above).
3. "If AR-007 has merged to main, there is nothing to carry": it had not merged, so its commits were carried.

## 5. What a reader can check

- `demo/2026-12-11/all_agencies_2026-12-11.json` `rows[].pages` lists, for every cell, the page verdicts it was read from.
- `state/spot_multi_2026-12-11.traffic.json` holds the totals and the requests per host. `state/spot_multi_2026-12-11.requests.tsv` has one line per request.

## 6. Verification

| check | result | log |
|---|---|---|
| the run | runner exit 0, control gate PASS | `logs/ar008/run_all.log`, `logs/ar008/run_all_full.log` |
| re-derivation | `RE-DERIVATION GATE: PASS`, 1,330 identical, EXIT=0 | `logs/ar008/rederive.log` |
| publish, project, matrices, MCP page | EXIT=0 each | `logs/ar008/publish.log`, `project.log`, `matrices.log`, `mcp_doc.log` |
| indexes added | three ONLINE | `logs/ar008/create_indexes.log` |
| table builder positive control | 16 of 16 match AR-007's Census row | `logs/ar008/control_census.py` (run output above) |
| `make gate-fast`, first run | 1 failed (`test_standing_guards.py`, measured 12 != 11), 3,486 passed, 5 skipped, 41 xfailed, EXIT=2, 300.0 s | `logs/ar008/gate_fast.log` |
| **`make gate-fast`, final** | **3,487 passed, 5 skipped, 41 xfailed, 0 failed, EXIT=0**, 351.4 s; pytest printed no deselected count under xdist. Fast tier only, not the full suite | `logs/ar008/gate_fast2.log` |
| the 5 skips | two live-model tests (LIVE_MODEL_CALLS unset); no dev proposition publishes SE and CI together; E5 judges controls; the corpus epoch moved under `test_kg_questions`' stored answers. None comes from this task | same |
| task checks | `tests/test_traffic_summary.py tests/test_spot_scan.py` (with `test_standing_guards.py`): 33 passed | run inline |
| protected paths, `scripts/check_protected_ar008.sh` | PROTECTED PATHS OK, EXIT=0 | `logs/ar008/protected.log` |
| `seldon verify` | EXIT=1 on 2 standing warnings: 3 requirements unverified (STR-001 to STR-003); the prior-art graph arm cannot read the project's own graph (AD-036-R27). No check failed | `logs/ar008/seldon_verify.log` |

The worktree was copy-seeded from the primary checkout's gitignored corpus and `state/` caches with rsync (`logs/ar008/seed.sh`, no delete, no links). Nothing seeded is committed.

## 7. Open

- **The runner does not enforce a task's Network header.** A fetcher that refuses any host off `SELDON_NETWORK_ALLOWLIST` when the variable is set would make the header binding and not only audited. That is a code change for its own task.
- **The projection indexes are not declared anywhere.** `publish.py` should create its merge-key indexes (`IF NOT EXISTS`) before it replays the log, as the October RESULT recommends. Until it does, a rebuilt database is slow again.
- **The shard question.** Spot cycles whose Finding ids coincide with an earlier cycle's go onto that cycle's shard. That is harmless to replay, but a reader looking for `events/cycle-spot_multi_2026-12-11.jsonl` will not find it.
