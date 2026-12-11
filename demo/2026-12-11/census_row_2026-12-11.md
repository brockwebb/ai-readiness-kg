# Census Bureau, run again on 11 December 2026

Run `spot_census_2026-12-11`, started by `bash demo/2026-12-11/run_census.sh` (terminal output: `run_output_2026-12-11.txt`; record: `state/spot_census_2026-12-11.json`). The list-of-pages check (A5) now follows a sitemap index to the sitemaps it names (AR-007 Part A).

- Started: 09:33:45 EST (script); first request to Census 09:35:33 EST (14:35:33 UTC)
- Finished: 09:41:13 EST (14:41:13 UTC), 7 min 28 s in all
- Requests: 338, at 1.00 per second on average
- Megabytes received: 7.94
- Seconds, first request to last response: 339.3
- Hosts: 3 (www.census.gov 295 requests, api.census.gov 29, data.census.gov 14)

An agency's cell is `pass` when at least one page passes and none fails, `fail` when any page fails, `could not measure` otherwise (the DN-020 builder's rule). Four pages were read: the homepage, two flagship pages and the machine-readable entry point; A12 is read once for the host.

1. A5: pass
2. A6: fail
3. D4: could not measure
4. D1: fail
5. A1: could not measure
6. A3: could not measure
7. A4: pass
8. A10: pass
9. A11-declared: pass
10. A12: pass
11. A2: fail
12. A9: pass
13. A13: fail
14. F4: fail
15. B3: fail
16. A8: fail

All sixteen cells are the same as on the cycle of record (`scan_2026-10-07_composite_d`), so no line carries a reason for a difference.

What sits under A5 differs, and a person can check it by opening two files. On 10 September the flat `https://www.census.gov/sitemap.xml` listed 5,408 pages; today it lists 347, all under `/help/topics`. The pages moved into the index `https://www.census.gov/sitemapindex/sitemap.xml` (14 files): `/sitemapindex/census.xml` lists `/programs-surveys.html` and `/programs-surveys/acs.html`, and `/sitemapindex/datasets.xml` lists the machine-readable entry point, `/data/datasets.html`. Three of the four pages pass. The homepage reads "could not tell": it is in no file that was read, and one of the fourteen files, `/quickfacts/fact/sitemap/US/PST045217`, answered 503, so its absence cannot be proved.
