# AR-004 Part A: why `H_limits.md` drifted, and the fix

## The failure, reproduced

`/opt/anaconda3/bin/python -m pytest tests/test_brief_pack.py -q` on this branch at base `b6acf1a1`:
`1 failed, 30 passed`. The failure is
`test_full_pack_regenerates_byte_for_byte_and_nothing_else_is_there`: `H_limits.md drifted`, with the committed
page reading ``8a9a89d7` (proposed)`` and the render reading ``8a9a89d7` (withdrawn)``.

## The cause

`scripts/build_brief_pack.py` `page_h` listed the two roadmap ResearchTasks (`8a9a89d7`, NSDS bake-off;
`bb46ddb5`, session-spend estimation) with `a.state` read by Cypher from the live Neo4j projection, and `page_f`
read each headline Result's `a.state` the same way. Seldon's prune job withdrew `8a9a89d7` at
2026-11-22T08:30:06Z (`seldon_events.jsonl` event `6a3da07f`, `terminal_reason: stale 60 days, no trigger seen`,
committed in `0c0537c1`). The daily suite ran an hour later and from then on the committed page disagreed with
the graph: no code had changed, a generated file had embedded state that moves on its own. The test is right to
fail; the generator had an undeclared input.

## The decision: the pack stops reading live state

The task offered two ways. The second, "the test reads that state the same way the generator does", already held
(the test calls `render(graph)`, the generator's own function), and it is what failed: a byte-for-byte test over
an input that changes under it can only be red or regenerated. So the first: a generated page reads Seldon
artifact state from a pinned source, not from the event store's current state.

Prior art, and the pack's own precedent. A build whose output depends only on declared inputs is the
reproducible-builds definition (reproducible-builds.org, "Definitions"), which the pack's docstring already cites
for `SELDON_PIN`: code in the Seldon repository is read at a pinned commit with `git show <pin>:<path>`, never from
the working tree, "so a Seldon commit cannot change this pack's bytes"
(`cc_tasks/2026-10-10_brief_pack_cites_seldon_at_a_pinned_commit.md`). The event store is the same kind of input,
and in this repository it is a tracked file, so it can be pinned the same way.

What changed in `scripts/build_brief_pack.py`:

* `EVENTS_PIN` (this repository's commit `b6acf1a1`) and `pinned_artifacts(sha)`: `git show
  <EVENTS_PIN>:seldon_events.jsonl`, folded with Seldon's own fold, `seldon.core.kept_events.log_state` (the
  rules of `sync._apply_event`), adopted rather than re-typed so this page and the projection cannot disagree on
  what an event means. A pin the checkout lacks stops the build naming the sha.
* Page F's Result states and page H's roadmap tasks read `pinned_artifacts()`. Each page names the commit its
  states are as of, and H now prints a terminal task's `terminal_reason` (both roadmap tasks are terminal at the
  pin: `bb46ddb5` superseded, `8a9a89d7` withdrawn), so the page no longer lists a withdrawn task as if it were open.
* F and H no longer touch Neo4j, so they left `GRAPH_PAGES` and render in the graph-free pass as well:
  `test_graph_free_pages_regenerate_byte_for_byte` now checks them even when Neo4j is down. The page order, and so
  `INDEX.md`'s rows, is unchanged.
* Moving the pin is an explicit act, as for `SELDON_PIN`: edit `EVENTS_PIN`, regenerate, commit both.

Check that the fold matches the projection: the regenerated `F_results_pointer.md` table is byte-identical to the
one rendered from Neo4j (only the sentence naming the pin changed), and H's states match the graph's at the pin.

The pack was regenerated with the script (`scripts/build_brief_pack.py`: `wrote 62 files under docs/brief`); three
files changed: `F_results_pointer.md`, `H_limits.md`, `INDEX.md` (the source column of F and H).

## The tests that would have caught it

Added to `tests/test_brief_pack.py` (AR-004 block):

* `test_pages_that_name_seldon_artifacts_render_without_the_graph`: F and H are in `render(None)` and not in
  `GRAPH_PAGES`, so neither can read the projection.
* `test_a_task_state_is_read_at_the_events_pin_not_the_live_store`: on real history, `8a9a89d7` reads `proposed`
  at `0c0537c1~1` and `withdrawn` at `0c0537c1`; the state is a function of the pin.
* `test_h_states_each_roadmap_task_as_the_pin_projects_it`: the committed page carries each task's state at the
  pin, and names the pin.
* `test_an_events_pin_the_checkout_lacks_fails_naming_the_sha`.

By inspection, not by a run against the old code: the old generator had no `pinned_artifacts` and rendered F and H
only when the graph was supplied, and the committed H before the fix named no pin, so all four would have failed
there.

After: `tests/test_brief_pack.py`: `35 passed in 28.29s`.

## `.seldon/DISPATCH_STOP`

Not touched. The daily suite wrote it and removes it on its next green run on main.
