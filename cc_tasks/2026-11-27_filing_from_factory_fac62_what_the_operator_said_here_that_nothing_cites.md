# Filing from factory: 114 things the operator said in ai-readiness-kg's record that no need, decision or task cites

**Kind:** filing
**Filed by:** factory
**Status:** proposed
**Date:** 2026-11-27. Written by the factory coordinator, FAC-62 (factory `cc_tasks/2026-11-27_FAC-62_the_489_things_the_operator_said_that_nothing_acts_on_are_each_given_a_place.md`), from FAC-40's extraction (factory `docs/evidence/fac40/unclaimed.md`). This reports what the factory found. How ai-readiness-kg disposes each one is ai-readiness-kg's to decide.

## What the factory found

FAC-40 read 518 documents across the registered repositories with a model and kept every statement of the operator's that resolves word for word to its source lines. It then checked, by code, which of them any stakeholder need, decision record or task of any repository cites (eight consecutive words in common, or the file named with an overlapping line range). 489 are cited by none. The operator's words on why this matters, 2026-11-26: things get discussed, he later finds they were never implemented, it was never clear whether or why not, and they get rediscovered.

These 114 were said in ai-readiness-kg's record, or are about ai-readiness-kg's product (22 commitment, 72 decision, 20 need). The factory disposed the ones about the factory itself; these are yours.

**Read each against its lines before acting on it.** FAC-62 read 40 of the 489 against their sources: all 40 render their lines faithfully, but 6 of the 40 are not his words. Each of the six was Desktop's or a document's text in a document about him: a design note's remedy for a defect he named, a plan's order of work, a handoff's instruction to the next thread, an SRS decision-log entry describing him, a drafted protocol's criteria (`docs/evidence/fac62/sample.md` in factory). Expect about one in seven here to be the same.

## What the factory wants back

For each statement, exactly one of (factory DN-002 and F-034, the rule factory used for its own):

- **restates** a need or decision you hold: add this source to that record;
- **superseded** by a later statement or decision of his: say which;
- **a need nothing holds:** add it to your record with a disposition (built only with what satisfies it, planned only with a task that exists, otherwise deferred with a reason and an end, or undecided);
- **not a need or decision** (an aside, a step already taken, a fact of the moment, or not his words): one line why.

Then a return to factory with the counts by disposition, so that factory's never-built page (`site/never_built.html`) and the next unclaimed count see them. Nothing here asks for a build task.

## The statements

Grouped by subject (FAC-62 Part A: blocked by repository, then single-link TF-IDF cosine at 0.18), each group newest first. Each line: the statement's id, the date of its document, the extractor's type, the source lines, his words as quoted, and the extractor's reading.

### G024: them, thresholds, pictures, places

- `U-0895cb01` 2026-11-04, commitment, `docs/design/2026-11-04_DN-020_usafacts_three_tracks_as_the_base_document_and_the_tailoring_record.md#L96`: "The operator drops the generated pictures into `reports/figures/dn020/` and a rebuild places them." (read as: The operator will add the generated pictures to the figures directory, after which a rebuild places them in the documents.)
- `U-bbb7b81c` 2026-09-15, decision, `CLAUDE.md#L61`: "Thresholds are operator decisions; code reads them, never adjusts them." (read as: Pre-registered baseline gate thresholds are set by the operator and code must never adjust them.)

### G025: checks, construct, validity, evaluation

- `U-2dec241c` 2026-11-04, decision, `docs/design/2026-11-04_DN-020_usafacts_three_tracks_as_the_base_document_and_the_tailoring_record.md#L74`: "No new checks, no re-scans, no re-runs, no construct-validity review, no evaluation harness." (read as: The operator ruled out new checks, re-scans, re-runs, construct-validity review and an evaluation harness for this work.)
- `U-4e9b1451` 2026-11-02, need, `handoffs/2026-11-02_dn018_dn019_landed_v1_v2_built_v3_running.md#L75`: "construct validity of the sixteen checks, raised by the operator 2026-11-02 ("artificial problems": a check that asks one page for something the requirement does not place there, when it exists in methodology or program documentation" (read as: The operator raised construct validity of the sixteen checks: some checks ask one page for something the requirement does not place there.)

### G078: starting, point, framework, tailor

