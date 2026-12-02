# AR-004: main is green again (the brief pack's `H_limits.md` drifts with a task's live state), then the two factory filings are answered

**Status:** proposed
**Author:** factory coordinator, check-in OODA-200, 2026-12-02, on two `filing_unanswered` episodes the factory's age watch raised (factory FAC-186). Reading them found the cause both have waited 112 and 149 hours: this repository's dispatcher has been stopped since 2026-11-22 by its own daily suite, on one red test.
**Repo:** ai-readiness-kg. L4: commit on the task branch; the dispatcher merges on green.
**Governing:** this repository's daily suite (`logs/daily_suite/job.log`: "Dispatch is stopped by .seldon/DISPATCH_STOP until main is green"; Issue `a652000e`); `tests/test_brief_pack.py` (the brief pack regenerates byte for byte); factory F-054 item 1 (something missing is work); seldon AD-036-R6 and R17 (a filing is a report; a return closes it); factory F-034 and DN-002 (the dispositions the FAC-62 filing asks for).
**Model:** primary
**Spend:** est. 1.6M tokens. Basis: Part A is one generated file and the rule that makes it drift (0.3M); Part B is six spec-check findings, each a config key or a note (0.3M); Part C is 114 statements, each read against its source lines and given one of four dispositions, at about 8k tokens each (0.9M), plus the return (0.1M).
**Network:** none
**Framework layer served (DN-005 §5 rule 1):** none (machine infrastructure).
**Exclusive:** yes
**Touches:** reports/, scripts/build_brief_pack.py, tests/test_brief_pack.py, seldon.yaml, docs/, cc_tasks/, docs/evidence/ar004/
**Parts:** A 0.2, B 0.2, C 0.6.

Glob and read every sibling `*AR-004*ADDENDUM*.md` before starting.

## Why

The daily suite on main has been red every morning since 2026-11-22T09:30Z (eleven runs, last 2026-12-02 at
`ec40602d`): `tests/test_brief_pack.py::test_full_pack_regenerates_byte_for_byte_and_nothing_else_is_there`, 1 failed,
3486 passed. Each red run rewrites `.seldon/DISPATCH_STOP`, so the dispatcher has launched nothing here in ten days.
The diff the test prints:

    E           AssertionError: H_limits.md drifted
    E             - a9a89d7` (withdrawn):
    E             + a9a89d7` (proposed):

So `H_limits.md`, a generated file, embeds a task's live state. When task `a9a89d7…` was withdrawn, the committed
file went stale and the regenerate-byte-for-byte test went red, with no change to the code. Two factory filings have
waited behind that stop: `7fdc8f63` (the spec check of 2026-11-26, six checks not at spec, one of which is the stop
itself) and `20bf6fda` (FAC-62: 114 things the operator said in this record that no need, decision or task cites).

This task cannot launch while the stop stands; the factory has asked the operator to set it aside for this one task
(factory `for_operator/2026-12-02_ai_readiness_kgs_dispatch_has_been_stopped_ten_days_by_one_drifted_generated_file.md`).

## Part A: main is green

1. Reproduce on this branch: `/opt/anaconda3/bin/python -m pytest tests/test_brief_pack.py -q`.
2. Fix the cause, not only the bytes. Read `scripts/build_brief_pack.py` where it writes `H_limits.md` and decide, with
   the reason in `docs/evidence/ar004/part_a.md`: either the pack stops embedding a task's live state (a
   generated brief should read from a pinned source, not from the event store's current state), or the test reads
   that state the same way the generator does. Then regenerate the pack with the script and commit it.
3. Run the full suite as the daily job does (`make suite`, or the command in `logs/daily_suite/job.log`'s runner) and
   record its tail in `docs/evidence/ar004/part_a.md`. The suite turning green lets the next daily run lift the stop
   by its own rule; do not remove `.seldon/DISPATCH_STOP` yourself.

Acceptance:
- `check: /opt/anaconda3/bin/python -m pytest tests/test_brief_pack.py -q` passes.
- `check: test -f docs/evidence/ar004/part_a.md` passes.

## Part B: the spec-check filing `7fdc8f63`

The filing is `cc_tasks/2026-11-26_filing_from_factory_spec_check_found_components_not_at_spec.md`. For each of its
six checks, re-run the command it names here and record one of: **fixed** (what changed), **at spec now** (it passes
today), or **declined** (why, and what would reopen it). The `dispatch_not_stopped` check is Part A's. The
`artifacts_match_spec` CRITICAL (`squiddy init graphs/ai-readiness --check` reports `config.yaml` drifted) is read
against squiddy's K-001 before any re-render. Missing `seldon.yaml` keys are added with the kit's own command where
one exists (`seldon dispatch adopt --dry-run` shows what it would write; a key already present is never rewritten).
Record each in `docs/evidence/ar004/spec_check.md`, then close the filing with `seldon task close`, its reason naming
that file.

Acceptance:
- `check: grep -q 7fdc8f63 docs/evidence/ar004/spec_check.md` passes.

## Part C: the FAC-62 filing `20bf6fda`

The filing is `cc_tasks/2026-11-27_filing_from_factory_fac62_what_the_operator_said_here_that_nothing_cites.md`. Do
what it asks: read each of its 114 statements against its source lines and give it exactly one disposition
(restates, superseded, a need nothing holds with a disposition, or not a need or decision), recorded in
`docs/evidence/ar004/dispositions.yaml`, one row per statement id. Expect about one in seven not to be his words. Then
file the return to factory with the counts by disposition (`seldon cc return`), naming the filing. Checkpoint per
statement: append each row to the YAML as it is decided, and on restart skip the ids already in it (~/GitHub/CLAUDE.md
section 15). If the spend ceiling nears before all 114 are done, stop, record how many are left, and register the
follow-up task that finishes them, naming this filing's id8; do not close the filing.

Acceptance:
- `check: grep -q 20bf6fda docs/evidence/ar004/dispositions.yaml` passes.

## What NOT to do

- Do not remove, rename or edit `.seldon/DISPATCH_STOP`; the daily suite owns it.
- Do not mark or skip the failing test to turn main green.
- Do not start AR-003's work; it waits on seldon SEL-095.
- Nothing is asked of the operator from this task; write no `for_operator` item.

RESULT's first lines: whether main is green and what the cause was; each filing's id8 and what was done.
