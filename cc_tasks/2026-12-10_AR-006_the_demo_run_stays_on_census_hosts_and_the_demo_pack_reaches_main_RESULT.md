# RESULT: AR-006, the demo run stays on Census's own hosts and the pack is rebuilt

**This branch will not merge by itself: the dispatcher will block it `ungated`, for the same reason it blocked AR-005. On Friday, run from `/Users/brock/GitHub/ai-readiness-kg/.claude/worktrees/gleaming-crunching-fog` unless the recipe in §5 has been run first.**

**The new run**, 10 December 2026, 18:08 to 18:15 EST, with the new option on:
- 308 requests and 6.97 megabytes, over 302 seconds from the first request to the last response.
- About one request a second on average, and at most 3 in any one second.
- 6 minutes 51 seconds in all, counting the checks run first on this computer.
- Three hosts, all Census: www.census.gov (265 requests), api.census.gov (29), data.census.gov (14). The run contacted nothing else.

**The homepage**, one load in Chrome on 9 December, unchanged from AR-005: 110 requests, 4.99 megabytes, 2.7 seconds, 13 hosts, about 41 requests a second.

**So one run is still more than one homepage visit, at a far slower pace.** It sends about 2.8 homepage visits' worth of requests and 1.4 visits' worth of data, over five minutes instead of under three seconds. The run sheet's spoken line says "about three homepage visits' worth of requests, spread over five minutes, about one a second".

**Why AR-005 did not merge.**
- The dispatcher merges a branch only on recorded evidence that a gate passed. AR-005's task file put no `check:` line under any Part, so its Stop gate ran zero checks, and this repository declares no `dispatch.gate_command` for the merge round to run instead.
- AR-006's task file has the same shape, so this branch will be blocked the same way.

**Why the first run touched nces.ed.gov at all.** A Census page links to `www.census.gov/programs-surveys/edge.html`, Census answers that address with a redirect to `nces.ed.gov/programs/edge/Home`, and the link check followed the redirect.

**Why the sitemap check came out "could not tell" for Census, when the cycle of record has a pass.** Census's `sitemap.xml` listed 5,408 addresses in September, the home page among them. Today it lists 347 help pages and none of the four Census pages checked. With no sitemap listing the page, the check needs every other place it looks to answer before it may say "fail". census.gov refused two of them (403 on `/.well-known/ai-plugin.json` and `/.well-known/mcp.json`, as it did in September), so the check says it cannot tell.

**Everything asked for was built.** Two things the task did not foresee:
- The new option moved 20 Census verdicts from "fail" to "could not tell": the five checks that read the department's data inventory, on each of four pages. Nothing else moved. The handout's top three fixes did not change.
- The task's "Done when" asks for the branch to merge. It cannot merge without the operator's override (§5).

Recall used: ai-readiness-kg:issue-d239a75e, ai-readiness-kg:2026-12-10_AR-005_friday_demo_pack_traffic_summary_census_run_and_the_demo_folder

---

