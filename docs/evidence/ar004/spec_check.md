# AR-004 Part B: the spec-check filing `7fdc8f63`, each check re-run and answered

Filing: `cc_tasks/2026-11-26_filing_from_factory_spec_check_found_components_not_at_spec.md` (factory FAC-15's
spec check of 2026-11-26, six checks not at spec). Each command below was re-run on 2026-12-02 from this task's
worktree (`.claude/worktrees/quizzical-puzzling-clover`, branch `worktree-quizzical-puzzling-clover`, base main
`b6acf1a1`). The factory probe is `/Users/brock/GitHub/factory/scripts/spec_probe.py`.

| # | component: check | was | now | answer |
|---|---|---|---|---|
| 1 | dispatcher: `dispatch_not_stopped` | WARNING | WARNING until the next green daily run | **fixed** (cause; Part A) |
| 2 | dispatcher: `launchd_label_declared` | WARNING | exit 0 | **fixed** |
| 3 | systems engineering documents: `projections_declared` | WARNING | exit 0 | **fixed** |
| 4 | seldon project: `seldon_verify` | WARNING (Blocks and waits) | the filed finding cleared; a different warning remains | **fixed** (the filed one), **declined** (the remaining one) |
| 5 | seldon project: `seldon_yaml_project_new_blocks` | WARNING | exit 0 | **fixed** |
| 6 | squiddy graph `graphs/ai-readiness`: `artifacts_match_spec` | CRITICAL | exit 1 | **declined** |

## 1. `dispatch_not_stopped`: fixed at the cause

The stop file is written by this repository's daily suite (`scripts/jobs/airkg_daily_suite.sh`) on a red run and
removed by the same job on the next green one; nothing else touches it, and this task did not. The red was one
test, `tests/test_brief_pack.py::test_full_pack_regenerates_byte_for_byte_and_nothing_else_is_there`, and its
cause is fixed in Part A (`docs/evidence/ar004/part_a.md`): the brief pack read a ResearchTask's live state from
Neo4j into a committed page. The check reads `exit 1` until the first daily run on a main that carries this
task; that run lifts the stop by its own rule (F-026: a stop is reported, never lifted by hand).

## 2. `launchd_label_declared`: fixed with `seldon dispatch adopt`

Re-run: `spec_probe.py keys seldon.yaml dispatch.launchd_label` → `seldon.yaml has no dispatch.launchd_label`,
exit 1. Dry run first, as the task says: `seldon dispatch adopt --dry-run --yes` proposed the label
`com.brock.blank-dispatch` (from the project's `seldon init` slug `blank`), which is not the loaded job;
`launchctl list` shows `com.brock.airkg-dispatch` loaded, and `scripts/jobs/com.brock.airkg-dispatch.plist` is its
plist. So adopt ran with `--label com.brock.airkg-dispatch`; with that label the plist already exists and adopt
wrote none.

Adopt's dry run would also have written `dispatch.candidacy_headers: [Spend, Network]`, the kit-wide minimum.
Read against seldon `seldon/core/dispatch.py:81-87`: a project with no `candidacy_headers` key keeps
`REQUIRED_HEADERS` (Spend, Network, `Framework layer served`), and adopt never rewrites a present key. Writing the
minimum would have silently dropped this repository's third header (DN-005 §5 rule 1, the CLAUDE.md three-header
rule) and changed which task files are candidates. So the key was written BY HAND first, with the three headers
the absent key meant, and adopt then left it alone. The other keys adopt added are the kit's copies, behaviour-
neutral against the absent-key defaults: `stuck_after_passes_by_criterion: {dirty_tree: 1}` (the default map
holds the same entry, `dispatch.py:850`), `ooda_grace_s: 0` (off, the default), and `jobs.dispatch` log caps.

After: `seldon.yaml: dispatch.launchd_label present`, exit 0.

## 3 and 5. `projections_declared` and `seldon_yaml_project_new_blocks`: fixed with `seldon project new .`

