#!/usr/bin/env python3
"""Today's table: sixteen agencies and units by sixteen checks, from one run's own record.

`cc_tasks/2026-12-11_AR-008_all_sixteen_run_again_today_with_the_corrected_check.md` Part B.
Reads only the run's payload (`state/<cycle>.json`), its traffic summary
(`state/<cycle>.traffic.json`, written by `scripts/traffic_summary.py --from`) and the frame
DataFile the payload names. Writes `all_agencies_<day>.md` and `.json` beside this script. **Zero
spend, no network.** No number is typed by hand, and no earlier run is read or compared.

**The pages of a cell.** An agency's pages for a check are the verdicts on its surfaces in the
run's own matrix (`payload["matrix"]`: the homepage, the declared flagship pages and the
machine-readable entry point), as AR-007 built the Census row. A12 is judged once per host, on
the `host:` surface, so its one page is that Finding (target `host:<netloc>`, agency read from
the frame's roster host).

**The cell** (the task's rule, the DN-020 builder's agency cell): `pass` when at least one page
passes and none fails; `fail` when any page fails; `could not measure` otherwise (an access
denial, an absence that could not be confirmed, a server error: never a fail).

**The level counts** use the DN-020 builder's own function, `readiness_rollup_build.
bucket_pass_from_edges`, over a grid of today's pages, with DN-020 section 4's placement
(`readiness_rollup_build.RUNG_LEGS`). That function counts an agency at a level when no check at
the level is a fail under the four-state rule (every page failed) and at least one is measured.
The strict count, every check at the level `pass` in the table above it, is given beside it.

    /opt/anaconda3/bin/python3 demo/2026-12-11/build_all_agencies_table.py --cycle spot_multi_2026-12-11
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "scripts"))

#: The sixteen checks in the task's order, numbered 1 to 16 (Part B item 1).
CHECKS = ["A5", "A6", "D4", "D1", "A1", "A3", "A4", "A10", "A11-declared", "A12", "A2", "A9",
          "A13", "F4", "B3", "A8"]
#: The bodies in the task's order, with the short label the task gives each.
BODIES = [("BEA", "BEA"), ("BJS", "BJS"), ("BLS", "BLS"), ("BTS", "BTS"), ("CENSUS", "Census"),
          ("EIA", "EIA"), ("ERS", "ERS"), ("NASS", "NASS"), ("NCES", "NCES"), ("NCHS", "NCHS"),
          ("NCSES", "NCSES"), ("ORES", "ORES (SSA)"), ("SOI", "SOI (IRS)"),
          ("DRSMSU", "Fed MSU"), ("SAMHSACBHS", "SAMHSA CBHSQ"), ("NAHMSAPHIS", "APHIS NAHMS")]
#: The levels the task names, as DN-020 section 4 places the checks; "the basics" is both
#: prerequisite rungs together (discoverable, clearly licensed).
LEVELS = [("The basics", ["usaf:pre:discoverable", "usaf:pre:licensed"]),
          ("Access 1", ["usaf:access:1"]), ("Access 2", ["usaf:access:2"]),
          ("Context 1", ["usaf:context:1"]), ("Context 2", ["usaf:context:2"])]
EST = ZoneInfo("America/New_York")


def cell(pages: list[str]) -> str:
    if not pages:
        return "could not measure"
    if "fail" in pages:
        return "fail"
    if "pass" in pages:
        return "pass"
    return "could not measure"


def pages_by_body(payload: dict, frame: dict) -> dict:
    host_agency = {h["host"]: h["agency"] for h in frame["hosts"]}
    out = {b: {leg: [] for leg in CHECKS} for b, _ in BODIES}
    for row in payload["matrix"]:
        a = row.get("agency")
        if a not in out:
            continue
        for leg in CHECKS:
            v = row["verdicts"].get(leg)
            if v is not None and leg != "A12":
                out[a][leg].append(v)
    for f in payload["findings_detail"]:
        t = f["target_doc_id"]
        if f["leg"] == "A12" and t.startswith("host:"):
            a = host_agency.get(t.split(":", 1)[1])
            if a in out:
                out[a]["A12"].append(f["verdict"])
    missing = [b for b in out if not any(out[b].values())]
    if missing:
        raise SystemExit(f"FATAL: the run carries no page for {missing}")
    return out


def level_counts(pages: dict, cells: dict) -> list[dict]:
    import readiness_rollup_build as R
    grid = {"columns": [{"code": c} for c in CHECKS],
            "rows": [{"agency": b, "cells": {leg: {"pages": [{"verdict": v} for v in pages[b][leg]]}
                                             for leg in CHECKS}} for b, _ in BODIES]}
    out = []
    for name, rungs in LEVELS:
        legs = [leg for r in rungs for leg in R.RUNG_LEGS[r]]
        n_builder = R.bucket_pass_from_edges(legs, grid)
        n_strict = sum(all(cells[b][leg] == "pass" for leg in legs) for b, _ in BODIES)
        out.append({"level": name, "checks": [CHECKS.index(l) + 1 for l in legs], "legs": legs,
                    "dn020_count": n_builder, "every_check_pass": n_strict})
    return out


def est(iso: str) -> str:
    return datetime.fromisoformat(iso).astimezone(EST).strftime("%H:%M:%S %Z")


def build(cycle: str) -> dict:
    payload = json.loads((REPO / "state" / f"{cycle}.json").read_text(encoding="utf-8"))
    traffic = json.loads((REPO / "state" / f"{cycle}.traffic.json").read_text(encoding="utf-8"))
    frame = json.loads((REPO / "state" / f"{payload['targets']}.json").read_text(encoding="utf-8"))
    if str(payload.get("control_verdict")).lower() != "pass":
        raise SystemExit(f"FATAL: the run's control gate is {payload.get('control_verdict')!r}")
    pages = pages_by_body(payload, frame)
    cells = {b: {leg: cell(pages[b][leg]) for leg in CHECKS} for b, _ in BODIES}
    return {
        "cycle": cycle, "day": traffic["started_at"][:10],
        "source": f"state/{cycle}.json", "traffic_source": f"state/{cycle}.traffic.json",
        "generator": "demo/2026-12-11/build_all_agencies_table.py",
        "cell_rule": "pass when at least one page passes and none fails; fail when any page "
                     "fails; could not measure otherwise",
        "checks": [{"n": i + 1, "code": c} for i, c in enumerate(CHECKS)],
        "rows": [{"body": b, "label": lab, "cells": [cells[b][c] for c in CHECKS],
                  "pages": {c: pages[b][c] for c in CHECKS}} for b, lab in BODIES],
        "levels": level_counts(pages, cells),
        "run": {"started_at": traffic["started_at"], "ended_at": traffic["ended_at"],
                "requests_total": traffic["requests_total"],
                "megabytes": round(traffic["bytes_total"] / 1e6, 2),
                "seconds": traffic["elapsed_seconds"],
                "requests_by_host": traffic["requests_by_host"]},
    }


def markdown(d: dict, notes: list[str]) -> str:
    r = d["run"]
    L = [f"# All sixteen agencies and units, {d['day']}", "",
         f"One run, `{d['cycle']}`, each agency on its own websites, with the corrected "
         "list-of-pages check. A cell is " + d["cell_rule"] + ".", "",
         "| Agency | " + " | ".join(f"{c['n']} {c['code']}" for c in d["checks"]) + " |",
         "|---|" + "---|" * len(d["checks"])]
    for row in d["rows"]:
        L.append(f"| {row['label']} | " + " | ".join(row["cells"]) + " |")
    L += ["", "## By level", "",
          "| Level | Checks | Agencies with no check failed (DN-020 count) | Agencies passing every check |",
          "|---|---|---|---|"]
    for lv in d["levels"]:
        L.append(f"| {lv['level']} | {', '.join(str(n) for n in lv['checks'])} | "
                 f"{lv['dn020_count']} of 16 | {lv['every_check_pass']} of 16 |")
    L += ["", "The DN-020 count is the one the published ladder uses: an agency counts at a level "
          "when none of the level's checks failed on every page and at least one was measured.",
          "", "## The run", "",
          f"- Started {est(r['started_at'])}, ended {est(r['ended_at'])}",
          f"- {r['requests_total']} requests, {r['megabytes']} megabytes, {r['seconds']} seconds "
          "from first request to last response", "", "| Host | Requests |", "|---|---|"]
    L += [f"| {h} | {n} |" for h, n in sorted(r["requests_by_host"].items())]
    if notes:
        L += ["", "## For the presenter", ""] + notes
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cycle", required=True)
    ap.add_argument("--out", default=str(HERE))
    ap.add_argument("--notes", default=None,
                    help="a text file of at most three sentences for the presenter, one per line")
    a = ap.parse_args(argv)
    d = build(a.cycle)
    notes = []
    if a.notes:
        notes = [l.strip() for l in Path(a.notes).read_text(encoding="utf-8").splitlines() if l.strip()]
        if len(notes) > 3:
            raise SystemExit("REFUSING: the task allows three sentences at most for the presenter")
    d["presenter_notes"] = notes
    out = Path(a.out)
    day = d["day"]
    (out / f"all_agencies_{day}.json").write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
    (out / f"all_agencies_{day}.md").write_text(markdown(d, notes), encoding="utf-8")
    print(f"wrote {out}/all_agencies_{day}.md and .json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
