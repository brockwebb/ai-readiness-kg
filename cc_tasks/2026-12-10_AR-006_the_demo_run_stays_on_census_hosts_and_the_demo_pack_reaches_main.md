# AR-006: the demo run stays on Census's own hosts, the pack is rebuilt from that run, and the work reaches main

**Status:** proposed
**Author:** Desktop thread, 2026-12-10 15:35 EST, on the operator's word after reading AR-005's dry run: "We're only talking about the census site. Only the things under agency control." "Let's just fix it and do it right."
**Repo:** ai-readiness-kg. L4: commit on the task branch; the dispatcher merges on green.
**Governing:** AR-005 (`cc_tasks/2026-12-10_AR-005_friday_demo_pack_traffic_summary_census_run_and_the_demo_folder.md`) and its RESULT on branch `worktree-clever-sprouting-wadler` (kept worktree `.claude/worktrees/clever-sprouting-wadler`, head `1a7c7e49`); Issue `d239a75e` (merge_blocked, reason `ungated`); the operator's scope ruling above; the vocabulary rulings AR-005 cites.
**Model:** primary
**Spend:** est. 0.4M tokens. Basis: AR-005 built the same pack for 0.28M; this is one scope option with a test, one more run, a regeneration, and two drawn figures. HARD CAP 0.7M: the operator has 9% of his weekly allowance left. Near the cap, stop and write the RESULT with what exists.
**Network:** allowlist: www.census.gov, api.census.gov, data.census.gov, www2.census.gov, 127.0.0.1, localhost
**Framework layer served (DN-005 §5 rule 1):** DN-005 §2.2 Tier M, per body (one run of CENSUS on request, on the agency's own hosts), and the views of the framework a person reads.
**Exclusive:** yes
**Touches:** scripts/, assessment/harness/scan/, tests/, demo/2026-12-11/, state/, events/, docs/, mcp/, cc_tasks/
**Parts:** A 0.2, B 0.3, C 0.5.

Glob and read every sibling `*AR-006*ADDENDUM*.md` before starting.

## Why

AR-005 built the Friday demo pack and its work is good. Two things are wrong, and both were the task file's fault, not the session's.

1. **Scope.** The dry run reached www.commerce.gov (the department's data inventory, 7 of the run's 14 megabytes), catalog.data.gov and nces.ed.gov. The operator promised the room a run on census.gov. He will stand in front of people who have tried to scare him off this work with their security offices; a run that touches hosts he did not name is the one thing he cannot have. The demo run touches Census's own hosts and nothing else.
2. **The merge.** AR-005 did not merge (`ungated`), so nothing it built is on main and the operator would have to run from a worktree path.

The demo is Friday 2026-12-11. This task is the last change before it.

## Part A: carry AR-005's work, and learn why it did not merge

1. Merge branch `worktree-clever-sprouting-wadler` into this task's branch first, so everything AR-005 built is here. Do not rebuild any of it.
2. Find out what `ungated` means to the dispatcher (read the seldon source for that merge reason, `~/GitHub/seldon`) and what a session must do for its branch to merge. Do that for this task, at each Part boundary and not at the end. Write the cause in the RESULT in two plain sentences. If the cause is a Seldon defect, file it as a report in `~/GitHub/seldon/cc_tasks/` and work within the rule; do not change Seldon.
3. When this task's branch merges it carries AR-005's commits. Close AR-005 and Issue `d239a75e` by the means Seldon provides for work delivered by a successor, with this task named as the reason. Leave the kept worktree for the dispatcher's sweep unless Seldon's own procedure says to remove it.

## Part B: a run that stays on the agency's own hosts

1. Add one option to the run (`run.py`, passed through by `demo/2026-12-11/run_census.sh`): the run may contact only the hosts of the body it names, as the frame declares them, plus loopback for the controls. For CENSUS that is the Census hosts in this task's Network header; read the real list from the frame and say in the RESULT if it differs.
2. A check whose evidence lives on a host outside that list is not attempted. It is recorded with the existing class for "could not look", with one plain reason: "not run: this check reads a site outside the agency's own (the department's data inventory, the federal data catalog)". It is never a fail and never counts against the body. No rule, verdict logic or manners change. A redirect that leaves the allowed hosts is not followed, and is recorded the same way.
3. One test, loopback: a body whose frame names host A, a check that would read host B; with the option on, zero requests reach B and the check carries the reason above; with the option off, behaviour is exactly as before.
4. `run_census.sh` uses the option always. Its last lines print the hosts contacted, so the room sees the list: Census hosts only.
5. Say in the RESULT, in one sentence each, why the first dry run touched nces.ed.gov at all, and why the sitemap check ("the data page is in the site's list of pages") came out "could not tell" for Census on that run when the cycle of record has a pass. The operator shows that check by hand on Friday. Report the cause; change no rule.

Gate: `make gate-task` (the run path changed).

## Part C: run it again, rebuild the pack from that run, draw two figures

1. Run `bash demo/2026-12-11/run_census.sh` once. It is the second run of CENSUS today, so it takes the rerun letter. Keep its terminal output as `demo/2026-12-11/dry_run_output.txt`, replacing the first. Re-derive (must print PASS), publish and project it as AR-005 did, so the MCP server's `get_body("CENSUS")` shows it. The cycle of record does not change. The first dry run stays on the log as what it was.
2. Regenerate `SLIDES.pptx`, `HANDOUT.pdf`, `HANDOUT.md`, `RUNSHEET.md` and `README.md` from the new run by the scripts AR-005 wrote. Every number comes from the run. Whatever the totals are, say them straight: if the run sends more requests than one homepage visit, the spoken line says how many homepage visits' worth and over how long. The run sheet's timings follow the new run's length.
3. `RUNSHEET.md` gains one short section at the top, "What the hand check is", three sentences: one check of the diagnostic does nothing more than read a public file; the operator does the same thing by hand in the browser so the room sees there is nothing hidden; here is the file and the line to point at.
4. Two figures, drawn by code as SVG and placed in the slides (PNG copies beside them in the folder). White background, black and grey, orange for accent, no logos, no seals, no robot mascots, no em dashes, no "AI".
   - `traffic.svg`, DRAWN TO SCALE FROM THE DATA, on slide 2 beside the table. Two horizontal time axes of the same length in seconds, one above the other, as long as the run. Top, "One visit to the census.gov homepage": one mark per request, all of them inside the first 2.7 seconds, so they pile into one dense stack at the left edge. Bottom, "One run of the readiness diagnostic": one mark per request at its real time from the request log, a thin even line across the minutes. Under each, the real totals in words: requests, megabytes, seconds, requests per second. A reader sees both truths at once: more requests in total, forty times slower. Nothing in the figure is decorative and nothing is estimated.
   - `decision_support.svg`, on a new slide 3, before "What comes next" (which becomes slide 4). Title "Ask in plain language, get an answer at your level". Left: three plain figures, "Executive", "Manager", "Developer", each asking a question. Centre: a box, "The framework and the evidence". An orange arrow back to each carrying a page of a different length: short, medium, long.
5. The test AR-005 wrote that no file in the folder carries a code, id, hash, em dash or "AI" covers the new files.

## Done when

- `demo/2026-12-11/run_census.sh` ran once more; its request log names only Census hosts and loopback; the count, megabytes, seconds and host list are in the folder.
- `get_body("CENSUS")` through the MCP server shows the new run; the projection gate is green; the cycle of record is unchanged.
- Slides (four), handout, run sheet and README are rebuilt from the new run, with the two figures.
- `make gate-task` EXIT=0. Protected paths unchanged.
- The branch merges. If anything stops the merge, the RESULT's first line says so and says the exact folder the operator runs from instead.
- RESULT's first lines, in plain language: the new run's requests, megabytes, seconds and hosts; the homepage's; why AR-005 did not merge; the two one-sentence answers of Part B step 5; anything not built and why.
