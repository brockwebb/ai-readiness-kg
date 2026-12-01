# AR-003: the design notes and addenda whose recorded prior-art verdict is FAIL (13) get a passing one

**Status:** proposed
**Repo:** ai-readiness-kg. L4: commit on the task branch; the dispatcher merges on green.
**Date:** 2026-12-01. **Authored by:** seldon SEL-089 (a dispatched session), Part A step 4: every note on ai-readiness-kg's main with no passing verdict was verified and recorded; these failed. Source: seldon `docs/evidence/sel089/verdicts.md` and `verify_checkpoint.jsonl` (each row names the ledger event).
**Governing:** AD-036 (R1: a note carries External and Internal prior art with receipts; R4: a note governs a task only with a passing verdict for its current bytes; R37: a note with no verdict is verified and the verdict recorded). No new decision.
**Framework layer served (DN-005 §5 rule 1):** none (machine infrastructure).
**Model:** primary
**Spend:** est. 7.15M tokens. Basis: 13 note(s) at 0.55M each, the estimate of SEL-082 and critical-thinking-ai CTAI-040 for the same work on one note (`dispatch.verdict_work.spend_tokens`).
**Parts:** A 0.38, B 0.38, C 0.24.
**Network:** none
**Exclusive:** no
**Touches:** docs/design/, docs/evidence/ar003/, state/, governed/

Each is listed because a task that names one in its Governing line is refused by criterion c14 until it passes. 4 of the 13 fail because the file has no `## Prior art` section: c14 judges an addendum by its own path, and verify reads an addendum with its sibling addenda, not its base note, so the base's section does not count for it. Before starting a note, check that the dispatcher has not already filed verdict work for it (`prior_art_work_filed` events, AD-036-R38); skip one it has.

## Part A: DN-005 ADDENDUM 01, DN-005 ADDENDUM 02, DN-005 ADDENDUM 03, DN-006 ADDENDUM 01, DN-006 ADDENDUM 02

- `docs/design/2026-09-15_DN-005_reorientation_the_framework_is_the_goal_ADDENDUM_01.md` (sha256 `8ba311886c98`, FAIL event `ab2b987308c8473f91e2402e6bfa10ed`):
  - missing: no `## Prior art` section (AD-036-R1)
- `docs/design/2026-09-15_DN-005_reorientation_the_framework_is_the_goal_ADDENDUM_02.md` (sha256 `44196f274e55`, FAIL event `ee0d8a1bb29547fa9b097a3610ac26b7`):
  - missing: no `## Prior art` section (AD-036-R1)
- `docs/design/2026-09-15_DN-005_reorientation_the_framework_is_the_goal_ADDENDUM_03.md` (sha256 `f6dad09890f9`, FAIL event `3c0c26def1ac4ae88731c2684b560507`):
  - missing: no `## Prior art` section (AD-036-R1)
- `docs/design/2026-09-15_DN-006_standing_dispatcher_ADDENDUM_01.md` (sha256 `163fbc31de4f`, FAIL event `aead22f91b7c4e2395583d027313c692`):
  - missing: no `### External` subsection (AD-036-R1)
  - missing: no `### Internal` subsection (AD-036-R1)
- `docs/design/2026-09-15_DN-006_standing_dispatcher_ADDENDUM_02.md` (sha256 `dc9709f2a239`, FAIL event `6c12c134d7214097ac7fc445fd1be5bc`):
  - missing: no `### External` subsection (AD-036-R1)
  - missing: no `### Internal` subsection (AD-036-R1)

For each note of this part:

1. Run `seldon prior-art verify <note>` and write its output to `docs/evidence/ar003/<label>_verify_before.txt`. If it PASSES unchanged (a receipt that could not run before may run now), the verdict is recorded: say so in the RESULT and go to the next note.
2. Read the note's `## Prior art` section (if any) and list each receipt the verify failed and each external item cited from memory.
3. Run the internal and library arms (`seldon prior-art search --internal`, `--library`), one query at a time, for the note's subject and for each item from step 2. Keep the receipts.
4. For each external item: if a held copy supports the sentence that cites it, cite the held passage with its receipt. If nothing held supports it, mark it "from recall, not held; not relied on" and list it in the RESULT with its title for a later fetch. Do not fetch; this task has no network.
5. Complete or refresh the External and Internal subsections AD-036-R1 asks for (`### External` and `### Internal` under `## Prior art`), with the receipts. A committed note or addendum is immutable (AD-036-R7): complete its section through a NEW addendum that the verify reads with it (`prior_art.addenda_of`: every `*_ADDENDUM_*` file with the same AD-/DN- id, or `<stem>_ADDENDUM_*` for a file with no id). The verify of an addendum reads its sibling addenda, so one new addendum per family whose section covers every listed member's subject completes them all; verify each member to show it. Internal receipts that cite only the note's own family read as self-citations (AD-036-R14): cite at least one item outside it. Change no ruling. If the searches turn up held work that contradicts a ruling, do not rewrite it; say so in the RESULT's first lines.
6. Run `seldon prior-art verify <note>` until it passes and write its output to `docs/evidence/ar003/<label>_verify.txt`. Commit the new addendum with the verdict ledger the verify appended to, in one commit, as the commit gate requires.

