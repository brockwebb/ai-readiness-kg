# All sixteen agencies and units, 2026-12-11

One run, `spot_multi_2026-12-11`, each agency on its own websites, with the corrected list-of-pages check. A cell is pass when at least one page passes and none fails; fail when any page fails; could not measure otherwise.

| Agency | 1 A5 | 2 A6 | 3 D4 | 4 D1 | 5 A1 | 6 A3 | 7 A4 | 8 A10 | 9 A11-declared | 10 A12 | 11 A2 | 12 A9 | 13 A13 | 14 F4 | 15 B3 | 16 A8 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BEA | fail | fail | could not measure | could not measure | could not measure | could not measure | pass | pass | pass | pass | could not measure | could not measure | fail | fail | pass | fail |
| BJS | pass | fail | could not measure | fail | could not measure | could not measure | pass | pass | pass | pass | could not measure | could not measure | fail | fail | fail | fail |
| BLS | could not measure | could not measure | could not measure | could not measure | could not measure | could not measure | could not measure | could not measure | could not measure | fail | could not measure | could not measure | could not measure | could not measure | could not measure | could not measure |
| BTS | could not measure | could not measure | could not measure | could not measure | could not measure | could not measure | could not measure | could not measure | could not measure | fail | could not measure | pass | could not measure | could not measure | could not measure | could not measure |
| Census | pass | fail | could not measure | fail | could not measure | could not measure | pass | pass | pass | pass | fail | pass | fail | fail | fail | fail |
| EIA | fail | fail | could not measure | fail | could not measure | could not measure | fail | fail | fail | pass | could not measure | could not measure | fail | fail | fail | fail |
| ERS | fail | fail | could not measure | fail | pass | pass | pass | fail | pass | pass | fail | fail | fail | fail | fail | fail |
| NASS | could not measure | could not measure | could not measure | could not measure | could not measure | could not measure | fail | could not measure | fail | could not measure | could not measure | could not measure | could not measure | could not measure | could not measure | could not measure |
| NCES | fail | fail | could not measure | fail | could not measure | could not measure | pass | pass | pass | pass | fail | fail | fail | fail | fail | fail |
| NCHS | could not measure | fail | could not measure | fail | fail | fail | pass | could not measure | fail | pass | fail | pass | fail | fail | fail | fail |
| NCSES | pass | fail | could not measure | fail | pass | pass | pass | fail | pass | pass | fail | could not measure | fail | fail | fail | fail |
| ORES (SSA) | could not measure | could not measure | could not measure | could not measure | could not measure | could not measure | could not measure | could not measure | could not measure | fail | could not measure | could not measure | could not measure | could not measure | could not measure | could not measure |
| SOI (IRS) | pass | fail | could not measure | fail | pass | pass | pass | pass | pass | pass | fail | could not measure | fail | fail | fail | fail |
| Fed MSU | fail | fail | could not measure | fail | pass | pass | fail | pass | fail | fail | fail | could not measure | pass | fail | fail | fail |
| SAMHSA CBHSQ | could not measure | could not measure | could not measure | could not measure | could not measure | could not measure | could not measure | could not measure | could not measure | fail | fail | could not measure | could not measure | fail | could not measure | could not measure |
| APHIS NAHMS | fail | fail | could not measure | fail | could not measure | pass | pass | pass | pass | pass | fail | could not measure | fail | fail | fail | fail |

## By level

| Level | Checks | Agencies with no check failed (DN-020 count) | Agencies passing every check |
|---|---|---|---|
| The basics | 1, 2, 3, 4 | 0 of 16 | 0 of 16 |
| Access 1 | 5, 6, 7, 10, 9, 8 | 10 of 16 | 1 of 16 |
| Access 2 | 11, 12, 13, 14 | 1 of 16 | 0 of 16 |
| Context 1 | 15 | 1 of 16 | 1 of 16 |
| Context 2 | 16 | 1 of 16 | 0 of 16 |

The DN-020 count is the one the published ladder uses: an agency counts at a level when none of the level's checks failed on every page and at least one was measured.

## The run

- Started 11:24:20 EST, ended 11:37:10 EST
- 2976 requests, 72.0 megabytes, 769.754 seconds from first request to last response

| Host | Requests |
|---|---|
| api.bls.gov | 1 |
| api.census.gov | 29 |
| api.eia.gov | 7 |
| api.ers.usda.gov | 9 |
| apps.bea.gov | 45 |
| bea.gov | 1 |
| bjs.ojp.gov | 205 |
| data.bls.gov | 1 |
| data.bts.gov | 11 |
| data.cdc.gov | 19 |
| data.census.gov | 14 |
| gis.cdc.gov | 2 |
| ir.eia.gov | 3 |
| nces.ed.gov | 148 |
| ncses.nsf.gov | 214 |
| quickstats.nass.usda.gov | 1 |
| sa.www4.irs.gov | 4 |
| tools.bea.gov | 5 |
| tools.cdc.gov | 2 |
| wonder.cdc.gov | 2 |
| www.aphis.usda.gov | 142 |
| www.bea.gov | 238 |
| www.bls.gov | 80 |
| www.bts.gov | 72 |
| www.cdc.gov | 461 |
| www.census.gov | 296 |
| www.eia.gov | 160 |
| www.ers.usda.gov | 273 |
| www.federalreserve.gov | 130 |
| www.irs.gov | 204 |
| www.nass.usda.gov | 50 |
| www.samhsa.gov | 72 |
| www.ssa.gov | 72 |
| wwwn.cdc.gov | 3 |

## For the presenter

Four sites refused this public, self-identified client on nearly every request (BLS, BTS, ORES at SSA, and SAMHSA answered 403), so their rows read "could not measure", which is never a fail.
NASS's robots.txt closes most of its pages to automated clients and the client obeys it, so NASS also reads mostly "could not measure".
Check 3 could not be measured on any of the sixteen sites, so no agency can pass every basic today.