Re-run: `docs.projections` absent (exit 1); `environment.packages, desktop_commit.scan.command,
decisions.repository` absent (exit 1). The kit's command for these is `seldon project new`, which "acts only where
the project lacks what it produces". Its report on this repository:

    git ok, init ok, ignore ok, refspec changed (remote.origin.fetch += +refs/seldon/*:refs/remotes/origin/seldon/*),
    prior_art ok, hooks ok, adopt skipped, environment changed (environment.packages, desktop_commit.scan),
    decisions changed (decisions.repository ai-readiness-kg), recall ok, marker changed (pyproject.toml pytest
    marker `verifies`), projections changed (docs/se/strs.md, syrs.md, icd.md, rtm.md), commit 9f2a1394 (5 paths)

`seldon.yaml` was already dirty from item 2, so project new left it for this task's commit. The refspec line is
in the repository's shared git config (it is the same for the primary checkout); it is additive. After:
`docs.projections present`, exit 0; `environment.packages, desktop_commit.scan.command, decisions.repository
present`, exit 0. Part C then used the declared `docs/se/strs.md` for the three needs nothing held (STR-001..003).

## 4. `seldon_verify`: the filed finding fixed; one other warning declined

Re-run: `seldon verify` → exit 1, `⚠ Blocks and waits 1 finding(s): 98ed1dd1 is blocked with no reason recorded`.
Task `98ed1dd1` (`cc_tasks/2026-10-15_executive_summary_v4_instrument_page_two.md`) was moved to `blocked` by the
dispatcher on 2026-10-15 with no reason; its own RESULT's first section states it: the `judge` role
(`claude-fable-5-1`) returned HTTP 429 on every call and DN-015 §7 forbids rerouting a reader call. The reason was
recorded from that RESULT with the command verify prints (`seldon task update 98ed1dd1 --state blocked --reason
…`). The block itself is not lifted here: whether to redrive it is the dispatcher's and the next OODA's.

Re-run after: `Blocks and waits` clear; verify still exits 1 on one warning that was not in the filing:
`⚠ Prior-art own graphs: … ai-readiness: the graph declares no index (… factory valve index: closed …)`
(seldon AD-036-R27). **Declined here**: the graph's index is closed by a factory valve, which is factory's control
and not this repository's; building an index is a squiddy-graph task (SQ-019's serving decision). Reopens when
factory opens the `index` valve for `graphs/ai-readiness`, or when a task registers the graph's retrieval index.

## 6. `artifacts_match_spec` (CRITICAL): declined, read against squiddy K-001

Re-run with the command the filing names, `/Users/brock/GitHub/squiddy/.venv/bin/squiddy init graphs/ai-readiness
--check` → exit 1:

    drifted      config.yaml     the file's body differs from what the spec renders now
    missing      .gitignore      its .gitignore has no kit block; `squiddy init --render` writes it …
    kit-changed  squiddy/schema/base.yaml       … a re-run would render config.yaml differently
    kit-changed  squiddy/init_defaults.yaml     … a re-run would render config.yaml differently

K-001 (squiddy `docs/K-001_delivery_report.md` §0.2) takes cruft's drift model: `.squiddy_init.json` stores the
hashes of the spec and the kit files a graph was rendered from, and `--check` reports what a re-run would
rewrite. Here the spec is unchanged (its sha256 `ada7eee9a135…` is the rendered header's); the drift is the KIT
moving. Two readings:

1. **The command ran the wrong kit.** The graph is pinned: `graphs/ai-readiness/squiddy.pin` binds squiddy commit
   `b16ebb05` (package tree `331126da`, AD-030-R17; re-pinned 2026-11-02). The filed command ran the squiddy
   checkout's own `.venv`, i.e. squiddy HEAD, not the pin. Re-run with the pinned kit (`git archive b16ebb05`
   into a temp directory, the same `init --check`): `drifted config.yaml` and the two `kit-changed` lines remain;
   the `.gitignore` line does not (that is a post-pin kit rule, DN-056 R-250).
2. **What a render at the pin would change.** A copy of the graph in `/tmp`, rendered with the pinned kit's
   `init --render`, differs from the committed `config.yaml` only by added kit defaults: `resemblance`
   (`shingle_words: 3`, `collapse_at: 0.9`), `segments` (`max_chars: 5000`, per-kind `min_chars`), and the
   extractor's `piloted_binaries` / `equivalence_tolerance` / `equivalence_progress_seconds`. No value the graph
   chose changes.

**Declined, with the reason**: those added keys are engine settings for the graph's next extraction and
segmentation (the 2026-11-02 re-pin moved the kit without a re-render). Rendering them is a change to how the
corpus graph is built, owned by the squiddy line of work that operates `graphs/ai-readiness` (SQ-019 to SQ-022b),
and it is gated by a release conform there; it is not a dispatcher-unblocking edit, and rendering at squiddy HEAD
would contradict the graph's own pin. **Reopens when**: the next task that moves `graphs/ai-readiness/squiddy.pin`
or edits its `graph.yaml`, which runs `squiddy init graphs/ai-readiness --render` with the pinned kit and a release.
For factory: the spec check would report the graph's state truly if it ran the kit the graph pins
(`squiddy.pin` `SQUIDDY_COMMIT`), not the squiddy checkout's HEAD; that is said in the return, not changed here.