## Part B: DN-006 ADDENDUM 03, DN-006 ADDENDUM 04, DN-006 ADDENDUM 05, DN-006 ADDENDUM 06, DN-006 ADDENDUM 07

- `docs/design/2026-09-15_DN-006_standing_dispatcher_ADDENDUM_03.md` (sha256 `5ba22d8b7b27`, FAIL event `5ebf1ad0478e4ed682fa652eca268960`):
  - missing: no `### External` subsection (AD-036-R1)
  - missing: no `### Internal` subsection (AD-036-R1)
- `docs/design/2026-09-15_DN-006_standing_dispatcher_ADDENDUM_04.md` (sha256 `4e4594ef05ca`, FAIL event `b27bc1ad75164fa48755fe3293989ad6`):
  - missing: no `### External` subsection (AD-036-R1)
  - missing: no `### Internal` subsection (AD-036-R1)
- `docs/design/2026-09-15_DN-006_standing_dispatcher_ADDENDUM_05.md` (sha256 `fb70b5c8c63c`, FAIL event `4a20d956c9cd443bb2d9be5cd3f6fd43`):
  - missing: no `### External` subsection (AD-036-R1)
  - missing: no `### Internal` subsection (AD-036-R1)
- `docs/design/2026-09-15_DN-006_standing_dispatcher_ADDENDUM_06.md` (sha256 `e913001d0427`, FAIL event `c9122fc66e4947f0b18fa59c6d500e0d`):
  - missing: no `### External` subsection (AD-036-R1)
  - missing: no `### Internal` subsection (AD-036-R1)
- `docs/design/2026-09-15_DN-006_standing_dispatcher_ADDENDUM_07.md` (sha256 `d0cb4a58e9ce`, FAIL event `2ca28fe0c3384b38bdd8c7295c0f553b`):
  - missing: no `### External` subsection (AD-036-R1)
  - missing: no `### Internal` subsection (AD-036-R1)

For each note of this part:

1. Run `seldon prior-art verify <note>` and write its output to `docs/evidence/ar003/<label>_verify_before.txt`. If it PASSES unchanged (a receipt that could not run before may run now), the verdict is recorded: say so in the RESULT and go to the next note.
2. Read the note's `## Prior art` section (if any) and list each receipt the verify failed and each external item cited from memory.
3. Run the internal and library arms (`seldon prior-art search --internal`, `--library`), one query at a time, for the note's subject and for each item from step 2. Keep the receipts.
4. For each external item: if a held copy supports the sentence that cites it, cite the held passage with its receipt. If nothing held supports it, mark it "from recall, not held; not relied on" and list it in the RESULT with its title for a later fetch. Do not fetch; this task has no network.
5. Complete or refresh the External and Internal subsections AD-036-R1 asks for (`### External` and `### Internal` under `## Prior art`), with the receipts. A committed note or addendum is immutable (AD-036-R7): complete its section through a NEW addendum that the verify reads with it (`prior_art.addenda_of`: every `*_ADDENDUM_*` file with the same AD-/DN- id, or `<stem>_ADDENDUM_*` for a file with no id). The verify of an addendum reads its sibling addenda, so one new addendum per family whose section covers every listed member's subject completes them all; verify each member to show it. Internal receipts that cite only the note's own family read as self-citations (AD-036-R14): cite at least one item outside it. Change no ruling. If the searches turn up held work that contradicts a ruling, do not rewrite it; say so in the RESULT's first lines.
6. Run `seldon prior-art verify <note>` until it passes and write its output to `docs/evidence/ar003/<label>_verify.txt`. Commit the new addendum with the verdict ledger the verify appended to, in one commit, as the commit gate requires.

## Part C: DN-006 ADDENDUM 08, DN-011 ADDENDUM 01, DN-013 ADDENDUM 01

- `docs/design/2026-09-15_DN-006_standing_dispatcher_ADDENDUM_08.md` (sha256 `711ef29882f5`, FAIL event `b98dcf04bb9344379f3d8a2f696f0be7`):
  - missing: no `### External` subsection (AD-036-R1)
  - missing: no `### Internal` subsection (AD-036-R1)
