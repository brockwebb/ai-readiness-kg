# RESULT — AR-007: the list-of-pages check follows a sitemap index, Census is run again today, and the two faulty December results are set aside

**Today's sixteen results for the Census Bureau** (run `spot_census_2026-12-11`, 11 December 2026): 1 A5 pass, 2 A6 fail, 3 D4 could not measure, 4 D1 fail, 5 A1 could not measure, 6 A3 could not measure, 7 A4 pass, 8 A10 pass, 9 A11-declared pass, 10 A12 pass, 11 A2 fail, 12 A9 pass, 13 A13 fail, 14 F4 fail, 15 B3 fail, 16 A8 fail. All sixteen match the cycle of record.

**What the run cost Census's websites:** 338 requests, 7.94 megabytes, 339.3 seconds from first request to last response (7 min 28 s with the checks run on this computer first), 3 hosts: www.census.gov (295 requests), api.census.gov (29), data.census.gov (14). Started 09:33:45 EST, finished 09:41:13 EST.

**The list-of-pages check on Census now matches what a person finds by opening the two files:** `https://www.census.gov/sitemap.xml` lists 347 pages, all under `/help/topics`; the index `https://www.census.gov/sitemapindex/sitemap.xml` names 14 files, and `/sitemapindex/census.xml` lists `/programs-surveys.html` and `/programs-surveys/acs.html`. Three of Census's four pages pass; the homepage reads "could not tell" because it is in no file read and one of the 14 files answered 503.

**October: 7 of the 16 agencies' recorded results for this check are unreliable:** BEA, BJS, ERS, NAHMSAPHIS (APHIS), NASS, NCHS and SOI. Each is a `fail` that rests on a sitemap index whose files were never opened. The other 9 stand. Nothing on the cycle of record was changed or re-judged; what to do with October is the operator's decision (table in §4).

**If the branch does not merge, read the files from** `/Users/brock/GitHub/ai-readiness-kg/.claude/worktrees/unified-singing-blanket/demo/2026-12-11/` (branch `worktree-unified-singing-blanket`): `census_row_2026-12-11.md`, `run_output_2026-12-11.txt`, `SET_ASIDE.md`.

Recall used: none. The recalled RESULTs (probe depth D0-r2, scan-harness v4, manners) set the frame the rule already encodes (an unobserved probe is never a pass or a fail), which this task kept rather than changed.

## 1. Where it stopped

Nothing stopped short. Parts A, B and C are done, the gate is green, and the RESULT was written after the gate, `seldon verify` and the protected-paths check had run to their EXIT lines. `seldon verify` exits 1 on three standing project warnings, none raised by a file this task wrote (§6). Parts were recorded with `seldon dispatch part-complete` (A, B, C; 226,895 tokens at the time, under the 0.45M cap). Not merged, not pushed, `seldon cc complete` not run: the dispatcher does those.

## 2. Part A: the collector follows an index

- AR-006's five commits (AR-005's carried in it) were cherry-picked from `worktree-gleaming-crunching-fog`, in order, no merge commit: `984be6e8`, `b6faf068`, `18b7207e`, `a3dd166b`, `3a61f1de`. Nothing was rebuilt.
- `assessment/harness/scan/collectors/sitemap.py` 0.1.0 → 0.2.0. When a fetched sitemap's root is `<sitemapindex>` (sitemaps.org protocol, "Using Sitemap index files"), the observation records `is_index: true` and `covers_product: false` (an index lists sitemaps, not pages), and each child is fetched through the same `Fetcher.raw_get` (robots first, the per-host gap, the AR-006 contact scope), each an Observation of its own carrying `listed_in`. A child on another site is recorded `sitemap_off_site` and not requested, as for a declaration. An index named by an index is followed one level more (`a5_discovery.index_max_depth: 2`); a child deeper than that is recorded `unprobed_over_cap`, not requested. A `.xml.gz` child is read with stdlib `gzip`; one that does not decompress or parse is `parse_error`. Collection for a surface stops once a file read lists the page.
- **The cap**, `a5_discovery.index_children_cap: 60` child sitemaps per surface. Why 60: the protocol sets no useful bound (an index may name 50,000), so it is a cost bound, grounded in the stored evidence of the cycle of record (§4): the indexes the sixteen bodies serve name 1, 2, 8, 9, 10, 12, 14, 56, 112 and 917 files. 60 reads every one in full except catalog.data.gov (112, a reference host) and www.cdc.gov (917, NCHS), at one request per second at most a minute per surface. A child past the cap is recorded `unprobed_over_cap`, so the check says "could not tell" there unless the page turns up first.
- **The rule did not change.** `RULE-A5-v2` already passes on any served sitemap whose `covers_product` is true, and already reads `unprobed_over_cap` and `parse_error` as BLIND: a file the site lists and nobody read makes absence unprovable ("could not tell"). Every list read and the page in none is still `fail`. A child that answers 404 is an observed answer (`http_4xx`, not blind) and counts as read, as for any other candidate.
- **Test first, loopback** (`tests/test_sitemap_index_followed.py`, a stdlib server over a tmp directory, virtual time): before the change 4 of 5 failed, the index case reading `fail` (`logs/ar007/test_before_change.log`, EXIT=1); after, 6 of 6 pass. Cases: the Census shape (robots names an index and a flat list, the page only in the last child) passes and every request to the host keeps the 1 s gap; the cap reached with the page unfound gives `error` ("could not tell") with the unread children recorded not requested; every list read and the page in none gives `fail`; nested index followed one level and no further; a gzipped child read; and the Part C withdrawals on the log.
- The `usp` (ultimate-sitemap-parser) import is kept though nothing calls it: the framework record pins it as A5's collector, and pyproject, the install closure and the adopter runbook follow that pin (removing it failed `test_adopter_path.py` and the tool-map regeneration in the first gate run). Removing it is a record change for a later task, named in §7.

