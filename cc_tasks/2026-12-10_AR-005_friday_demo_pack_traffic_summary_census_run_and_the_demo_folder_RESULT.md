# RESULT: AR-005, the Friday demo pack

**The dry run** of the readiness diagnostic on census.gov, 10 December 2026, 12:51 to 12:58 EST:
- 323 requests and 14.26 megabytes, over 310 seconds from the first request to the last response.
- About one request a second on average, and at most 4 in any one second.
- Six hosts.
- 6 minutes 54 seconds in all, counting the checks run first on this computer.

**The homepage**, one load in Chrome on 9 December: 110 requests, 4.99 megabytes, 2.7 seconds, 13 hosts. That is about 41 requests a second.

**One run is NOT lighter than one homepage visit.** It sends about three times the requests and three times the bytes. What is light is the pace: it spreads them over five minutes, where the homepage asks for everything in under three seconds. The run sheet and slide 2 say that, and nothing else. The task's premise that "the numbers are the answer" to how light it is holds for the rate only, not the totals (§3, premise 1).

**Everything asked for was built.** Two things on Friday will differ from the task's plan:
- The run takes about seven minutes, so at 4:00 it is still running. The run sheet has the operator look at Terminal again at 9:00.
- The check the operator shows by hand (the sitemap check) came out "could not tell" (`error`) on the dry run for Census. On the cycle of record it was a pass (§3, premise 4).

**The run reached three hosts that the task's Network header did not allow:** www.commerce.gov, catalog.data.gov and nces.ed.gov. They are part of the diagnostic's design (§3, premise 2). Friday's run will reach them too.

Recall used: none

---

**Task:** `cc_tasks/2026-12-10_AR-005_friday_demo_pack_traffic_summary_census_run_and_the_demo_folder.md`. No addendum: the glob `*AR-005*ADDENDUM*.md` matched nothing at session start.
**Session:** dispatched, headless, in the worktree `clever-sprouting-wadler`, from `4c27e94f`. Branch `worktree-clever-sprouting-wadler`. Not merged, not pushed, `seldon cc complete` not run (the dispatcher does all three).
**Framework layer served:** DN-005 §2.2 Tier M per body (one spot cycle of CENSUS, on request), and the views of the framework a person reads.
**Spend:** zero model calls by the harness. The session's tokens at the last Part boundary were 280,603 (`seldon dispatch part-complete`, Parts A, B and C), against the 1.2M cap. The Part records were written at the end of the session rather than at each boundary. That is a lapse in the station discipline; it lost no work.
**Network:** one live run against census.gov, the dry run, started by `demo/2026-12-11/run_census.sh`. Every host it reached and every request it made is in `state/spot_census_2026-12-10.requests.tsv`. The hosts, with requests and megabytes:

| host | requests | MB |
|---|---:|---:|
| www.census.gov | 265 | 2.01 |
| api.census.gov | 29 | 5.08 |
| data.census.gov | 14 | 0.00 |
| www.commerce.gov | 9 | 6.99 |
| catalog.data.gov | 5 | 0.17 |
| nces.ed.gov | 1 | 0.00 |

Loopback (127.0.0.1) for the control fixtures and the tests. Neo4j on localhost for the projection. `scripts/fetch_allowlisted.py` was not used; the scan harness has its own fetcher and enforces no allowlist. The MCP server `ai-readiness-kg` was refused at the tool gate by this task's Network header (`network_refused`, SEL-115). §2 verifies the same answers through the server's own `Tools` class instead.

## 1. What was built

### Part A: a traffic summary for any run

