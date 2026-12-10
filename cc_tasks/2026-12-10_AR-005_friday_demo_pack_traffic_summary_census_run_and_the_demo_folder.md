# AR-005: the Friday demo pack: a traffic summary for a run, one hand-started Census run, and a demo folder a person can use

**Status:** proposed
**Author:** Desktop thread, 2026-12-10, on the operator's word of 2026-12-10 12:38 EST ("we need to do whatever we're doing for this supporting demo"; "initiate a rescan"; "create a folder, Friday demo"). The repository is baselined; this is the one task he asked for. Nothing else is opened by it.
**Repo:** ai-readiness-kg. L4: commit on the task branch; the dispatcher merges on green.
**Governing:** `cc_tasks/2026-09-19_spot_scan.md` and its RESULT (how one body is run on request); DN-020 and its section 10 (the USAFacts ladder, plain language for a lay reader); DN-014 (decision support, not a scanning tool); the operator's vocabulary ruling of 2026-10-16 ("readiness diagnostic", "check", never "scan" or "probe" in anything a person reads); SI, meaning superintelligence, never AI, in rendered text.
**Model:** primary
**Spend:** est. 0.9M tokens. Basis: Part A is one small script and at most one additive recording line with its test (0.3M); Part B is one run of one body and its publication (0.1M); Part C is six short generated files (0.5M). HARD CAP 1.2M: the operator has about 10% of his weekly allowance left. If the cap is near, stop, write the RESULT with what exists, and say what is missing.
**Network:** allowlist: www.census.gov, api.census.gov, data.census.gov, www2.census.gov, 127.0.0.1
**Framework layer served (DN-005 §5 rule 1):** DN-005 §2.2 Tier M, per body (one run of CENSUS on request), and the views of the framework a person reads.
**Exclusive:** yes
**Touches:** scripts/, assessment/harness/scan/, tests/, demo/2026-12-11/, state/, events/, docs/reports/, cc_tasks/
**Parts:** A 0.3, B 0.2, C 0.5.

Glob and read every sibling `*AR-005*ADDENDUM*.md` before starting.

## Why

The operator demonstrates the readiness diagnostic to the ICSP working group on Friday 2026-12-11. Ten minutes. He promised, in writing:

1. the results on the USAFacts framework (three tracks, three levels each, the basics first), every check mapped to its place;
2. a live run against census.gov with a clock and a count of every request, next to an ordinary visit to the census.gov homepage, so the room sees how light the traffic is. Some members tried to scare him off this work by invoking their security people. The numbers are the answer;
3. plain-language questions answered live through this repository's MCP server from Claude Desktop (decision support);
4. the same questions and answers on paper beforehand, as a handout and as the backup.

He does not know how to start a run by hand. He will not read anything long or coded. Everything in `demo/2026-12-11/` must be usable by a tired person in a hurry.

## Part A: a traffic summary for any run

Write `scripts/traffic_summary.py`.

- `--from state/<cycle>.json` prints, and writes beside the payload as `.traffic.json` and `.traffic.md`: start time, end time, elapsed seconds, requests in total and by host, bytes received in total and by host, mean and peak requests per second, and the User-Agent the run identified itself with.
- `--har <file.har>` summarizes a browser HAR export into the same fields (the homepage baseline).
- `--compare <a.traffic.json> <b.traffic.json>` prints one small table: rows requests, hosts contacted, megabytes, seconds, peak requests per second.
- Also write a request log for the run, one line per request: time, host, path, method, status, bytes (`.requests.tsv` beside the payload).

Count REQUESTS, not observations. First read how requests leave the harness (`scan/manners.py`, `scan/collectors/http.py`, `harness/fetch.py`) and whether the run already keeps a per-request record. If it does, read it. If it does not, add the smallest additive recording at the one place every request passes: no change to what is fetched, to timing, to any rule, verdict or payload field a re-derivation reads. One test with a loopback fixture: N requests made, N counted, bytes equal. If an exact count is not reachable inside this task's cap, fall back to counting observations and say so in the output's first line ("counted from observations; a link check or a retry may differ by a few"). Never print an estimate as a count.

Gate for Part A: `make gate-fast`. If the recording touched anything a re-derivation reads, `make gate-task`.

## Part B: one command a person starts by hand, and its first run is the dry run

Write `demo/2026-12-11/run_census.sh`. One command, no arguments, started from Terminal, no dispatcher involved:

- prints the wall clock at start;
- runs the diagnostic on CENSUS alone as `cc_tasks/2026-09-19_spot_scan_RESULT.md` section 0 describes (`run.py --target CENSUS`). Whatever the runner requires to be started (a task file, a licence, a rerun letter for a second run on one day), the script supplies it itself. The operator types one line;
- keeps the standing manners: robots first, the standing gap per host, the declared User-Agent;
- on finish prints the clock, the elapsed time, then `traffic_summary.py` for the run, then the comparison table against the homepage baseline below;
- does not publish, project or commit. It is a live run in front of a room and must not wait on Neo4j.

