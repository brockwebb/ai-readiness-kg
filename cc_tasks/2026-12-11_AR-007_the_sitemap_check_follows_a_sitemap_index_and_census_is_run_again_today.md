# AR-007: the list-of-pages check follows a sitemap index, Census is run again today, and the two faulty December results are set aside

**Status:** proposed
**Author:** Desktop thread, 2026-12-11 09:20 EST, on the operator's word: "rerun the test, and then that check on the slide becomes today's result. And the other one we throw away because it was done with a faulty method. We can save the evidence that we did it, but acknowledge that it was hosed and that we won't be using that result. Whether or not that impacts the results from October for all the other agencies, I don't know."
**Repo:** ai-readiness-kg. L4: commit on the task branch; the dispatcher merges on green.
**Governing:** Seldon task `37a363eb` (the defect, with the hand evidence); AR-006 and its RESULT on branch `worktree-gleaming-crunching-fog` (kept worktree `.claude/worktrees/gleaming-crunching-fog`); `assessment/harness/scan/collectors/sitemap.py`; the sitemaps.org protocol (a robots.txt may name several sitemaps; a sitemap index names more sitemaps).
**Model:** primary
**Spend:** est. 0.3M tokens. Basis: one collector change with one loopback fixture (0.12M), one run of one body (0.05M), one read of stored evidence for sixteen bodies and three short files (0.13M). HARD CAP 0.45M: the operator's weekly allowance is nearly spent and he presents today. Near the cap, stop and write the RESULT with what exists.
**Network:** allowlist: www.census.gov, api.census.gov, data.census.gov, www2.census.gov, 127.0.0.1, localhost
**Framework layer served (DN-005 §5 rule 1):** DN-005 §2.2 Tier M (the instrument reads what it claims to read), per body for the run.
**Exclusive:** yes
**Touches:** assessment/harness/scan/, tests/, demo/2026-12-11/, state/, events/, docs/, mcp/, cc_tasks/
**Parts:** A 0.4, B 0.2, C 0.4.

Glob and read every sibling `*AR-007*ADDENDUM*.md` before starting. THE OPERATOR PRESENTS TODAY. Speed matters more than polish: do Part A and Part B first and write their numbers into the RESULT before starting Part C.

## Why

`collectors/sitemap.py` fetches each sitemap the site's robots.txt declares and reads its `<loc>` entries. When the file is a sitemap INDEX, those entries are the addresses of more sitemaps, not of pages, and the collector never fetches them. So `covers_product` is false for any site that lists its pages through an index, whatever the pages are.

Hand evidence, 2026-12-11 about 09:20 EST, www.census.gov: robots.txt names `/sitemapindex/sitemap.xml` (an index of 14 files; its child `/sitemapindex/census.xml` lists 15,097 pages, including `/programs-surveys.html` and `/programs-surveys/acs.html`) and `/sitemap.xml` (347 pages, all under `/help/topics`). The two runs of 2026-12-10 said "could not tell" for this check on CENSUS. The operator was told the site had dropped its data pages. It had not. The instrument was wrong.

## Part A: the collector follows an index

1. Carry AR-006's work first (cherry-pick its commits from `worktree-gleaming-crunching-fog`, as AR-006 carried AR-005's; a merge commit is refused by the part gate). Rebuild nothing.
2. In `collectors/sitemap.py`: when a fetched sitemap is an index, fetch its child sitemaps through the same fetcher (robots first, the per-host gap, same-site only), each child an Observation of its own, up to a cap read from params (add it; say the value and why). `covers_product` for the site is true when the page is in any file read. An index nested in an index is followed one level more and no further. A child that cannot be read is recorded as that, and the check may still say "could not tell" when a page is not found and a file went unread. Compressed children (`.xml.gz`) are read if the fetch layer can; if not, record them as unread.
3. Whatever rule reads these observations keeps its meaning: listed in a declared list, pass; every declared list read and the page in none, fail; something unread and the page not found, could not tell. Change the rule only if it cannot see the child observations, and say so.
4. Test first, loopback: a robots.txt naming an index and a small flat sitemap; the page is only in an index child. Before the change the check does not pass; after, it passes; the child fetches respect the gap. A second case: the cap is reached and the page was not found, giving "could not tell".
5. Gate: `make gate-task`.

## Part B: Census, run again today

1. `bash demo/2026-12-11/run_census.sh` once (Census hosts only, as AR-006 left it). Keep its terminal output as `demo/2026-12-11/run_output_2026-12-11.txt`. Re-derive (must print PASS), publish and project it as a per-body run, as AR-006 did. The cycle of record does not change.
2. Write `demo/2026-12-11/census_row_2026-12-11.md`: the start and end time, the requests, megabytes, seconds and hosts, and one line per check, in this order and with these numbers, each `pass`, `fail` or `could not measure`:
   1 A5, 2 A6, 3 D4, 4 D1, 5 A1, 6 A3, 7 A4, 8 A10, 9 A11-declared, 10 A12, 11 A2, 12 A9, 13 A13, 14 F4, 15 B3, 16 A8.
   An agency's cell is `pass` when at least one page passes and none fails, `fail` when any page fails, `could not measure` otherwise (the rule the DN-020 builder uses). Under each line whose result differs from the cycle of record, one plain sentence saying why.
3. Put these numbers at the top of the RESULT as soon as they exist.

## Part C: the faulty results are set aside, and what October is worth

1. The list-of-pages results for CENSUS from `spot_census_2026-12-10` and `spot_census_2026-12-10b` were produced by a faulty method. Keep every byte of their evidence. Mark those two results as not to be used, by the means the record already has for a result that must not be read (withdrawn, superseded by a later judgement, or an Issue that names them), and say in the RESULT which means and why. Write `demo/2026-12-11/SET_ASIDE.md`, five lines a person can read: what was set aside, why, and what replaces it.
2. From STORED evidence only, no request to any agency: for each of the sixteen bodies on the cycle of record, was the sitemap the check read an index? Give a table: body, the file read, index or page list, the recorded result, and whether that result can be trusted (a `fail` that rests on an unfollowed index cannot). Say plainly how many of the sixteen recorded results are unreliable. Re-judge nothing and change nothing on the cycle of record; this is a finding for the operator, who decides what to do with October.
3. `demo/2026-12-11/README.md` gains one line naming the three new files.

## Done when

- The loopback test fails before the change and passes after. `make gate-task` EXIT=0. Protected paths unchanged. The cycle of record unchanged.
- `census_row_2026-12-11.md` exists with sixteen results from a run made today, and the list-of-pages check on CENSUS has a result that matches what a person finds by opening the two files.
- `SET_ASIDE.md` exists and the two December results are marked.
- RESULT's first lines, in plain language: today's sixteen results for Census; requests, megabytes, seconds, hosts; how many October results for this check are unreliable and for which agencies; the folder to read the files from if the branch does not merge.