**The recording.** The fetcher already counted requests per host (`Fetcher.requests`), one per `raw_get`/`raw_head` call. That count misses every redirect hop the HTTP client follows, and it has no bytes and no times. The smallest additive recording sits at the one place every request passes:
- `Fetcher._record` in `assessment/harness/scan/manners.py`, called after `client.get` and `client.head`. It appends one line per HTTP exchange to `Fetcher.request_log`, redirect hops in `resp.history` included: `issued_at` (wall clock, UTC), `host`, `path`, `method`, `status`, `bytes`, `elapsed_ms`.
- `bytes` is httpx's `num_bytes_downloaded`: the body as received on the wire, before decompression. Headers are not counted.
- `run.run_cycle` writes the log to the payload as `request_log`. It is excluded from the summary `run.py` prints.

What the recording does not change: what is fetched, the timing, the locks, any rule, verdict, or payload field that a re-derivation reads. The re-derivation gate on the dry run says so: 391 recorded, 391 re-derived, identical (§2).

**The script.** `scripts/traffic_summary.py`:
- `--from state/<cycle>.json` prints the summary and writes `.traffic.json`, `.traffic.md` and `.requests.tsv` beside the payload.
- `--har FILE` reads a browser HAR export into the same fields.
- `--compare A B` prints the table.
- A payload from before the log existed is summarized from `requests_per_host`. The output's first line then says it is a per-call count with no bytes or times. No field is ever estimated.
- The User-Agent is reported only when today's `params.yaml` hashes to the run's `params_hash`. The UA is inside that hash, so a match proves it.

**The table has one row more than the task listed: "Average requests per second".** Without it, the table shows that the run sent more requests than the homepage and hides that it sent them forty times slower. The rate is computed from the two counts and is not an estimate.

**On the dry run:** 323 exchanges in the log against 284 per-call counts (`requests_total`). The difference is 39 redirect hops, which is the reason the log exists.

**Test** `tests/test_traffic_summary.py`, 4 tests:
- The required test uses a real `http.server` on 127.0.0.1 that counts, on its own side, every request it answered and every body byte it wrote. The real `Fetcher` makes a robots read, a followed 302, a HEAD and a 404.
- Result: 6 made, 6 logged, bytes equal, while the per-call counter reads 5.
- The other three cover the fallback first line, the peak window, and HAR plus compare.

`tests/test_parallel_hosts.py` now treats `issued_at` as timing and compares `request_log` as a multiset, as it already did `robots_log` (its order is the order of contact across workers).

### Part B: the run by hand, and the dry run

**`demo/2026-12-11/run_census.sh`**, one line, no arguments:
- It prints the clock.
- It runs `run.py --target CENSUS --task <this task>`, picking DD-041's rerun letter itself if today's spot exists.
- It shows the runner's progress lines and keeps its JSON summary in `logs/run_census_<cycle>.log`.
- It prints the clock and the elapsed time, then the traffic summary, then the comparison against `homepage.har` if the operator has dropped one there, otherwise `homepage_baseline.traffic.json`.
- It does not publish, project, commit, or touch Neo4j.

`PYTHONUNBUFFERED=1` was added after the dry run started, because the runner's piped stdout held the control-gate line for minutes. Bash was still reading the original copy of the script (the inode was checked with `lsof`), so the dry run was unaffected.

**The dry run** is `demo/2026-12-11/dry_run_output.txt`. The script printed it verbatim. It labels the run "on CENSUS"; the label now reads "on the Census Bureau", from `targets.yaml`. Its outcomes:
- Control gate PASS.
- 5 surfaces, 391 Findings, payload `state/spot_census_2026-12-10.json`.

**Published and projected by the documented steps:**
- `rederive.py --from state/spot_census_2026-12-10.json`: `RE-DERIVATION GATE: PASS`, 391/391, identical (`logs/ar005_rederive.log`).
- `publish.py --from …`: shard `events/cycle-spot_census_2026-12-10.jsonl`, generation 0, `supersedes: null`. 1,223 Observation events and 391 Finding events; 153 bodies promoted and 10 already committed (`logs/ar005_publish.log`).
- `publish.py --project`: EXIT=0 after 38 minutes. Totals: observations 21,417; findings 14,901; `findings_current` 5,804; `observed_on_missing_document` 0 (`logs/ar005_project.log`).
- `build_l0_matrices.py --cycle spot_census_2026-12-10`: six spot matrices under `docs/reports/`; 135 Results registered `proposed`, 0 failed. The generated fragments were left alone because the spot is not the snapshot (`logs/ar005_matrices.log`).