Then run it once, now. That run is the dry run. Keep its terminal output as `demo/2026-12-11/dry_run_output.txt`. Then publish and project THAT run by the documented steps (`rederive.py` must print PASS, `publish.py --from`, `publish.py --project`), so the MCP server's `get_body("CENSUS")` shows it beside the cycle of record. It is a per-body run and never the cycle of record.

Homepage baseline until a HAR replaces it. Write `demo/2026-12-11/homepage_baseline.traffic.json` from this measurement, labelled with its method: one load of https://www.census.gov/ in Chrome on 2026-12-09 about 13:10 EST, read from the browser's Resource Timing: 110 requests, 13 hosts, 4.99 MB, 2.7 seconds to load. Sizes of files from other hosts can read low by this method. If the operator drops a HAR at `demo/2026-12-11/homepage.har`, `run_census.sh` uses it.

## Part C: the demo folder

`demo/2026-12-11/`, tracked in git, never ignored. Every file readable by a person with no technical background: no check codes, no rule ids, no task ids, no file hashes, no em dashes, short sentences. Say "readiness diagnostic" and "check". Say "SI (superintelligence)" on first use, "SI" after.

1. `RUNSHEET.md`. One page, forty lines at most. Minute by minute for ten minutes: what to open, what to click, the one line to say.
   - 0:00 start `run_census.sh` in Terminal and leave it running.
   - 0:30 the framework slide.
   - 2:30 one check by hand in the browser: "the data page is in the site's list of pages". Open https://www.census.gov/robots.txt, find the Sitemap line, open the sitemap. That is all the check does. Use this one because the record marks it a published requirement; do not use the robots.txt crawler check, which the record marks not yet validated.
   - 4:00 back to Terminal: what it found, how long, how many requests. Open the homepage in the browser with developer tools on the Network tab for the live comparison. Then the traffic slide.
   - 6:00 Claude Desktop, the three questions in `QUESTIONS.md`.
   - 9:00 the last slide.
   - A last section, "If something breaks": the handout is the backup; `dry_run_output.txt` is yesterday's run.
2. `QUESTIONS.md`. Three prompts to paste into Claude Desktop, nothing else on the page:
   - "Using the ai-readiness-kg tools: in plain language, what does the check 'the data page is in the site's list of pages' test, why does it matter, and what does passing look like? Five sentences at most."
   - "Using the ai-readiness-kg tools: what are the top three things Census should fix first? For each, the fix in one sentence, the rough effort, and the source it rests on."
   - "Now explain the first one to an agency head in two sentences."
3. `SLIDES.pptx` (python-pptx if it imports; otherwise a PDF by the toolchain already here, and say so). Calibri, white background, black or grey text, orange for accent only. Three slides, built by a script from the record, no number typed by hand:
   - Slide 1, "Where the sixteen agencies stand": the grid. Columns Level 1, Level 2, Level 3. Rows Access (can a program get the data?), Context (can it understand what it got?), Evaluation (has anyone checked the answers it gives?), with the basics as a band underneath. In each cell: how many checks sit there and how many of sixteen agencies pass all of them, coloured by share passing; cells with no checks grey, labelled "not measured yet". Counts from the cycle of record exactly as the DN-020 builder reads them.
   - Slide 2, "What one run costs a website": the comparison table, one homepage visit against one run of the diagnostic on Census, from the dry run's traffic summary.
   - Slide 3, "What comes next": one line: a standard decision report in a fixed format, the same every time.
4. `HANDOUT.pdf`. Two pages at most. The three questions with answers written from the record (the plain-language fields of the check, the prescriptions for CENSUS with their effort bands and sources), the comparison table, one line saying effort and cost are rough relative bands and not a schedule or a budget, and the FCSM 26-01 disclosure line the DN-020 documents carry.
5. Copies of `reports/dn020/ICSP_SI_Readiness_One_Page.pdf`, `reports/dn020/SI_Readiness_Working_Group_Explainer.pdf` and `reports/figures/dn020/3.png`.
6. `README.md`. Ten lines: what each file is, and the one line that starts the run.

## Done when

- `demo/2026-12-11/run_census.sh` was run once and its output is in the folder with a request count, bytes and elapsed time.
- `get_body("CENSUS")` through the MCP server shows the dry run beside the cycle of record, and the projection gate is green.
- The six items of Part C exist and a reader finds no code, id or hash in them.
- `make gate-fast` EXIT=0. Protected paths unchanged. The cycle of record unchanged.
- RESULT's first lines, in plain language: the dry run's requests, megabytes and seconds; the homepage's; anything not built and why.
