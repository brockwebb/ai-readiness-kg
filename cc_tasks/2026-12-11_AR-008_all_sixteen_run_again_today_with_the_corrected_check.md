# AR-008: all sixteen agencies and units are run again today with the corrected check, and today's table is written out

**Status:** proposed
**Author:** Desktop thread, 2026-12-11 10:08 EST, on the operator's word: "can we just rerun all the tests and only talk about today and not October and the December check? All I care about is that we found a bug, we fixed it. Let's just talk about today's results."
**Repo:** ai-readiness-kg. L4: commit on the task branch; the dispatcher merges on green.
**Governing:** AR-007 and its work on branch `worktree-unified-singing-blanket` (kept worktree `.claude/worktrees/unified-singing-blanket`): the sitemap index fix and the option that keeps a run on a body's own hosts; `cc_tasks/2026-09-19_spot_scan.md` (a run of named bodies on request); the operator's scope ruling of 2026-12-10 (only the things under the agency's control).
**Model:** primary
**Spend:** est. 0.25M tokens. Basis: no code change; one run of sixteen bodies in parallel by host, its re-derivation and publication (0.12M); one table and one short summary (0.13M). HARD CAP 0.4M: the operator's weekly allowance is nearly spent and he presents today. Near the cap, stop and write the RESULT with what exists.
**Network:** allowlist: www.bea.gov, apps.bea.gov, bjs.ojp.gov, www.bls.gov, api.bls.gov, www.bts.gov, www.census.gov, api.census.gov, data.census.gov, www2.census.gov, www.federalreserve.gov, www.eia.gov, api.eia.gov, www.ers.usda.gov, www.aphis.usda.gov, www.nass.usda.gov, quickstats.nass.usda.gov, nces.ed.gov, www.cdc.gov, data.cdc.gov, ncses.nsf.gov, www.ssa.gov, www.samhsa.gov, www.irs.gov, 127.0.0.1, localhost
**Framework layer served (DN-005 §5 rule 1):** DN-005 §2.2 Tier M, per body, for all sixteen bodies of the frame, on request.
**Exclusive:** yes
**Touches:** demo/2026-12-11/, state/, events/, docs/, mcp/, cc_tasks/
**Parts:** A 0.6, B 0.4.

Glob and read every sibling `*AR-008*ADDENDUM*.md` before starting. THE OPERATOR PRESENTS TODAY. Write the table file as soon as the run is judged, before publishing and before the RESULT.

## Why

The list-of-pages check was wrong for every site that uses a sitemap index, and AR-007 fixed it. The operator will not present results made with the faulty check. He wants one set of results, made today, for all sixteen, and nothing else on the slide. The cycle of record is not what he will show.

## Part A: the run

1. Carry AR-007's commits first (cherry-pick from `worktree-unified-singing-blanket`, as AR-007 carried AR-006's). If AR-007 has merged to main, there is nothing to carry. Change no code. If the run cannot be made without a code change, stop and say what and why.
2. Run all sixteen bodies of the frame today as one run on request (the multi-body form of `run.py --target`), with the option on that keeps each body on its own hosts as the frame declares them. Hosts in parallel, the standing manners per host (robots first, the per-host gap, the declared User-Agent). Controls first. A host the frame declares that this task's Network header does not list is not contacted: record it and carry on.
3. Re-derive (must print PASS). Then publish and project it as a run on request, never the cycle of record. If publishing would take more than ten minutes, write Part B first.
4. Keep the run's terminal output as `demo/2026-12-11/run_all_output_2026-12-11.txt`.

Acceptance:
- `check: test -f demo/2026-12-11/run_all_output_2026-12-11.txt` passes.
- `check: /opt/anaconda3/bin/python -m pytest tests/test_traffic_summary.py tests/test_spot_scan.py -q` passes.

## Part B: today's table

Write `demo/2026-12-11/all_agencies_2026-12-11.md` and the same content as `all_agencies_2026-12-11.json`:

1. One row per body and one column per check, in this order and with these numbers: 1 A5, 2 A6, 3 D4, 4 D1, 5 A1, 6 A3, 7 A4, 8 A10, 9 A11-declared, 10 A12, 11 A2, 12 A9, 13 A13, 14 F4, 15 B3, 16 A8. Each cell `pass`, `fail` or `could not measure`, by the DN-020 builder's rule (pass when at least one page passes and none fails; fail when any page fails; could not measure otherwise). Body names as short labels: BEA, BJS, BLS, BTS, Census, EIA, ERS, NASS, NCES, NCHS, NCSES, ORES (SSA), SOI (IRS), Fed MSU, SAMHSA CBHSQ, APHIS NAHMS.
2. Under the table, per level of the USAFacts ladder as DN-020 places the checks (the basics; Access 1; Access 2; Context 1; Context 2): how many of the sixteen pass every check at that level, counting as the DN-020 builder counts.
3. The run's start and end time, total requests, megabytes and seconds, and requests per host.
4. Three plain sentences at most on anything a presenter must know (for example, which sites refused the public client).

No comparison with any earlier run appears in these files. Earlier results stay in the record as history.

Acceptance:
- `check: test -f demo/2026-12-11/all_agencies_2026-12-11.md` passes.
- `check: test -f demo/2026-12-11/all_agencies_2026-12-11.json` passes.
- `check: test -f demo/2026-12-11/run_census.sh` passes.

## Why the checks above matter

AR-005, AR-006 and AR-007 did not merge: their task files carried no `check:` line, so the dispatcher had no recorded gate and blocked each branch `ungated`. This task carries their commits (Part A step 1). Its `check:` lines are what let the dispatcher merge it, and with it the whole stack, onto main. Record each Part with `seldon dispatch part-complete` at its boundary. Do not merge, push or complete by hand.

## Done when

- `all_agencies_2026-12-11.md` and `.json` exist, from a run made today with the corrected check, sixteen rows by sixteen checks.
- Re-derivation printed PASS. Protected paths unchanged. The cycle of record unchanged. `make gate-fast` EXIT=0.
- RESULT's first lines, in plain language: where the two files are, the run's totals, and anything not done and why.