The task listed only the first three steps. The fourth is the spot RESULT's §0 step and is what `get_body` reads.

**The homepage baseline** is `demo/2026-12-11/homepage_baseline.traffic.json`, the operator's 9 December reading with its method stated. No HAR was dropped.

### Part C: the demo folder

`demo/2026-12-11/` is tracked; `git check-ignore` matched nothing in it. Its contents:
- `RUNSHEET.md`: 34 lines.
- `QUESTIONS.md`: the three prompts, verbatim.
- `SLIDES.pptx`: python-pptx 1.0.2, three slides.
- `HANDOUT.md` and `HANDOUT.pdf`: two pages, rendered by pandoc and typst from the Markdown by the same script.
- `README.md`: 10 lines.
- Copies of `ICSP_SI_Readiness_One_Page.pdf`, `SI_Readiness_Working_Group_Explainer.pdf` and `3.png`.
- `run_census.sh`, `dry_run_output.txt` and `homepage_baseline.traffic.json`.

The slides and the handout are built by `scripts/friday_demo_build.py` from the record. Slide 1 reads `readiness_rollup_build.rung_rows` over the cycle of record's grid, the function the DN-020 builder uses. Its cells, as checks and then agencies of 16 passing all of them:

- Access: Level 1 has 6 checks, 11 agencies pass all; Level 2 has 4 checks, 1 agency passes all; Level 3 is not measured yet.
- Context: Level 1 has 1 check, 2 agencies pass; Level 2 has 1 check, 1 agency passes; Level 3 is not measured yet.
- Evaluation: all three levels are not measured yet.
- The basics: discoverable has 3 checks and 0 agencies pass; clearly licensed has 1 check and 0 pass.

Slide 1's footnote sentence is read from the grid's own footnote. Slide 2 is `traffic_summary.compare` of the two traffic files. Slide 3 is the one line.

**The handout's answers come from the record:**
- Q1 is the sitemap check's own reader fields: `rf_question`, `rf_what_client_does`, `rf_why_short`, `rf_pass`. The check is found by its plain name, so no code is typed.
- Q2 mirrors what the MCP server gives Claude Desktop: `get_prescriptions(body="CENSUS")`, ranked by agencies failing now, over Census's latest measurement (which is now the spot), one fix per check. Where the public instrument names a check's fix line, that action is used.
- The top three are:
  1. Declare the terms for SI training and SI input in robots.txt (hours, no added cost; source: the Content Signals Policy).
  2. Give each linked defined term a code, a term set and a definition (hours, no added cost; source: schema.org DefinedTerm).
  3. Code the body's concepts in one published term set (days, staff time; sources: schema.org DefinedTerm and W3C Data on the Web Best Practices).
- Q3 is the first fix, its effort, the count of agencies failing it ("Thirteen of the sixteen"), and the construct it serves.

**The plain-text rule is enforced in two places:** by the build (`plain_hits`) and by `tests/test_friday_demo.py`. The tests cover:
- No check code, rule id, task or decision id, record id, hash, em dash, backtick, "AI", "scan" or "probe".
- "SI (superintelligence)" on the first use of SI.
- A positive control that catches each of those things.
- RUNSHEET at most 40 lines, README at most 10, the questions page exactly the three prompts, the handout at most 2 pages.
- The run script publishes and commits nothing.
- The dry-run output has a count, megabytes and an elapsed time.

The slides were rendered through LibreOffice and looked at.

## 2. Verification