- `U-ba00c049` 2026-11-04, decision, `docs/design/2026-11-04_DN-020_usafacts_three_tracks_as_the_base_document_and_the_tailoring_record.md#L6`: "the operator's direction of 2026-11-03 that the framework is a starting point to be tailored, not a specification to be followed, and that nothing is re-measured" (read as: The operator directed that USAFacts' framework be treated as a starting point to tailor, not a spec to follow, and that no existing measurement be re-run.)

### G079: people, documentation, reading, reads

- `U-c14b2a52` 2026-11-04, decision, `docs/design/2026-11-04_DN-020_usafacts_three_tracks_as_the_base_document_and_the_tailoring_record.md#L28`: "The operator reads these as one thing, documentation written for people, and this note follows that reading." (read as: The operator reads USAFacts' two Context I captions as a single idea, documentation for people, and the note adopts that reading.)

### G074: reading, artifacts, measures, interpreted

- `U-211533e7` 2026-11-02, need, `docs/design/2026-11-02_DN-019_measurement_view_and_the_view_ladder.md#L6`: "the operator's reading of the rendered artifacts on 2026-11-02: nothing shows what instrument takes each measurement, what it measures, and how the reading is interpreted; and the levels of detail are not decomposed into views a reader can move between." (read as: The operator wants rendered artifacts to show the instrument, what it measures and how the reading is interpreted, and to decompose the levels of detail into views a reader can move between.)

### G075: image, friendly, diagram, model

- `U-4ca5db76` 2026-11-02, commitment, `docs/design/2026-11-02_DN-019_measurement_view_and_the_view_ladder.md#L47`: "to draw; the operator intends to use an image model for the friendly form, from a diagram this project generates" (read as: V0 picture is still to be drawn; the operator plans to use an image model for the friendly form from a generated diagram.)

### G076: games, sentence, products, built

- `U-9a74c776` 2026-11-02, need, `handoffs/2026-11-02_dn018_dn019_landed_v1_v2_built_v3_running.md#L75`: "Operator said 2026-11-02: no authoring games, every sentence counts; review products as built." (read as: The operator wants no authoring games, every sentence to count, and products reviewed as built.)

### G077: data, find, gov, belongs

- `U-386cd2b1` 2026-11-02, need, `handoffs/2026-11-02_dn018_dn019_landed_v1_v2_built_v3_running.md#L75`: "whether data.gov, which harvests each agency's DCAT-US data.json, belongs in the public client's find-and-obtain path as a check or as the user's entry point" (read as: The operator wants it settled whether data.gov belongs in the public client's find-and-obtain path, as a check or as the user's entry point.)

### G013: readiness, definition, fcsm, framework

- `U-73f5cd4e` 2026-10-21, decision, `docs/design/2026-10-21_DN-018_si_readiness_is_fcsm_accessibility_for_a_machine_user.md#L14`: "Rendered materials define SI readiness by citing FCSM 20-04 and its restatements (FCSM 23-02, FCSM 25-03), not by a project definition." (read as: All rendered materials must define SI readiness by citing FCSM 20-04 and restatements instead of a project-made definition.)
- `U-7fd8429f` 2026-10-14, decision, `docs/design/2026-10-14_DN-014_ADDENDUM_01_grid_page_two.md#L36`: "Page one loses its opening definition paragraph and the pointer to a fuller definition; the appendix definition and its source paragraph go." (read as: Page one's opening definition paragraph, the pointer to a fuller definition, and the appendix definition are removed.)
- `U-e1bc3a64` 2026-10-09, need, `handoffs/2026-10-09_dcat_brief_shipped_budget_hold.md#L88`: "discuss the short AI-readiness framework explainer the operator asked for (none exists; the concise report 99beb5b6 is blocked behind seed parts 1 and 2" (read as: The operator wants a short explainer of the AI-readiness framework, and none exists yet.)
- `U-bd972622` 2026-09-15, need, `handoffs/2026-09-15_thread_close_l0_shipped_rejudgements_on_log.md#L211`: "The goal of this project is and always has been the AI-readiness framework: a way to rate and score, quantitatively and qualitatively, an agency's AI readiness." (read as: The operator wants the project's goal understood as the AI-readiness framework for rating and scoring an agency's AI readiness, with L0 as its most basic level.)

### G070: edge, concern, serves, measurementspec

- `U-3e628af4` 2026-10-21, decision, `docs/design/2026-10-21_DN-018_si_readiness_is_fcsm_accessibility_for_a_machine_user.md#L15`: "The framework record carries one edge per MeasurementSpec to the FCSM 20-04 Accessibility concern it serves (section 4)" (read as: The framework record will carry one edge per MeasurementSpec to the FCSM Accessibility concern it serves, so the mapping is graph data.)

### G071: rmf, nist, home, equivalent

- `U-c5da5e78` 2026-10-21, decision, `docs/design/2026-10-21_DN-018_si_readiness_is_fcsm_accessibility_for_a_machine_user.md#L16`: "The NIST AI RMF is not the home of this work. The operator's own crosswalk (section 3) records that Accessibility has no equivalent subcategory in the RMF." (read as: The NIST AI RMF is ruled out as the framework home for the readiness diagnostic because it has no Accessibility equivalent.)

### G072: coordination, papers, cite, item

- `U-eb44cdea` 2026-10-21, commitment, `docs/design/2026-10-21_DN-018_si_readiness_is_fcsm_accessibility_for_a_machine_user.md#L88`: "That is a coordination item for the operator (whether the two papers cite each other), not a citation this note can carry" (read as: The operator has an open coordination item with a colleague drafting a similar FCSM-to-RMF paper, on whether the papers cite each other.)

### G073: semrush, trial, minute, sessions

- `U-22ab94fc` 2026-10-21, commitment, `handoffs/2026-10-21_diagnostic_landed_tool_trial_protocol.md#L80`: "Operator runs DN-017 by hand when he has the time (two 90-minute sessions), writing docs/research/2026-10-21_semrush_trial/log.md and RESULT.md as the protocol says" (read as: The operator is to run the DN-017 Semrush trial by hand in two 90-minute sessions and write the log and RESULT.)

### G012: rung, measured, ladder, access

- `U-f1c8dc5b` 2026-10-15, decision, `docs/design/2026-10-15_DN-016_readiness_diagnostic_package_and_client_ladder.md#L15`: "A rung that needs an agency to grant what a citizen cannot obtain is not on the ladder; it stays "not measured, refused"." (read as: Rungs requiring agency-granted access are excluded from the ladder and reported as not measured, refused.)
- `U-38a9e750` 2026-10-15, decision, `docs/design/2026-10-15_DN-016_readiness_diagnostic_package_and_client_ladder.md#L15`: "A refusal at rung one with a pass at rung two is reported as both, because both are true about the public experience." (read as: The client ladder has two rungs (anonymous, and registered with a key); a rung-one refusal with a rung-two pass is reported as both.)
- `U-2effdf03` 2026-10-15, commitment, `docs/design/2026-10-15_DN-016_readiness_diagnostic_package_and_client_ladder.md#L82`: "The access check (host answers an anonymous client, FAIR A1/A1.1), the rung-two measured cycle, and any dashboard. Each is its own task when the operator schedules it." (read as: The access check, the rung-two measured cycle and any dashboard are out of scope, each a future task when the operator schedules it.)
- `U-097169e3` 2026-10-15, decision, `docs/design/2026-10-15_DN-016_readiness_diagnostic_package_and_client_ladder.md#L16`: "The first measured rung-two cycle is its own task with its own pre-registration. No rung-two result is shown before one exists." (read as: Rung two is specified now but measured later, in a separate pre-registered task; no rung-two results are shown until then.)

### G023: pdf, reports, package, ships

- `U-6af7fb70` 2026-10-15, decision, `docs/design/2026-10-15_DN-016_readiness_diagnostic_package_and_client_ladder.md#L18`: "The package ships as Word (.docx) and PowerPoint (.pptx). No PDF for this product; this overrides the reports rule in CLAUDE.md for the package only" (read as: The package ships as .docx and .pptx rather than PDF, overriding the CLAUDE.md reports rule for this package only.)
- `U-d6c27404` 2026-09-10, commitment, `handoffs/2026-09-10_thread_close_harness_v5_rejudge_dispatched.md#L56`: "**Read the rebuilt L0 PDF** once `bceb85f5` reports. It goes out under his name." (read as: The operator must read the rebuilt L0 PDF once the rejudge task reports, before it ships.)

### G066: shown, harness, four, questions

- `U-e2e73f98` 2026-10-15, decision, `docs/design/2026-10-15_DN-015_instrument_specification.md#L10`: "Every check in the harness is a hypothesis about a publisher. Before a result from it is shown to anyone, its entry answers four questions, in this order:" (read as: Decided under the operator's standard that every harness check must have an entry answering four questions (valid question, expected behavior, test, claims) before any result is shown.)

### G067: scan, probe, crawl, paths

- `U-69bcf3f3` 2026-10-15, decision, `docs/design/2026-10-15_DN-016_readiness_diagnostic_package_and_client_ladder.md#L14`: ""Scan", "probe", "crawl" and "audit" do not appear in any rendered product; the code keeps `scan` in its paths." (read as: Terms scan, probe, crawl and audit are banned from rendered products, while code paths keep scan.)

### G068: graph, yaml, authoring, surface

- `U-382b8276` 2026-10-15, decision, `docs/design/2026-10-15_DN-016_readiness_diagnostic_package_and_client_ladder.md#L17`: "The YAML remains the authoring surface; the graph is what answers questions." (read as: Instrument entries are written into the graph's MeasurementSpec with evidenced_by edges; documents and decks are renders of the graph, with YAML as authoring surface.)

### G069: objections, rewritten, opus, entry

- `U-9b10046d` 2026-10-15, decision, `docs/design/2026-10-15_DN-016_readiness_diagnostic_package_and_client_ladder.md#L19`: "An entry that draws the same objection twice is rewritten. Objections and rewrites go in the RESULT." (read as: Review process: Opus 4.8 authors, Opus 5.5 reads each entry as a hostile agency representative, and entries drawing repeat objections are rewritten.)

### G006: summary, report, evidence, table

- `U-f18f3824` 2026-10-14, decision, `docs/design/2026-10-14_DN-014_ADDENDUM_01_grid_page_two.md#L13`: "Page two is one grid and nothing else. No other table, no figure, no counts." (read as: The operator decided page two of the summary becomes a single grid with no other table, figure or counts.)
- `U-c7b24da2` 2026-10-14, need, `docs/design/2026-10-14_DN-014_ADDENDUM_01_grid_page_two.md#L9`: "the table needs inside knowledge to read, carries counts no reader can place, singles out one publisher, and the prose around it is conversational where it should be direct." (read as: The operator found the v2 results table unreadable without inside knowledge, with unplaceable counts, a singled-out publisher, and conversational prose.)
- `U-bce002a4` 2026-10-12, decision, `handoffs/2026-10-12_executive_summary_brief_dn014_stop_held.md#L15`: "The concise report was rejected (no plain purpose, minutiae, a section on how it was written)" (read as: The concise report was rejected for lacking a plain purpose, including minutiae, and having a section on how it was written.)
- `U-815cf692` 2026-10-06, need, `docs/design/2026-10-06_DN-013_parallelism_known_endpoints_and_prose.md#L27`: "The operator rejected the long-report-as-slides on 2026-10-02 and the same mechanism would produce the same text again." (read as: The operator wants the report to read as real prose and rejected the long-report-as-slides output.)
- `U-1eb17ffa` 2026-10-06, decision, `docs/design/2026-10-06_DN-013_parallelism_known_endpoints_and_prose.md#L29`: "The operator writes the summary himself from the report; nothing is dictated and Desktop drafts no summary." (read as: The operator writes the summary himself from the report; Desktop does not draft or dictate any summary.)
- `U-97e645f2` 2026-10-02, decision, `docs/design/2026-10-02_DN-009_deck_rejected_evidence_map_first.md#L19`: "Every claim the summary or brief will make is written down as a claim with its evidence before any prose is drafted" (read as: An evidence map of claims with their evidence is built before any summary or brief prose, kept at docs/evidence/claims.yaml.)
- `U-7f2b6975` 2026-10-02, commitment, `docs/design/2026-10-02_DN-010_value_effort_matrix_decision_support.md#L27`: "The one-page summary may draw its single table from the quick-win cell; the operator dictates it." (read as: The one-page summary may draw its table from the quick-win cell, as the operator dictates.)
- `U-66040391` 2026-10-02, decision, `handoffs/2026-10-02_deck_rejected_evidence_map_tasks_registered.md#L15`: "Operator rejected the brief deck (DN-009); registered three serial evidence-map tasks (record queries a2819dd7, prior art 56e5accb, figures d7de07b2)" (read as: The operator rejected the brief deck and three serial evidence-map tasks were registered in its place.)
- `U-64ce6a7b` 2026-10-02, commitment, `docs/design/2026-10-02_DN-009_deck_rejected_evidence_map_first.md#L17`: "The operator dictates the summary's contents; Desktop does not author it before that." (read as: The operator will dictate the summary's contents, and Desktop will not draft it before then.)
- `U-1a5143d1` 2026-10-02, decision, `docs/design/2026-10-02_DN-009_deck_rejected_evidence_map_first.md#L17`: "Four documents, in this order of production: (a) an evidence map; (b) a one-page executive summary (one figure, one table, a handful of sentences, one ask);" (read as: The destination becomes four documents (evidence map, one-page summary, brief, long report) produced in that order, replacing the single chaptered deck.)

### G015: research, sentence, report, resumes

- `U-9dac2ec4` 2026-10-14, decision, `docs/design/2026-10-14_DN-014_ADDENDUM_01_grid_page_two.md#L36`: "Each section is at most three sentences. Register: a technical research summary, direct, with one plain sentence of motivation where it earns its place." (read as: Sections are capped at three sentences, in a direct technical research register with one plain motivating sentence where useful.)
- `U-b175a03d` 2026-09-10, decision, `handoffs/2026-09-10_thread_close_harness_v5_rejudge_dispatched.md#L36`: "Scope fence: anything not on the L0 path is future research with evidence in hand, one sentence in the report" (read as: Anything off the L0 path becomes future research, mentioned in one sentence in the report.)
- `U-dcf6b00f` 2026-09-07, decision, `handoffs/2026-09-07_scan_run_dispatched.md#L13`: "ER research resumes after `report-draft` (`er_research_resumes` `37476f34`, six predecessors)." (read as: ER research is sequenced to resume only after the report draft is done.)

### G059: row, old, detailed, census

- `U-c4d35928` 2026-10-14, decision, `docs/design/2026-10-14_DN-014_ADDENDUM_01_grid_page_two.md#L22`: "The old four-row table, the Census row, and every per-check count leave the document. They remain in the detailed report." (read as: The old four-row table, the Census row and per-check counts are removed from the summary and kept only in the detailed report.)

### G060: vpat, conformance, reporting, supports

- `U-08c42efd` 2026-10-14, decision, `docs/design/2026-10-14_DN-014_ADDENDUM_01_grid_page_two.md#L17`: "The three-state form follows accessibility conformance reporting (the VPAT format: supports, partially supports, does not support)." (read as: Grid cells use a three-state pass/partial/fail form modeled on VPAT conformance reporting.)

### G061: letters, text, indicator, tier

- `U-53937004` 2026-10-14, decision, `docs/design/2026-10-14_DN-014_ADDENDUM_01_grid_page_two.md#L32`: "The summary's text check adds the tier letters (M, O, D) and every rule and indicator code to its forbidden list." (read as: The summary text check forbids tier letters and rule/indicator codes in the prose.)

### G062: cio, new, jargon, flagged

- `U-4edcdb1b` 2026-10-14, need, `docs/design/2026-10-14_DN-014_ADDENDUM_01_grid_page_two.md#L32`: "The reader's questions gain a fifth: name every term on either page that a CIO new to SI would not already know." (read as: The summary must be readable by a CIO new to SI, with jargon terms flagged and replaced rather than explained.)

### G063: narrative, usafacts, note, vocabulary

- `U-d8b0ea97` 2026-10-14, commitment, `docs/design/2026-10-14_DN-014_ADDENDUM_01_grid_page_two.md#L40`: "A separate two- or three-paragraph narrative, `reports/summary/USAFACTS_NOTE.md`, derived from the record" (read as: A second artifact, a short USAFacts narrative note without graph vocabulary, is to be produced.)

### G064: criterion, per, waffle, chart

- `U-e278d75e` 2026-10-14, commitment, `docs/design/2026-10-14_DN-014_ADDENDUM_01_grid_page_two.md#L44`: "A waffle chart per criterion (one square per check per agency, pass blue, fail red) showing how much of each criterion the 16 agencies meet." (read as: A per-criterion waffle chart is parked as a future, unscheduled task.)

### G065: interactive, explorer, grid, click

- `U-e07aa4be` 2026-10-14, commitment, `docs/design/2026-10-14_DN-014_ADDENDUM_01_grid_page_two.md#L45`: "An interactive explorer over the grid: click a cell, see which pages failed which checks and the fix for each." (read as: An interactive explorer over the grid is parked as a future, unscheduled task.)

### G011: writer, fable, accepted, opus

- `U-78ee2211` 2026-10-12, decision, `handoffs/2026-10-12_executive_summary_brief_dn014_stop_held.md#L15`: "the operator's brief for a two-page executive summary was written and accepted as DN-014 (definition of SI readiness, decision support system framing, three measurement tiers, Goodhart caution, Opus 4.8 authors with Fable reviewing)" (read as: The operator's brief for a two-page executive summary was accepted as DN-014, with Opus 4.8 authoring and Fable reviewing.)
- `U-6b1e0cc9` 2026-10-12, decision, `docs/design/2026-10-12_DN-014_executive_summary_brief.md#L63`: "Opus 4.8 writes; Fable 5.1 reads as the reviewer in a fresh context." (read as: Opus 4.8 is the author and Fable 5.1 the reviewer in a fresh context for the summary.)
- `U-53526ac6` 2026-10-12, decision, `docs/design/2026-10-12_DN-014_executive_summary_brief.md#L4`: "accepted by the operator as the writer's input (2026-10-11 to 2026-10-12, Desktop thread); wording of the summary itself is the writer's, against this brief." (read as: The operator accepted this brief as the writer's input for the executive summary; the writer owns the wording.)
- `U-358e6fe2` 2026-10-12, decision, `docs/design/2026-10-12_DN-014_executive_summary_brief.md#L5`: "the purpose statements in DN-013-R5/R6 where they conflict (page budget, shape)." (read as: This brief replaces the purpose statements in DN-013-R5/R6 as writer input where they conflict, on page budget and shape.)

### G058: chosen, books, experience, writing

- `U-3871eaa2` 2026-10-12, decision, `docs/design/2026-10-12_DN-014_executive_summary_brief.md#L63`: "Opus 4.8 is chosen for authoring on the operator's experience writing the two books with it." (read as: Opus 4.8 was chosen as author based on the operator's experience writing two books with it.)

### G014: worktree, per, hosts, parallel

- `U-a81a003f` 2026-10-07, decision, `handoffs/2026-10-07_desktop_audit_closure_dn013_parallel_known_endpoints_prose.md#L15`: "the operator named three design defects at close and DN-013 records the rulings: existence seeded from known endpoints and split from discoverability (R1), parallel hosts, worktree-per-task dispatch and a fast gate (R2 to R4)" (read as: The operator named three design defects at close, and DN-013 records rulings: seed existence from known endpoints and split it from discoverability, run hosts in parallel, dispatch with a worktree per task, and add a fast gate.)
- `U-cfb608e4` 2026-10-06, decision, `docs/design/2026-10-06_DN-013_parallelism_known_endpoints_and_prose.md#L17`: "Hosts run in parallel, one worker per host, each worker holding its own per-host rate; the manners layer is per host and nothing crosses hosts." (read as: Scanner hosts run in parallel with one worker per host and per-host rate limits, with nothing shared across hosts.)
- `U-c6451854` 2026-10-06, decision, `docs/design/2026-10-06_DN-013_parallelism_known_endpoints_and_prose.md#L19`: "the dispatcher launches each task in its own `git worktree` on a task branch, merges on green, and the lease becomes per worktree." (read as: Independent tasks run in parallel, each in its own git worktree on a task branch, merged on green, with the lease per worktree.)

### G057: sel, launched, repo, seldon

- `U-b663f413` 2026-10-07, commitment, `docs/design/2026-10-07_DN-013_ADDENDUM_01_split_r1_and_r3_premise.md#L22`: "SEL-004 in the seldon repo, launched by the operator." (read as: SEL-004 is to be launched by the operator in the seldon repo.)

### G056: gate, pytest, xdist, default

- `U-44af35ba` 2026-10-06, decision, `docs/design/2026-10-06_DN-013_parallelism_known_endpoints_and_prose.md#L21`: "The suite runs under `pytest-xdist` by default, and the gate on a task whose write set touches no rule, collector or scoring code is `gate-fast`, with `gate-full` once per day on main." (read as: Tests run under pytest-xdist by default, with a fast gate for tasks outside rule/collector/scoring code and a full gate daily on main.)

### G021: admission, machinery, lifted, lock

- `U-743147bc` 2026-10-04, decision, `docs/design/2026-10-04_DN-011_dcat_us_3_intake.md#L27`: "through each graph's own admission machinery; neither manifest is hand-edited (operator, 2026-10-04)." (read as: The operator decided the DCAT-US 3.0 documents enter both graphs before Thursday 2026-10-08 via each graph's admission machinery, with no hand-editing of manifests.)

### G022: rule, pre, statistical, registered

- `U-7f6d8aed` 2026-10-04, decision, `docs/design/2026-10-04_DN-011_dcat_us_3_intake_ADDENDUM_01.md#L17`: "DN-011-R6. The outcome rule for each statistical need, pre-registered." (read as: Each statistical need is sorted into one of five outcomes (A to E) by a rule fixed in advance, not by the writer's judgement.)
- `U-b36524c0` 2026-09-08, decision, `handoffs/2026-09-08_scan_frame_fss_dispatched.md#L18`: "Surface selection becomes a pre-registered rule (machine entry point + first 3 products in the agency's own listing order)." (read as: The operator decided surface selection becomes a pre-registered rule: machine entry point plus the first 3 products in the agency's listing order.)

### G010: score, impact, value, view

- `U-57c63df5` 2026-10-02, decision, `docs/design/2026-10-02_DN-010_value_effort_matrix_decision_support.md#L5`: "Decision 3 stands for the composite score and for any claim of impact or return; this note carves out one view." (read as: DN-009 decision 3 (no ROI language) is amended: it stays for the score and impact/return claims, but a value-by-effort view is carved out.)
- `U-475a4fbb` 2026-10-02, decision, `docs/design/2026-10-02_DN-010_value_effort_matrix_decision_support.md#L13`: "A value rating is never an input to the score, a rank or a bound." (read as: The prioritization view and the score are kept as separate objects; value ratings never feed the score, rank or bound.)
- `U-10266962` 2026-10-02, decision, `docs/design/2026-10-02_DN-009_deck_rejected_evidence_map_first.md#L21`: "Value, impact and ROI wording requires a weighting the project has not adopted; adopting one is a design decision with its own note." (read as: No ROI, value or impact language is used because no weighting has been adopted; equal weights hold.)
- `U-32558bcc` 2026-09-08, decision, `handoffs/2026-09-08_scan_frame_fss_dispatched.md#L18`: "Unit of analysis is the surface; no agency score." (read as: The operator decided the unit of analysis is the surface and that no per-agency score is produced.)

### G020: hand, task, brock, running

- `U-607381c2` 2026-10-02, commitment, `docs/design/2026-10-02_DN-009_deck_rejected_evidence_map_first.md#L39`: "The operator commits it by hand before the first task can launch." (read as: The operator will commit this design note by hand to work around the dispatcher defect before the first task launches.)
- `U-fbe25fce` 2026-09-16, commitment, `handoffs/2026-09-16_dispatcher_live_g1d_out_first_headless_defect.md#L15`: "Brock is re-running that task by hand at close." (read as: Brock is re-running the blocked c609b1e1 task by hand at thread close.)

### G047: paginated, picture, found, built

- `U-f3ca7c23` 2026-10-02, need, `docs/design/2026-10-02_DN-009_deck_rejected_evidence_map_first.md#L9`: "His verdict stands: the deck is the record paginated, the notes carry a paper the slides fragment, and there is no picture of what was built relative to USAFacts or of what the tests found." (read as: The operator rejected the deck because it was the record paginated and gave no story or picture of what was built versus USAFacts or what the tests found.)

### G048: citation, confirmed, footnote, term

- `U-95e68082` 2026-10-02, decision, `docs/design/2026-10-02_DN-009_deck_rejected_evidence_map_first.md#L23`: "If confirmed by citation, the summary and brief use the EO's term once with the citation and a footnote that the record says AI throughout." (read as: If the executive order renaming AI to SI is confirmed, the summary and brief use its term once with a citation and footnote, while the record is not renamed.)

### G049: access, public, harness, attributed

- `U-0ca577a7` 2026-10-02, decision, `docs/design/2026-10-02_DN-009_deck_rejected_evidence_map_first.md#L25`: "sentences about public access say that the harness ran, not the operator." (read as: Public-access claims are attributed to the harness running as an unauthenticated public client, and 'blocked' is reserved for access denials.)

### G050: searched, web, corpus, claim

- `U-dcf9a74b` 2026-10-02, decision, `docs/design/2026-10-02_DN-009_deck_rejected_evidence_map_first.md#L31`: "Each claim in the map is searched first in the corpus (264 admitted documents, through the MCP) and then on the web." (read as: Prior art is searched in the corpus and then the web for each claim, and the summary cites nothing from memory.)

### G051: drafted, measured, measurable, tooling

- `U-89cd9ffb` 2026-10-02, commitment, `docs/design/2026-10-02_DN-009_deck_rejected_evidence_map_first.md#L27`: "Anything in the first class is measured before the summary is drafted." (read as: Indicators measurable from outside with open tooling will be measured before the summary is drafted.)

### G052: diagnosis, support, system, project

- `U-b081cc18` 2026-10-02, decision, `docs/design/2026-10-02_DN-010_value_effort_matrix_decision_support.md#L9`: "The operator's position: the project is a decision support system, not only a diagnosis." (read as: The operator decided the project is a decision support system, not only a diagnosis, so results must lead to actions.)

### G053: cheap, worth, see, actions

- `U-ce11f213` 2026-10-02, need, `docs/design/2026-10-02_DN-010_value_effort_matrix_decision_support.md#L9`: "a decision maker must be able to see which actions are cheap and which are worth doing" (read as: The operator wants decision makers to see which actions are cheap and which are worth doing.)

### G054: rated, ordinal, scale, matrix

- `U-7fd6ce87` 2026-10-02, decision, `docs/design/2026-10-02_DN-010_value_effort_matrix_decision_support.md#L9`: "Effort and value are each rated on a five-point ordinal scale, and the two form a matrix." (read as: Effort and value are each rated on a five-point ordinal scale and combined into a matrix.)

### G055: page, bounds, rename, decisions

- `U-3eddd83e` 2026-10-02, decision, `handoffs/2026-10-02_deck_rejected_evidence_map_tasks_registered.md#L15`: "recorded the decisions that constrain the summary: bounds not ROI, EO as citation not rename, true one page above a 4 to 6 page brief, reader gate on every output." (read as: Decisions constraining the summary: state bounds not ROI, cite EO rather than rename, a true one page above a 4 to 6 page brief, and a reader gate on every output.)

### G017: blocks, debt, credentials, parked

- `U-86a39d21` 2026-09-22, decision, `docs/design/2026-09-22_DN-008_operator_rulings_and_brief_destination.md#L10`: "Everything else in the queue is parked debt unless it blocks the brief." (read as: All other queued work is parked as debt unless it blocks the brief.)

### G018: mcp, hosting, laptop, item

- `U-99db8aac` 2026-09-22, decision, `docs/design/2026-09-22_DN-008_operator_rulings_and_brief_destination.md#L9`: "**The MCP stays local. Hosting is not pursued.** Demos run from the dev machine. "Host the MCP off the laptop" is closed as an open item, not deferred." (read as: The operator ruled the MCP stays local, demos run from the dev machine, and hosting is closed rather than deferred.)
- `U-e2014639` 2026-09-20, commitment, `handoffs/2026-09-20_dispatcher_week_framework_complete.md#L169`: "Then the only substantive open item is a release: hosting the MCP off the laptop, which is the operator's." (read as: Hosting the MCP off the laptop remains the only substantive open item, and it belongs to the operator.)

### G019: destination, chaptered, slides, deck

- `U-e358589e` 2026-09-22, decision, `handoffs/2026-09-22_framework_frozen_brief_pack_generated.md#L31`: "MVP BRIEF (the destination; operator ruling 2026-09-21). Deliverable: one chaptered briefing deck, roughly 100 slides" (read as: The operator ruled that the destination is one chaptered briefing deck of roughly 100 slides.)
- `U-9b8b6ade` 2026-09-22, decision, `docs/design/2026-09-22_DN-008_operator_rulings_and_brief_destination.md#L10`: "**The destination is the brief** (ResearchTask `5f1bf9f0`): one chaptered deck, around 100 slides, mostly appendix, that sells the framework to the federal statistical system as first cohort" (read as: The operator ruled the destination is a single chaptered brief deck of about 100 slides selling the framework to the federal statistical system, with Census as first internal user.)

### G044: narrowed, issuing, authority, metadata

- `U-bc73ff7b` 2026-09-22, decision, `docs/design/2026-09-22_DN-008_operator_rulings_and_brief_destination.md#L13`: "**G4 is narrowed** to issuing authority carried as machine-readable metadata in DCAT-US fields (`d4b1b275` and its hand run)." (read as: G4 was narrowed to issuing authority as machine-readable metadata in DCAT-US fields because the other clauses were unsourced and unmeasured.)

### G045: date, published, release, record

- `U-2d696d5b` 2026-09-22, decision, `docs/design/2026-09-22_DN-008_operator_rulings_and_brief_destination.md#L14`: "**A rebuild does not re-date the release.** `build_l0_site.py` takes every published date from the record; two builds a day apart are byte-identical (`3a76dd99`)." (read as: Rebuilds must take published dates from the record and not re-date the release; the 2026-09-20 re-dating was reverted.)

### G046: superseded, live, drift, artifact

- `U-f5192f15` 2026-09-22, decision, `docs/design/2026-09-22_DN-008_operator_rulings_and_brief_destination.md#L15`: "a `superseded_by` that resolves to a live artifact is a decision, not drift (`65e5da0e`), alongside the withdrawn exemption of DD-066." (read as: A superseded_by pointing to a live artifact is treated as a decision rather than drift, which made seldon verify clean.)

### G009: dispatch, protocol, claude, added

- `U-cc4fbc5b` 2026-09-19, decision, `docs/design/2026-09-19_DN-007_operator_rulings_and_state.md#L11`: "No standing rescan on this machine.** `dispatch.cadence` is empty; the dispatcher stays on for tasks." (read as: The operator ruled there is no standing rescan on this machine; cycles are rendered on request only while the dispatcher remains on for tasks.)
- `U-8464bedc` 2026-09-15, decision, `docs/design/2026-09-15_DN-006_standing_dispatcher_ADDENDUM_07.md#L17`: "This project now has no schedule. `seldon.yaml` `dispatch.cadence` is `[]`." (read as: The project's dispatch cadence is emptied, removing the scan_cycle schedule entry, while dispatch stays enabled.)
- `U-ed8e4a21` 2026-09-07, decision, `handoffs/2026-09-07_hygiene_and_harness_v3_dispatched.md#L7`: "Protocol: `CLAUDE.md` §"Desktop session protocol (operator-ordered, 2026-09-07)"." (read as: The operator ordered a Desktop session protocol, recorded in CLAUDE.md, governing how the next thread resumes.)
- `U-0d3d8c6b` 2026-09-02, decision, `handoffs/2026-09-02_sensor_layer_and_june_consolidation.md#L11`: "CC dispatch protocol added to CLAUDE.md (operator order)." (read as: At the operator's order, a CC dispatch protocol was added to CLAUDE.md.)

### G041: cost, notional, relative, effort

- `U-60cb1d01` 2026-09-19, decision, `docs/design/2026-09-19_DN-007_operator_rulings_and_state.md#L10`: "Effort and cost are notional, relative, and never an ask." (read as: The operator ruled that effort and cost bands are notional and relative, assigned by technique class or tool kind, never asked of anyone.)

### G042: network, allowlist, header, budget

- `U-b1865ccf` 2026-09-19, decision, `docs/design/2026-09-19_DN-007_operator_rulings_and_state.md#L12`: "Network is a declared budget, like spend.** `**Network:** allowlist: host1, host2` is a legal header;" (read as: The operator ruled that network access is a declared budget via an allowlist header, enforced by the fetch log rather than a sandbox.)

### G007: contact, allowlisting, a12, promotion

- `U-be45f1c3` 2026-09-15, decision, `handoffs/2026-09-15_thread_close_l0_shipped_rejudgements_on_log.md#L217`: "A12 stays CANDIDATE until product-level work." (read as: RULE-A12 stays at CANDIDATE status until product-level work happens.)
- `U-b0f70531` 2026-09-10, need, `handoffs/2026-09-10_thread_close_harness_v5_rejudge_dispatched.md#L58`: "**Allowlisting ask to BLS/BTS/SSA:** still open, still his; six consecutive refusals on the record now, plus noaa.gov outside the frame." (read as: An allowlisting request to BLS/BTS/SSA remains open and is the operator's to make.)
- `U-81d793aa` 2026-09-08, commitment, `handoffs/2026-09-08_scan_frame_fss_addendum2_dispatched.md#L18`: "Still open from before: A12 promotion; allowlisting contact; retention policy for contact-record bodies." (read as: Three items remain open and awaiting operator input: A12 promotion, allowlisting contact, and retention policy for contact-record bodies.)
- `U-15d31428` 2026-09-08, commitment, `handoffs/2026-09-08_scan_run_2_addendum_dispatched.md#L38`: "A12 promotion and allowlisting contact remain the operator's inputs." (read as: A12 promotion and allowlisting contact are still pending inputs from the operator.)
- `U-0b57e8e1` 2026-09-08, need, `handoffs/2026-09-08_scan_frame_fss_dispatched.md#L18`: "UA gains a contact URL." (read as: The operator wants the scanner's user agent to include a contact URL.)
- `U-e143e6ab` 2026-09-07, need, `handoffs/2026-09-07_scan_run_2_dispatched.md#L48`: "unless the operator decided on allowlisting or a second client identity (DD-054 §5), which remain his inputs." (read as: The operator's decision on allowlisting or a second client identity is still needed to admit a surface for the 4 remaining agencies.)
- `U-aadb97a7` 2026-09-07, commitment, `handoffs/2026-09-07_projection_repair_and_eda_dispatched.md#L48`: "Standing operator inputs still open (his, not the machine's): promote A12 or not (DD-054 §5); contact BLS/BTS/SSA for allowlisting." (read as: The operator still owes a decision on promoting indicator A12 and contact with BLS/BTS/SSA for allowlisting.)
- `U-5ee80464` 2026-09-07, commitment, `handoffs/2026-09-07_scan_run_dispatched.md#L52`: "whether to contact BLS/BTS/SSA for scanner allowlisting (public, under his name — his call, not the machine's)." (read as: Whether to contact BLS, BTS and SSA for scanner allowlisting remains the operator's open decision.)
- `U-060057a4` 2026-09-07, commitment, `handoffs/2026-09-07_scan_run_dispatched.md#L15`: "promotion is the operator's call, and the DD states what promotion would require." (read as: Whether to promote candidate indicator A12 is left open for the operator to decide.)

### G008: publication, track, closed, goal

- `U-ef3f67e9` 2026-09-15, decision, `handoffs/2026-09-15_thread_close_l0_shipped_rejudgements_on_log.md#L217`: "The DOI is not being minted. The host repository is cosmetic and waits for the operator to ask." (read as: The DOI will not be minted, and the host repository work waits until the operator asks for it.)
- `U-95686471` 2026-09-15, decision, `docs/design/2026-09-15_DN-005_reorientation_the_framework_is_the_goal.md#L51`: "The publication-process track is closed: no DOI, no host repository unless the operator asks for it, no further licence or citation polish beyond what standing tests already enforce, no page budgets." (read as: The publication-process track (DOI, host repository, licence/citation polish, page budgets) is closed.)
- `U-94239fab` 2026-09-15, decision, `handoffs/2026-09-15_thread_close_l0_shipped_rejudgements_on_log.md#L211`: "The publication track is closed." (read as: The operator closed the L0 publication track after rejecting it as the project goal.)
- `U-43b3681f` 2026-09-15, decision, `handoffs/2026-09-15_thread_close_l0_shipped_rejudgements_on_log.md#L211`: "The operator rejected both as the same error: naming the most recent artifact as the goal." (read as: The operator rejected both the publication framing and the January ICSP brief framing as goal, because each names the latest artifact as the goal.)

### G037: initial, bodies, schedule, set

- `U-dbac6f51` 2026-09-15, need, `docs/design/2026-09-15_DN-006_standing_dispatcher_ADDENDUM_07.md#L7-L8`: "The goal is an initial set on the 16 bodies, and a rescan happens when someone asks for one, not on a schedule." (read as: The operator wants an initial set on the 16 bodies, with rescans only on request rather than on a schedule.)

### G038: addendum, action, block, items

- `U-560639ac` 2026-09-15, decision, `handoffs/2026-09-15_thread_close_l0_shipped_rejudgements_on_log.md#L209`: "This addendum supersedes the "First action" and the "Operator items" in the resume line above, and corrects the generated CC dispatch block." (read as: The operator-directed addendum replaces the generated first action, operator items and CC dispatch block.)

### G034: obligation, type, node, schema

- `U-ed512802` 2026-09-10, commitment, `handoffs/2026-09-10_thread_close_harness_v5_rejudge_dispatched.md#L57`: "**Schema review:** `corpus/staging/proposed_schema/obligation_node_type.jsonl` — add an `Obligation` type with `force ∈ {obligation, prohibition, permission, recommendation}`" (read as: The operator must decide whether to add an Obligation node type; Desktop recommends adding it.)

### G030: flagships, units, shortlist, flagship

- `U-739f19d7` 2026-09-08, need, `handoffs/2026-09-08_scan_frame_fss_addendum2_dispatched.md#L18`: "Flagship declaration for the three units (Fed MSU, SAMHSA CBHSQ, APHIS NAHMS) and any Tier A agency with fewer than two cycle-1 flagships: pick from `docs/design/fss_flagship_shortlist.md`" (read as: The operator is needed to declare flagships for the three units and thin Tier A agencies from the shortlist.)

### G031: departments, designated, officials, robots

- `U-b2668aa1` 2026-09-08, decision, `handoffs/2026-09-08_scan_frame_fss_dispatched.md#L18`: "Tier B = departments of the other designated Statistical Officials, machine entry point and robots only, reported separately." (read as: The operator decided Tier B covers the departments of the other designated Statistical Officials, limited to machine entry point and robots, reported separately.)

### G032: cycle, monthly, scheduler, installed

- `U-e11a182c` 2026-09-08, decision, `handoffs/2026-09-08_scan_frame_fss_dispatched.md#L18`: "Monthly cadence from cycle 3, scheduler installed only after cycle 3 validates the frame." (read as: The operator decided on monthly scans from cycle 3, with the scheduler installed only after cycle 3 validates the frame.)

### G033: headline, a10, a11, declared

- `U-72701be6` 2026-09-08, need, `handoffs/2026-09-08_scan_frame_fss_dispatched.md#L18`: "Tier 0 headline: A4, A5 (sitemap / llms.txt / well-known as separate counts), A10, A11-declared, A12 (beside), G1-D." (read as: The operator wants the Tier 0 headline to consist of indicators A4, A5 (split counts), A10, A11-declared, A12 and G1-D.)

### G016: week, charts, report, end

- `U-a9dc60dd` 2026-09-07, need, `handoffs/2026-09-07_scan_run_dispatched.md#L50`: "Operator wants charts by end of week; prose report is `report-draft`, not this week." (read as: The operator wants charts by the end of the week and the prose report not this week.)
- `U-625040d0` 2026-09-07, need, `handoffs/2026-09-07_scan_run_dispatched.md#L13`: "Week goal: scan, collect, EDA and charts showing progress; written report later." (read as: The operator wants scanning, data collection, EDA and charts showing progress this week, with the written report deferred.)

### G027: progress, level, cannot, graph

- `U-d39a88ee` 2026-09-07, need, `handoffs/2026-09-07_projection_repair_and_eda_dispatched.md#L20`: "operator's "progress at every level" requirement unmet in the graph" (read as: The operator requires that progress be visible at every level, which the graph currently cannot show because evidence cannot be traversed to the framework.)

### G028: frozen, good, enough, instrument

- `U-834ac459` 2026-09-07, decision, `handoffs/2026-09-07_scan_run_dispatched.md#L13`: "KG frozen as good-enough (`kg-freeze-2026-09-06`, DD-049); instrument first." (read as: The operator decided the knowledge graph is frozen as good-enough and that instrument work takes priority.)