## 3. Part B: Census run again today

- `bash demo/2026-12-11/run_census.sh` ran once (it now names AR-007 as the order it fulfils). Cycle `spot_census_2026-12-11`, contact scope Census hosts plus loopback, control gate PASS. Terminal output kept as `demo/2026-12-11/run_output_2026-12-11.txt`.
- Re-derived: `rederive.py --from state/spot_census_2026-12-11.json`: `RE-DERIVATION GATE: PASS`, 391 re-derived, identical (`logs/ar007/rederive.log`).
- Published: `publish.py --from`: 1,253 Observation and 391 Finding events on `events/cycle-spot_census_2026-12-11.jsonl`, generation 0, `supersedes: null`, `findings_evidence_unretained: 0` (`logs/ar007/publish.log`).
- Projected: `publish.py --project`, EXIT=0. Observations 23,363; findings 15,673; `findings_current` 6,568; `findings_withdrawn` 30 (the 22 DD-066 ones and this task's 8); `withdrawn_unresolved` 0; `observed_on_missing_document` 0 (`logs/ar007/project.log`).
- `build_l0_matrices.py --cycle spot_census_2026-12-11`: six spot matrices under `docs/reports/`; 130 Results registered, 0 failed; generated fragments left alone because the spot is not the snapshot (`logs/ar007/matrices.log`). The MCP tool page `docs/design/mcp_over_the_graph.md` was regenerated by `mcp/airkg_doc.py` because its spot-cycle list gained the run.
- `demo/2026-12-11/census_row_2026-12-11.md` has the times, cost and sixteen cells. Census's A5 observations today: `/sitemapindex/census.xml` lists the two flagship pages (15,150 and 14,943 entries on the two reads; the file is served dynamically), `/sitemapindex/datasets.xml` lists `/data/datasets.html`; the homepage was in none of the 13 child files read and `/quickfacts/fact/sitemap/US/PST045217` answered 503.
- The cycle of record is unchanged (`docs/reports/publication.yaml` `snapshot_cycle: scan_2026-10-07_composite_d`; `scripts/check_protected_ar007.sh` asserts it and every `state/scan_*` payload byte-identical).

## 4. Part C: the faulty results set aside, and what October is worth

**Set aside.** The eight A5 Findings on CENSUS from `spot_census_2026-12-10` (4) and `spot_census_2026-12-10b` (4), each `error`, carry a `finding_withdrawn` event on `events/cycle-spot_census_2026-12-10.jsonl` (the shard they sit on), written by `scripts/withdraw_dec10_census_a5_findings.py`, with `replaced_by: spot_census_2026-12-11` and the reason. **Why this means:** the record has three for a result that must not be read. Supersession belongs to a later JUDGEMENT of the same evidence, and nothing re-judged these observations: the children were never fetched, so no re-judgement could reach them, and the replacement is a new collection. An Issue is a note the projection does not read. `finding_withdrawn` (`scan/publish.py::WITHDRAWN_EVENT`, first used by `scripts/withdraw_rj3_g1d_findings.py` for DD-066) is read by the projection: `withdrawn` true, `withdrawn_reason` set, `current` false. Every Observation, Finding line and body is kept. `demo/2026-12-11/SET_ASIDE.md` says it in five lines.

**October, from stored evidence only, no request to any agency.** The cycle of record `scan_2026-10-07_composite_d` takes A5 from its base, whose A5 Findings are `scan_2026-09-10_rj5`'s over the observations of `scan_2026-09-10` (all 281 A5 observations cited by its 52 A5 Findings were found in `state/scan_2026-09-10.json`). Each sitemap body was read from the content-addressed store and its root element checked (`<sitemapindex>` or `<urlset>`). Agency cell by the DN-020 rule over the body's rows.

| body | file(s) read, stored evidence of scan_2026-09-10 | index or page list | recorded result (agency cell) | can it be trusted |
|---|---|---|---|---|
| BEA | `https://www.bea.gov/sitemap.xml` (index, 9 entries) | index | fail | no: the fail rests on an index whose files were never read |
| BJS | `https://bjs.ojp.gov/sitemap.xml` (index, 10 entries) | index | fail | no: the fail rests on an index whose files were never read |
| BLS | none served | - | could not measure | yes, as "could not measure": no list could be read (refused or unanswered), so nothing rests on an index |
| BTS | none served | - | could not measure | yes, as "could not measure": no list could be read (refused or unanswered), so nothing rests on an index |
| CENSUS | `https://www.census.gov/sitemap.xml` (page list, 5408 entries); `https://www.census.gov/sitemapindex/sitemap.xml` (index, 14 entries) | index | pass | yes: the page was found in a page list that was read (two pages read "could not tell" beside an unfollowed index; the cell is unaffected) |
| DRSMSU | none served | - | fail | yes: no list served |
| EIA | `https://www.eia.gov/sitemap.xml` (page list, 133 entries) | page list | fail | yes: every list declared was a page list and was read |
| ERS | `https://www.ers.usda.gov/sitemap.xml` (index, 8 entries); `https://www.ers.usda.gov/sitemaps/index/sitemap.xml` (index, 1 entries) | index | fail | no: the fail rests on an index whose files were never read |
| NAHMSAPHIS | `https://www.aphis.usda.gov/sitemap.xml` (index, 2 entries) | index | fail | no: the fail rests on an index whose files were never read |
| NASS | `https://www.nass.usda.gov/sitemap.xml` (index, 2 entries) | index | fail | no: the fail rests on an index whose files were never read |
| NCES | `https://nces.ed.gov/programs/coe/sitemap.xml` (page list, 109 entries); `https://nces.ed.gov/programs/digest/sitemap.xml` (page list, 808 entries) | page list | fail | yes: every list declared was a page list and was read |
| NCHS | `https://www.cdc.gov/wcms-auto-sitemap-index.xml` (index, 917 entries) | index | fail | no: the fail rests on an index whose files were never read |
| NCSES | `https://ncses.nsf.gov/sitemap.xml` (page list, 431 entries) | page list | pass | yes: the page was found in a page list that was read |
| ORES | none served | - | could not measure | yes, as "could not measure": no list could be read (refused or unanswered), so nothing rests on an index |
| SAMHSACBHS | `https://samhsa.gov/sitemap.xml` (page list, 3195 entries); `https://www.samhsa.gov/sitemap.xml` (page list, 3195 entries) | page list | fail | yes: every list declared was a page list and was read |
| SOI | `https://www.irs.gov/sitemap.xml` (index, 12 entries) | index | fail | no: the fail rests on an index whose files were never read |

**Seven of the sixteen recorded results for this check are unreliable: BEA, BJS, ERS, NAHMSAPHIS, NASS, NCHS, SOI.** Each is `fail`, and each rests on an index whose files the collector never opened, so the page may be listed and the check could not see it. The nine others stand: CENSUS, NCSES pass on a page list that named the page; EIA, NCES, SAMHSACBHS fail on page lists that were read in full; DRSMSU fails with no list served; BLS, BTS, ORES could not be measured because no list could be read at all, which an index fix does not touch. Of the three reference hosts outside the sixteen, NIST's `fail` on www.nist.gov rests on an index of 56 files and is unreliable the same way; data.gov's catalog.data.gov (an index of 112) was recorded "could not tell", which stands; GSA reads page lists only. Nothing on the cycle of record was re-judged or changed; this is a finding for the operator. A re-measurement of A5 for the seven, with collector 0.2.0, is the means to replace them (NCHS's 917-file index exceeds the cap of 60 and would read "could not tell" unless the page is found first).

## 5. Premises the task got wrong, or that need a word

1. "The two runs of 2026-12-10 said 'could not tell' for this check on CENSUS" holds, but the unread index was not the only cause: both `.well-known` probes answered 403 (`refused`, BLIND) on every surface, and RULE-A5-v2 reads one blind probe as "could not tell" when the page is not found. Following the index is what turns three pages into `pass`; the 403s would have kept them "could not tell" otherwise.
2. "the hand evidence: /sitemap.xml (347 pages, all under /help/topics)": confirmed from today's stored body, 347 of 347.
3. On 10 September Census's flat `sitemap.xml` listed 5,408 pages and named the flagship page, which is why October recorded Census A5 `pass`: the pages moved into the index between September and December. So the October Census `pass` is right for its date, and the December "could not tell" was the instrument.
4. The task's Spend line assumed one read of stored evidence for sixteen bodies; it was one JSON read plus content-addressed bodies, as assumed.
5. The MCP server `ai-readiness-kg` was refused at the tool gate by the Network header (`network_refused`); the cycle of record and evidence were read from `state/` and `corpus/evidence/` directly.

## 6. Verification

| check | result | log |
|---|---|---|
| new test before the change | 4 failed, 1 passed, EXIT=1 (the index case read `fail`) | `logs/ar007/test_before_change.log` |
| `make gate-task`, first run (before the fixes below) | 6 failed, 3480 passed, 5 skipped, 41 xfailed, EXIT=2 | `logs/ar007/gate_task.log` |
| `make gate-task`, second run | 1 failed (`test_mcp_server.py`, the MCP page), 3486 passed, 5 skipped, 41 xfailed, EXIT=2 | `logs/ar007/gate_task2.log` |
| **`make gate-task`, final** | fast tier: **3487 passed, 5 skipped, 41 xfailed**, 0 failed, 291.8 s; re-derivation tier (`-k re_derives`): **25 passed**, 12.8 s; **EXIT=0**. pytest printed no deselected count under xdist | `logs/ar007/gate_task3.log` |
| the 5 skips | E5 judges controls; no dev proposition publishes SE and CI together; corpus epoch moved under `test_kg_questions` stored answers; two live-model tests (LIVE_MODEL_CALLS unset). None is this task's; the projection round-trip test ran (Neo4j up) | same |
| protected paths, `scripts/check_protected_ar007.sh` | PROTECTED PATHS OK, EXIT=0 | `logs/ar007/protected.log` |
| `seldon verify` | EXIT=1, 3 warnings, all standing: two proposed tasks (AR-008, AR-009) name task files not on this branch; 3 requirements unverified (STR-001..003); the prior-art graph arm cannot read the project's own graph (AD-036-R27). No check failed | `logs/ar007/seldon_verify.log` |
| the run | EXIT=0 | `logs/ar007/run_census.log`, `logs/run_census_spot_census_2026-12-11.log` |
| re-derivation of the run | PASS, 391/391 identical, EXIT=0 | `logs/ar007/rederive.log` |
| publish, project, matrices | EXIT=0 each | `logs/ar007/publish.log`, `logs/ar007/project.log`, `logs/ar007/matrices.log` |
| withdrawal | 8 selected, 8 written, EXIT=0 | `logs/ar007/withdraw.log` |

The tier was `gate-task` because the write set touches `collectors/` and `params.yaml`.

**What the first gate run caught, and what changed.** (1) `test_resnapshot_rj4.py` counted every `finding_withdrawn` on the log as DD-066's 22; its three tests now select that decision's withdrawals by cycle (`scan_2026-09-10_rj3`), every assertion kept, and this task's 8 are asserted in `tests/test_sitemap_index_followed.py`. (2) `test_standing_guards.py` counts measured cycles; 10 → 11 with a comment naming the run. (3) Three failures came from removing the dead `usp` import; it was restored (§2). (4) `docs/design/scan_tool_map.md` regenerated by `scripts/scan_tool_map.py` for the collector's new version and its `gzip` import.

**Worktree seeding.** The gate needs the gitignored corpus binaries and `state/` caches; they were copied (rsync, no delete) from the primary checkout into this worktree. Nothing seeded is committed.

## 7. Open

- Re-measure A5 for BEA, BJS, ERS, NAHMSAPHIS, NASS, NCHS, SOI (and the reference host NIST) with collector 0.2.0, if the operator wants October's A5 replaced. NCHS needs a decision on the cap (917 children).
- The `usp` import in `collectors/sitemap.py` is presence-only; the framework record's A5 collector pin, pyproject, the install closure and the runbook name it. Aligning the record with what the collector does is a record change.
- The worktree was copy-seeded from the primary's gitignored corpus and `state/` caches (rsync, no delete) so the gate could run; nothing seeded is committed.