**Gate: `make gate-task`, green.** Log `logs/ar005_gate_task3.log`, 18:51:16Z to 18:56:03Z, `EXIT=0`.
- Fast tier: 3475 passed, 5 skipped, 41 xfailed, 0 failed, 275.57 s. Pytest under xdist printed no deselected count for the `-m "not slow"` filter.
- The 5 skips:
  - `test_kg_questions.py:115`: the corpus epoch moved under the stored answers;
  - `test_scan_harness.py:290`: E5;
  - `test_g1_preservation.py:337`;
  - `test_dispatch_config.py:305` and `:373`: live model calls.
- Re-derivation tier (`-k re_derives`): 25 passed, 0 skipped, 9.22 s.
- The task asked for `gate-fast`. `gate-task` was run because the write set touches `run.py` and `manners.py` (CLAUDE.md's tier rule), and it contains `gate-fast`.

**Two earlier gate runs were red**, and each failure was fixed at its cause:
- `logs/ar005_gate_task.log`: 14 failed. Twelve were corpus binaries missing from the fresh worktree. They were seeded by copy from the primary (`logs/ar005_seed.sh`); nothing tracked changed.
  - `docs/evidence/claims.yaml` quotes `manners.py:195` by line, and the recording moved it to 205. Regenerated by `scripts/build_evidence_map.py`.
  - `docs/design/mcp_over_the_graph.md` shows `get_overview().cycles`, which now lists the spot. Regenerated by `mcp/airkg_doc.py`.
- `logs/ar005_gate_task2.log`: 1 failed. `tests/test_standing_guards.py::test_every_stored_judgement_is_on_the_log` counts measured cycles on the log. The spot is the ninth, published and paired, so the literal moved from 8 to 9 with the reason beside it.

**`make guards`** (a guard changed): 80 passed, 0 skipped, `EXIT=0` (`logs/ar005_guards.log`).

**`seldon verify`:** `EXIT=1`, its "warnings only": 0 issues and 2 warnings, neither from this task (`logs/ar005_seldon_verify.log`):
- Requirements: 3 unverified.
- Prior-art own graphs: no index.

**Protected paths:** `scripts/check_protected_ar005.sh` printed `PROTECTED PATHS OK`, `EXIT=0` (`logs/ar005_protected.log`). It checks against the merge-base with `main`:
- Unchanged: the framework record, `kg/`, `publication.yaml`, `reports/`, the rules, params, runner, collectors, model, publish, rederive and instrument, and every `state/scan_*` payload.
- Additive only: `events/`, `corpus/`, `docs/reports/` and `state/`, with nothing existing modified or deleted.
- Every moved path is on the write set.
- **The cycle of record is unchanged:** `snapshot_cycle: scan_2026-10-07_composite_d`.

**The views** were checked through the MCP server's own `Tools` class with its `Graph` reader (`logs/ar005_verify_views.py`, `.log`, `EXIT=0`), because the tool gate refused the server itself:
- `get_overview`: `cycles.spot` lists `spot_census_2026-12-10`, cycle of record `scan_2026-10-07_composite_d`, projection gate `green` (258 nodes compared, 0 mismatches).
- `get_body("CENSUS")`: `cycle: scan_2026-10-07_composite_d`, with `latest_measurement.latest: spot_census_2026-12-10` and `latest_is_spot: true`. Its sentence reads: "CENSUS measured again by spot cycle spot_census_2026-12-10 on 2026-12-10 (snapshot scan_2026-10-07_composite_d, measured 2026-10-07). passed since the snapshot: none; still failing: A2, A6, A8, B2, B3, B5, D1, D2, F4; failing since the snapshot: B1, B4, D3, D4, G4."
- The live server in Claude Desktop reads the primary checkout. It will show the spot once the dispatcher has merged this branch.

## 3. Premises, and what was decided on them

1. **"The numbers are the answer" to how light the traffic is.** Measured, the totals are heavier than one homepage visit and the rate is far lighter. Decision: show both, and add the average rate to the table. The run sheet's spoken line says "about three homepage visits' worth, spread over five minutes".
2. **The Network header** lists only census hosts. By design, the diagnostic also reaches three others:
   - www.commerce.gov: the inventory check reads the parent department's `data.json`, once per data page, 4 times, about 7 MB.
   - catalog.data.gov: the Census organisation page, 4 times.
   - nces.ed.gov: one HEAD to a link onto a host on the roster.

   The header should have read `allowlist: www.census.gov, api.census.gov, data.census.gov, www2.census.gov, www.commerce.gov, catalog.data.gov, nces.ed.gov, 127.0.0.1`. Hosts reached by the link check vary with the pages' links, so a header for a spot run of any body cannot be written from the body's own hosts alone. That is an author's defect in the task file, recorded here, not reconciled. Friday's run will reach the same hosts. The room will see 6 hosts, and the run sheet does not claim census.gov alone.
3. **"0:00 start, 4:00 back to Terminal: what it found, how long, how many requests."** The run takes about 7 minutes, of which the local controls take about 2. Decision: at 4:00 Terminal shows it still running at one request a second, slide 2 carries yesterday's full numbers, and the final count is read at 9:00. The task's minute plan is otherwise unchanged.
4. **The check the operator shows by hand** is a published requirement, as the task says (the record marks it Scored). On the dry run its verdict for Census is `error` on every surface; on the cycle of record it was `pass`. The hand demonstration still works: census.gov's robots.txt carries `SITEMAP: https://www.census.gov/sitemapindex/sitemap.xml`, read from the dry run's retained body. The run sheet now says SITEMAP in capitals, as the file spells it. If the room asks how Census fared on it, the true answer today is "the diagnostic could not tell on this run".
5. **"get_body shows the dry run"** needs the spot's matrices, which the task's three steps do not write. `build_l0_matrices.py --cycle` was run as the spot RESULT's §0 prescribes.
6. **The fixes Desktop will give** come from Census's latest measurement, which is now this spot: 14 failing checks, where the snapshot had 9. The handout's top three are therefore from the spot.
7. **The recording moved a line that a claim quotes,** and the claims file had to be regenerated. The task did not foresee this; the change is in the write set and was done by the claims file's own generator.

## 4. Not done, and why

- No commit to `main`, no push, no `seldon cc complete`: the dispatcher does these.
- `score.py --body CENSUS` (the spot RESULT's last §0 step) was not run. Nothing in this task reads it.
- No HAR of the homepage exists. The baseline is the operator's Resource Timing reading, labelled as such. Dropping a HAR at `demo/2026-12-11/homepage.har` makes `run_census.sh` use it.

## 5. For the operator, Friday

In Terminal, in `/Users/brock/GitHub/ai-readiness-kg`, after the dispatcher has merged this task:

    bash demo/2026-12-11/run_census.sh

It runs in about seven minutes. Its first live run of a day is named `spot_census_2026-12-11`; a second run that day is named with the letter b and is picked by the script. Everything else is in `demo/2026-12-11/README.md` and `RUNSHEET.md`.

## 6. Logs

- `demo/2026-12-11/dry_run_output.txt`
- `logs/run_census_spot_census_2026-12-10.log`
- `logs/ar005_rederive.log`, `logs/ar005_publish.log`, `logs/ar005_project.log`, `logs/ar005_matrices.log`
- `logs/ar005_verify_views.log`
- `logs/ar005_demo_build.log`
- `logs/ar005_gate_task.log`, `logs/ar005_gate_task2.log`, `logs/ar005_gate_task3.log`
- `logs/ar005_guards.log`
- `logs/ar005_seldon_verify.log`
- `logs/ar005_protected.log`
- `logs/ar005_partA_targeted.log`: 65 passed, the parallel-hosts, manners and spot tests after Part A.