**Task:** `cc_tasks/2026-12-10_AR-006_the_demo_run_stays_on_census_hosts_and_the_demo_pack_reaches_main.md`. No addendum: the glob `*AR-006*ADDENDUM*.md` matched nothing at session start.
**Session:** dispatched, headless, in the worktree `gleaming-crunching-fog`, from `0f33dcac`. Branch `worktree-gleaming-crunching-fog`. Not merged, not pushed, `seldon cc complete` not run (the dispatcher's, per the launch prompt).
**Framework layer served:** DN-005 §2.2 Tier M per body (one run of CENSUS on request, on the agency's own hosts), and the views of the framework a person reads.
**Spend:** zero model calls by the harness. Session tokens at the Part boundaries were 136,215 (A), 275,023 (B) and 322,877 (C) by `seldon dispatch part-complete`, against the 0.7M hard cap.
**Network:** one live run, started by `demo/2026-12-11/run_census.sh`. Every request it made is in `state/spot_census_2026-12-10b.requests.tsv`: www.census.gov, api.census.gov and data.census.gov only. Loopback (127.0.0.1, localhost) was used for the control fixtures and the tests, and Neo4j on localhost for the projection. All of these are inside the Network header. The MCP server `ai-readiness-kg` was refused at the tool gate by the header (`network_refused`, SEL-115), as it was for AR-005. §3 checks the same answers through the server's own `Tools` class.

## 1. Part A: AR-005's work is carried, and why it did not merge

**Carried.** AR-005's single commit `1a7c7e49` is on this branch as `46275f2b`.
- The task said to merge the branch. A merge commit was made, and `seldon dispatch part-complete` then refused it (SEL-143, AD-037-R31): the merge round rebases with a plain `git rebase`, which drops merge commits.
- Following the remedy the refusal names, the branch was reset to its fork and the commit cherry-picked. Nothing was rebuilt. There were no conflicts.

**The cause, read from Seldon's source.**
- `seldon/commands/dispatch_worktree.py`, around line 2499: with no evidence, the round blocks `ungated` when `dispatch.gate_command` is absent.
- The evidence sources, in order, are in `_r26_evidence` (line 1918): a declared pass record, the round's re-gate, a kept regate, a passing `gate_run` record for the tree, or a Stop gate that passed with at least one check run. AR-005 had none of these.
- AR-005's `dispatch_finished` (line 51112 of `seldon_events.jsonl` and before) records `stop_gate.checks_run: 0`, `parts_with_no_check_run: [A, B, C]`, and `merge.why`: "no Stop gate check ran, no re-gate ran and no pass record is declared, and the project declares no `dispatch.gate_command` to run".
- `seldon gate run` cannot make a record here either: the plan is `full` (`no_slices`), and `gate_plan._steps` refuses a full plan with no gate command.

**Is it a Seldon defect? Already filed; not filed again.** Factory's filing `c9b931e4` is this class exactly. It is `cc_tasks/2026-12-04_filing_from_factory_a_repository_can_be_adopted_for_dispatch_with_no_merge_gate_and_nothing_says_so_and_its_first_finish_with_no_evidential_check_is_blocked_ungated.md` in seldon. Its title: a repository adopted for dispatch with no merge gate is not told, and its first finish with no evidential check is blocked `ungated`. SEL-152 ruled it "fix" and it is still open. Filing it again would be a duplicate.

On this repository's side, the defect is the task files: AR-005's and AR-006's Parts carry no `check:` line. The rule is working as designed: an absent check denies.

**Decision: no `dispatch.gate_command` was added here.** Factory and critical-thinking-ai ended this class by declaring one (filing `c9b931e4`, item 2). It is the right fix for this repository too, but not in this task, for three reasons:
- It is outside this task's Touches list (`seldon.yaml`).
- It changes how every later task merges.
- A merge-round gate here runs in a worktree that lacks the gitignored corpus binaries. In this session's first gate attempt, `tests/test_requirements.py` failed on `corpus/pilot/aidrin-hiniduma-2024.pdf is not on disk` until the worktree was seeded from the primary checkout. Declaring `make gate-task` as the gate command would turn every evidence-less merge into a red re-gate rather than a green one.

The next task should declare a gate command that seeds as `scripts/jobs/airkg_daily_suite.sh` does, or should give every Part a `check:` line.

**Closing AR-005 and Issue `d239a75e`.**
- Seldon's means for work delivered by a successor is the `lands` edge, which Desktop wrote at registration: `6fbe9989 -[lands]-> 796e69e7`, via branch `worktree-clever-sprouting-wadler`.
- After that, `D.landed_remedy` says: "let it land, then supersede this task (`seldon task supersede`); do not redrive it".
- That step can only run after this branch reaches main, so it is in §5's recipe and was not run here.
- The kept worktree `clever-sprouting-wadler` was left for the dispatcher's sweep.

## 2. Part B: a run that stays on the agency's own hosts

**The option.** `run.py --target BODY --agency-hosts-only` (spot cycles only; without `--target` it is refused).
- `run.body_contact_scope` reads the frame DataFile named by `params.cycle.targets` (`state/scan_targets_fss_2026-09_v5.json`). It takes each named body's `hosts[].site_key`, adds loopback (`127.0.0.1`, `localhost`, `::1`), and hands the result to `manners.Fetcher(contact_scope=...)`.
- A body the frame gives no host is refused, rather than run with an empty scope.

**The frame's list for CENSUS differs in form from the Network header.**
- The frame declares one site key, `census.gov`, with `site_bound` "equal to the key, or ending in '.' + the key (RFC 6265 §5.1.3)", which `manners.same_site` already implements.
- That admits www, api, data and www2.census.gov, the header's four, and would also admit any other `*.census.gov`.
- The run contacted three hosts, all named in the header.

**What the option does.**
- `Fetcher._gate` checks the scope before the robots read, so a host outside it does not get even its `robots.txt` asked for.
- A redirect hop is stopped by an httpx request hook, which httpx calls before every request it sends, redirects included. The hops the server did answer still go on the request log. The first run's `edge.html` 301 is on the new run's log; nothing went to nces.ed.gov.
- Off by default: with no scope, no hook is installed and every call is what it was.

**How a check that is not attempted is recorded.**
- One new error class, `outside_body_hosts`: BLIND, not requested.
- Its note is the task's sentence verbatim: "not run: this check reads a site outside the agency's own (the department's data inventory, the federal data catalog)". The collector's observation carries it in `response.error`.
- Every rule reads a BLIND observation as "could not look", so the verdict is `error` ("could not tell"), never `fail`.
- No rule, verdict logic or manners setting changed.

The task said "the existing class for could not look". That kind exists (BLIND), and `error` is the existing verdict. No existing class name was true, so a new one was added:
- `robots_disallowed` would have filed a robots refusal nobody made.
- `off_host` is SCOPE, which lets a rule return `fail`.

The class set is pinned so growth is deliberate. The pins and the requirements tagger record the new member: `tests/test_scan_harness_v3.py`, `tests/test_scan_run_2.py`, and `scripts/tag_requirements.py` `UNMAPPED_ERROR_CLASSES`.

**The test.** `tests/test_agency_hosts_only.py`, three tests, loopback.
- Two real `http.server`s: host A `127.0.0.1:<a>`, the body's site; host B `localhost:<b>`, another host name.
- The real `Fetcher` and the real DCAT collector.
- Option on: zero requests reach B, the observation is `outside_body_hosts` with the reason, and A's redirect to B is not followed while its 302 is logged.
- Option off: B is read and the redirect followed, as before.
- The third test reads CENSUS's scope from the frame: `["census.gov"]`. It admits the four Census hosts and loopback, and refuses www.commerce.gov, catalog.data.gov, nces.ed.gov and `census.gov.example`.

**`run_census.sh`** always passes the option and now names AR-006 as the order it fulfils. Its last lines print "Websites this run contacted:" and the hosts from the run's own traffic file.

**Part B step 5:** the two answers are in the plain-language lines at the top. The evidence:
- nces.ed.gov: the first run's observation `obs_b4c86a0a10611467d1cfecbb`, a HEAD to `https://www.census.gov/programs-surveys/edge.html` whose response headers are NCES's (`frame-ancestors ... *.ed.gov`).
- The sitemap check: `RULE-A5-v2` on all four surfaces of both of today's runs. Parsed `sitemap.xml`: `url_count` 347 with `covers_product: false` today, against 5,408 with `covers_product: true` in `state/scan_2026-09-10.json`. The two `.well-known` probes were 403 (`refused`) on both dates.

No rule changed. The hand demonstration still works: today's retained `robots.txt` (`corpus/evidence/scan/3e/3e644e79…`) carries two SITEMAP lines.

## 3. Part C: the run, the pack, the figures

**The run.**
- `bash demo/2026-12-11/run_census.sh` ran once. It took the rerun letter: cycle `spot_census_2026-12-10b`.
- The control gate passed. 5 surfaces, 391 Findings.
- Its terminal output replaced `demo/2026-12-11/dry_run_output.txt`.
- The first run stays on the log as what it was: `state/spot_census_2026-12-10.json`, untouched.

**Against the first run,** exactly 20 verdicts moved, all from `fail` to `error`. They are D4, D3, B1, B4 and G4 on each of the four product surfaces, the checks that read www.commerce.gov's `data.json`. Totals moved from pass 16 / fail 60 / error 13 to pass 16 / fail 40 / error 33. catalog.data.gov was never reached this time: the first run reached it only after reading the department's inventory.

**Re-derived, published and projected,** in the order AR-005 used:
- `rederive.py --from state/spot_census_2026-12-10b.json`: `RE-DERIVATION GATE: PASS`, 391 re-derived, identical.
- `publish.py --from`: 693 Observation and 381 Finding events, appended to `events/cycle-spot_census_2026-12-10.jsonl`; 143 bodies promoted and 18 already committed. The shard is per day, and the ten Findings not written are identical by their content-derived ids to the first run's.
- `publish.py --project`: EXIT=0. Observations 22,110; findings 15,282; `findings_current` 6,185; `observed_on_missing_document` 0.
- `build_l0_matrices.py --cycle spot_census_2026-12-10b`: six spot matrices; of 130 Results, 0 failed.

**`get_body("CENSUS")`,** through `mcp/airkg_tools.Tools`:
- `latest: spot_census_2026-12-10b`, `latest_measured_on: 2026-12-10`.
- The cycle of record is unchanged at `scan_2026-10-07_composite_d`.
- The projection gate, `tests/test_framework_projection_roundtrip.py`, gave 10 passed, 0 skipped. The overview's own gate field read `unverified` only because that `Tools()` was built without a graph handle.

**The pack,** rebuilt by `scripts/friday_demo_build.py`, now defaulting to the new run. Build report: no failures; handout 2 pages. Every number comes from the run.
- The top three fixes are unchanged, measured from `spot_census_2026-12-10b`.
- `RUNSHEET.md` gains "What the hand check is" at the top, three sentences naming `https://www.census.gov/robots.txt` and its SITEMAP line. Its timings keep the 9:00 look at Terminal, because the run took 6 min 51 s against 6 min 54 s. Its spoken lines carry the new numbers and the closing host list. It is 40 lines, within the test's limit.
- `README.md` is updated for four slides and the figures.

**The figures,** drawn by code as SVG, with PNG copies made by `rsvg-convert`:
- `traffic.svg`, to scale, on slide 2 beside the table. Two six-minute axes of one length in seconds.
  - Top: 110 orange marks stacked inside the first 2.7 seconds.
  - Bottom: 308 black marks, each at its own time from the request log, stacked where two fall in one column.
  - The totals in words under each.
  - The homepage measurement has no per-request times, so its marks are stacked inside the 2.7 seconds, not placed at times nobody measured. The figure says so.
- `decision_support.svg`, on the new slide 3: three plain figures (Executive, Manager, Developer), each asking a question in grey, a box "The framework and the evidence", and an orange arrow back to each carrying a short, medium or long page.
- "What comes next" is slide 4.
- The slides carry the PNGs, because python-pptx 1.0.2 inserts raster pictures only.

**The folder test** (`tests/test_friday_demo.py`) now asserts four slides. It also holds both SVGs' words to `plain_hits` and asserts one mark per request: 110 and the run's 308.

## 4. Premises the task got wrong, and other findings

1. **"Merge branch `worktree-clever-sprouting-wadler` into this task's branch."** Seldon refuses a merge commit on a task branch (SEL-143). The work came in as a cherry-pick instead (§1).
2. **"The branch merges."** The task file carries no `check:` line, so it cannot, by the same cause as AR-005 (§1, §5).
3. **"The existing class for could not look."** There is an existing kind and verdict, but no existing class name that tells the truth (§2).
4. **The frame's host list** is a site key with a domain-match rule, not the header's four names (§2).
5. **Derived views that moved,** each regenerated by its own generator:
   - `docs/evidence/claims.yaml` and `docs/brief/E_architecture.md` cite `manners.py` and `run.py` by line.
   - `docs/design/mcp_over_the_graph.md` lists the new spot.
   - The standing guard's measured-cycle count moves from 9 to 10.
6. **A race in AR-005's `tests/test_traffic_summary.py`.** Its loopback server recorded each request after answering it, so the client could assert before the last append. The second gate saw 5 of 6 at the assert and 6 in the traceback. The server now records before it answers.
7. **Seen, not changed:** `tests/test_spot_scan.py` and `tests/test_adopter_path.py` fix `TODAY` (UTC) at import. A gate that starts before 00:00 UTC and reaches them after it fails four of their tests; this session's second gate did, at 19:00 EST. The rerun passed.

## 5. Not done, and the operator's recipe

Not done here: the merge, the push, `seldon cc complete`, superseding AR-005 and closing Issue `d239a75e`. The first three belong to the dispatcher. It will block this branch `ungated`, after which all of them need the operator.

**To put this on main before Friday.** Run in a shell, in `/Users/brock/GitHub/ai-readiness-kg`, in this order, after the dispatcher has recorded this task's block:

1. `git merge --ff-only worktree-gleaming-crunching-fog || git merge --no-edit worktree-gleaming-crunching-fog`
2. `seldon cc complete cc_tasks/2026-12-10_AR-006_the_demo_run_stays_on_census_hosts_and_the_demo_pack_reaches_main.md --ungated "task file carries no check: line and the repo declares no dispatch.gate_command (seldon filing c9b931e4); make gate-task EXIT=0 on the branch, logs/ar006_gate_task.log in the worktree"`
3. `seldon task supersede 796e69e7 --reason "landed by AR-006 (6fbe9989), which carries AR-005's commit replayed" --superseded-by 6fbe9989`
4. `seldon issue update d239a75e --state resolved --resolution-notes "AR-005's work reached main in AR-006 (6fbe9989)" --remediated-by 6fbe9989`

**If that is not done, on Friday:** open Terminal and paste `cd /Users/brock/GitHub/ai-readiness-kg/.claude/worktrees/gleaming-crunching-fog`. Then follow `demo/2026-12-11/RUNSHEET.md` from there; its line is `bash demo/2026-12-11/run_census.sh`.

## 6. Verification

Every log below is in the worktree's `logs/` (gitignored, local).

| check | outcome | log |
|---|---|---|
| `make gate-task` (fast tier plus re-derivation of every stored payload) | fast tier 3481 passed, 5 skipped, 41 xfailed, 0 deselected reported, 222 s; re-derivation 25 passed; EXIT=0 | `logs/ar006_gate_task.log` |
| `make guards` (a guard test changed) | 80 passed, 0 skipped, 0 xfailed, 0 deselected reported, 83 s; EXIT=0 | `logs/ar006_guards.log` |
| protected paths, `scripts/check_protected_ar006.sh` | PROTECTED PATHS OK, EXIT=0 | `logs/ar006_protected.log` |
| Part B tests after the first gate's failures | 165 passed, 0 skipped; EXIT=0 | `logs/ar006_refail.log` |
| first `make gate-task` (Part B, before the regenerations) | 4 failed (claims line cite, brief pack line cite, the class-set pin, the claims text), 3474 passed, 5 skipped, 41 xfailed; EXIT=2; fixed as §4 item 5 says | `logs/ar006_gate_task_B.log` |
| projection gate, `tests/test_framework_projection_roundtrip.py` | 10 passed, 0 skipped | run inline after the projection |
| the run | EXIT=0 | `logs/ar006_census_run.log`, `logs/run_census_spot_census_2026-12-10b.log` |
| re-derivation of the run | PASS, 391/391 identical, EXIT=0 | `logs/ar006_rederive.log` |
| publish, project, matrices | EXIT=0 each | `logs/ar006_publish.log`, `logs/ar006_project.log`, `logs/ar006_matrices.log` |
| pack build | `failures: []`, EXIT=0 | `logs/ar006_build.log` |

`seldon verify` (`logs/ar006_verify.log`) exits 1 on two warnings and no failure.
- Requirements: "3 requirement(s): 3 unverified".
- Prior-art own graphs: the prior-art graph arm can read none of the project's graphs (AD-036-R27).

Both are project-level and standing; neither involves a file this task wrote. Its Gate line reads "no gate command declared; no gate warning (AD-034-R36)", the state §1 describes.

The worktree was seeded with the gitignored corpus binaries and state caches before the gate, by `rsync -a` copy from the primary checkout, as `scripts/jobs/airkg_daily_suite.sh` does. None of them is committed.
