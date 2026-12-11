#!/usr/bin/env python3
"""Withdraw, on the log, the list-of-pages (A5) Findings for CENSUS from the two runs of
2026-12-10. **Zero spend, no network. Nothing is deleted; no Finding line is edited.**

`cc_tasks/2026-12-11_AR-007_the_sitemap_check_follows_a_sitemap_index_and_census_is_run_again_
today.md` Part C step 1, on the operator's word: "the other one we throw away because it was done
with a faulty method. We can save the evidence that we did it, but acknowledge that it was hosed
and that we won't be using that result."

**Why withdrawn, and not superseded.** The record has three means for a result that must not
be read: a `finding_supersedes` from a later JUDGEMENT of the same evidence, an Issue, and
`finding_withdrawn` (`scan/publish.py::WITHDRAWN_EVENT`, first used by
`scripts/withdraw_rj3_g1d_findings.py`). Supersession is wrong here: nothing re-judged these
observations. The replacement, `spot_census_2026-12-11`, is a new collection, made with a
collector that reads more files, and a re-judgement of December's observations would still not
have read the index's children, because they were never fetched. An Issue is a note beside the
record that the projection does not read. The withdrawal overlay is read by the projection:
`Finding.withdrawn` becomes true, `withdrawn_reason` says why, and `current` becomes false. The
Finding keeps its id, its line and its verdict, and every Observation and body stays where it is.

**Selected by construction.** Every A5 Finding on a CENSUS surface in each of the two payloads,
checked against the log; the count must be `EXPECTED` or nothing is written.

    /opt/anaconda3/bin/python3 scripts/withdraw_dec10_census_a5_findings.py [--dry-run]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "assessment" / "harness"))

TASK = ("cc_tasks/2026-12-11_AR-007_the_sitemap_check_follows_a_sitemap_index_and_census_is_"
        "run_again_today.md")
CYCLES = ("spot_census_2026-12-10", "spot_census_2026-12-10b")
REPLACED_BY = "spot_census_2026-12-11"
LEG = "A5"
AGENCY = "CENSUS"
#: Four CENSUS surfaces carry A5 in each run (home, two flagships, machine): 8 Findings,
#: fewer if the two runs share a Finding id (ids are content-derived), which is checked below.
EXPECTED_PER_CYCLE = 4
REASON = ("Faulty method: collectors/sitemap.py 0.1.0 read the <loc> entries of a sitemap INDEX "
          "as pages and never fetched the sitemaps it names, so the product could not be found "
          "in www.census.gov/sitemapindex/census.xml, where it is listed (Seldon task 37a363eb, "
          "AR-007). Evidence kept; this result is not to be used. Replaced by the run "
          f"{REPLACED_BY}, made with collector 0.2.0, which follows an index.")


def _payload(cycle: str) -> dict:
    return json.loads((REPO / "state" / f"{cycle}.json").read_text(encoding="utf-8"))


def select() -> list:
    """`[(cycle, finding)]`, A5 on every CENSUS surface of each run; refuses on a short count."""
    out = []
    for cycle in CYCLES:
        p = _payload(cycle)
        census = {r["doc_id"] for r in p["matrix"] if r.get("agency") == AGENCY}
        got = [f for f in p["findings_detail"]
               if f["leg"] == LEG and f["target_doc_id"] in census]
        if len(got) != EXPECTED_PER_CYCLE:
            raise SystemExit(f"FATAL: {cycle}: {len(got)} A5 Findings on CENSUS surfaces, "
                             f"expected {EXPECTED_PER_CYCLE}; nothing is written")
        out += [(cycle, f) for f in got]
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    from kg import eventlog
    from scan import publish
    chosen = select()
    log = list(eventlog.replay())
    on_log = {e["finding_id"] for e in log if e.get("event_type") == publish.FIND_EVENT}
    missing = [f["finding_id"] for _c, f in chosen if f["finding_id"] not in on_log]
    if missing:
        raise SystemExit(f"FATAL: {len(missing)} selected Finding(s) are not on the log: "
                         f"{missing[:3]}")
    already = {e["finding_id"] for e in log if e.get("event_type") == publish.WITHDRAWN_EVENT}
    written, seen, report = 0, set(), []
    for cycle, f in chosen:
        fid = f["finding_id"]
        report.append({"cycle": cycle, "finding_id": fid, "surface": f["target_doc_id"],
                       "verdict": f["verdict"], "shared_with_earlier_run": fid in seen})
        if fid in seen or fid in already:
            seen.add(fid)
            continue
        seen.add(fid)
        if not a.dry_run:
            eventlog.append({"event_type": publish.WITHDRAWN_EVENT, "finding_id": fid,
                             "cycle": cycle, "leg": f["leg"], "rule_id": f["rule_id"],
                             "target_doc_id": f["target_doc_id"], "verdict": f["verdict"],
                             "replaced_by": REPLACED_BY, "reason": REASON,
                             "decision": "operator, 2026-12-11 (AR-007 Part C)", "task": TASK},
                            **publish.shard_for(cycle, [fid]))
        written += 1
    print(json.dumps({"selected": len(chosen), "distinct": len(seen),
                      "already_withdrawn": len(already & seen), "written": written,
                      "dry_run": a.dry_run, "findings": report}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