- `docs/design/2026-10-04_DN-011_dcat_us_3_intake_ADDENDUM_01.md` (sha256 `7972488f742f`, FAIL event `3a6bafb196f546b1a8374ed53157f1a6`):
  - missing: no `### External` subsection (AD-036-R1)
  - missing: no `### Internal` subsection (AD-036-R1)
- `docs/design/2026-10-07_DN-013_ADDENDUM_01_split_r1_and_r3_premise.md` (sha256 `75b34ecdbd4a`, FAIL event `e57372e105bf40cba13aeee102989be9`):
  - missing: no `## Prior art` section (AD-036-R1)

For each note of this part:

1. Run `seldon prior-art verify <note>` and write its output to `docs/evidence/ar003/<label>_verify_before.txt`. If it PASSES unchanged (a receipt that could not run before may run now), the verdict is recorded: say so in the RESULT and go to the next note.
2. Read the note's `## Prior art` section (if any) and list each receipt the verify failed and each external item cited from memory.
3. Run the internal and library arms (`seldon prior-art search --internal`, `--library`), one query at a time, for the note's subject and for each item from step 2. Keep the receipts.
4. For each external item: if a held copy supports the sentence that cites it, cite the held passage with its receipt. If nothing held supports it, mark it "from recall, not held; not relied on" and list it in the RESULT with its title for a later fetch. Do not fetch; this task has no network.
5. Complete or refresh the External and Internal subsections AD-036-R1 asks for (`### External` and `### Internal` under `## Prior art`), with the receipts. A committed note or addendum is immutable (AD-036-R7): complete its section through a NEW addendum that the verify reads with it (`prior_art.addenda_of`: every `*_ADDENDUM_*` file with the same AD-/DN- id, or `<stem>_ADDENDUM_*` for a file with no id). The verify of an addendum reads its sibling addenda, so one new addendum per family whose section covers every listed member's subject completes them all; verify each member to show it. Internal receipts that cite only the note's own family read as self-citations (AD-036-R14): cite at least one item outside it. Change no ruling. If the searches turn up held work that contradicts a ruling, do not rewrite it; say so in the RESULT's first lines.
6. Run `seldon prior-art verify <note>` until it passes and write its output to `docs/evidence/ar003/<label>_verify.txt`. Commit the new addendum with the verdict ledger the verify appended to, in one commit, as the commit gate requires.

Acceptance:
- `check: test -d docs/evidence/ar003` passes.
- `check: python -m seldon prior-art verify --no-record docs/design/2026-09-15_DN-005_reorientation_the_framework_is_the_goal_ADDENDUM_01.md` passes.
- `check: python -m seldon prior-art verify --no-record docs/design/2026-09-15_DN-005_reorientation_the_framework_is_the_goal_ADDENDUM_02.md` passes.
- `check: python -m seldon prior-art verify --no-record docs/design/2026-09-15_DN-005_reorientation_the_framework_is_the_goal_ADDENDUM_03.md` passes.
- `check: python -m seldon prior-art verify --no-record docs/design/2026-09-15_DN-006_standing_dispatcher_ADDENDUM_01.md` passes.
- `check: python -m seldon prior-art verify --no-record docs/design/2026-09-15_DN-006_standing_dispatcher_ADDENDUM_02.md` passes.
- `check: python -m seldon prior-art verify --no-record docs/design/2026-09-15_DN-006_standing_dispatcher_ADDENDUM_03.md` passes.
- `check: python -m seldon prior-art verify --no-record docs/design/2026-09-15_DN-006_standing_dispatcher_ADDENDUM_04.md` passes.
- `check: python -m seldon prior-art verify --no-record docs/design/2026-09-15_DN-006_standing_dispatcher_ADDENDUM_05.md` passes.
- `check: python -m seldon prior-art verify --no-record docs/design/2026-09-15_DN-006_standing_dispatcher_ADDENDUM_06.md` passes.
- `check: python -m seldon prior-art verify --no-record docs/design/2026-09-15_DN-006_standing_dispatcher_ADDENDUM_07.md` passes.
- `check: python -m seldon prior-art verify --no-record docs/design/2026-09-15_DN-006_standing_dispatcher_ADDENDUM_08.md` passes.
- `check: python -m seldon prior-art verify --no-record docs/design/2026-10-04_DN-011_dcat_us_3_intake_ADDENDUM_01.md` passes.
- `check: python -m seldon prior-art verify --no-record docs/design/2026-10-07_DN-013_ADDENDUM_01_split_r1_and_r3_premise.md` passes.

## What not to do

- Do not waive a verdict. No external web search and no citation from memory.
- Do not edit a committed note or addendum, change a ruling, or delete a note; the prior art is completed through new addenda.

