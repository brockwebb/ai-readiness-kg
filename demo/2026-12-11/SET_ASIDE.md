Set aside: the list-of-pages check (A5) for the Census Bureau from both runs of 10 December 2026 (`spot_census_2026-12-10` and `spot_census_2026-12-10b`), eight results in all, each "could not tell".
Why: the method was faulty. The check read the site's sitemap index as if it listed pages and never opened the fourteen files it names, one of which lists the Census pages the check looked for.
How: each result carries a `finding_withdrawn` event on `events/cycle-spot_census_2026-12-10.jsonl`, written by `scripts/withdraw_dec10_census_a5_findings.py`; every byte of the evidence is kept, and the results are no longer current.
Replaced by: the run of 11 December, `spot_census_2026-12-11`, which opens the index's files: A5 for Census is `pass` (`census_row_2026-12-11.md`).
Not yet decided: seven agencies' October results for this check rest on an index that was never opened; the list is in the AR-007 RESULT, and what to do with October is the operator's call.
