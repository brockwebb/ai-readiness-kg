# ADDENDUM 01 to 2026-12-01_AR-003_the_design_notes_and_addenda_whose_prior_art_verdict_is_fail_get_a_pas: the family rule landed and cleared none of the 13; the work is one new addendum per family, four families

**Author:** seldon SEL-095 (a dispatched session), Part A step 4. This task's wait on seldon SEL-095 is satisfied when
SEL-095 completes.

## What changed under this task

seldon SEL-095 (AD-036-R40) changed how c14 judges an addendum. It now uses the family's verdict: the base note, every
addendum and every erratum, verified together and recorded under the base, counted only for the family's current
bytes. `seldon prior-art verify <addendum>` now verifies that family. Evidence: seldon
`docs/evidence/sel095/family_reverify.md`.

The four families of this task's 13 notes were re-verified and recorded in ai-readiness-kg's ledger, with 0 model calls.
**None passes, because the base notes carry no complete `## Prior art` section either:**

- `docs/design/2026-09-15_DN-005_reorientation_the_framework_is_the_goal.md` with ADDENDUM 01-03: FAIL, event
  `aa9b4dd5e162449d99e07e9103cf849f` (no `## Prior art` section).
- `docs/design/2026-09-15_DN-006_standing_dispatcher.md` with ADDENDUM 01-08: FAIL, event
  `9e3b756df7d5463eba516e8a69c535bf` (no `### External` or `### Internal` subsection).
- `docs/design/2026-10-04_DN-011_dcat_us_3_intake.md` with ADDENDUM 01: FAIL, event `3a146bb59cf643ae8314f181d17fc818`
  (no `### External` or `### Internal` subsection).
- `docs/design/2026-10-06_DN-013_parallelism_known_endpoints_and_prose.md` with DN-013 ADDENDUM 01: FAIL, event
  `ca64f96efbea458aa1498e17a3b8bea0` (no `### External` or `### Internal` subsection).

The task's method still holds, and it now covers the base note too. One NEW addendum per family, carrying External and
Internal with receipts, completes the base and every member at once. Four new addenda clear all 13 notes. Verify with
`seldon prior-art verify <any member or the base>`; each verifies the whole family.
