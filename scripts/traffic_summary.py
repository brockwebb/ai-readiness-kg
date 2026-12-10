#!/usr/bin/env python3
"""What one run of the readiness diagnostic asked of a website, beside one ordinary visit.

`cc_tasks/2026-12-10_AR-005_friday_demo_pack_traffic_summary_census_run_and_the_demo_folder.md`
Part A. Three modes:

  --from state/<cycle>.json     summarize a run from its payload's `request_log` (one line per
                                HTTP exchange, written by `scan.manners.Fetcher`). Writes
                                <cycle>.traffic.json, <cycle>.traffic.md and <cycle>.requests.tsv
                                beside the payload, and prints the Markdown.
  --har FILE.har [--out X]      summarize a browser HAR export into the same fields.
  --compare A.traffic.json B.traffic.json [--out X.md]
                                one small table: requests, hosts contacted, megabytes, seconds,
                                peak requests per second.

**Counts, never estimates.** A payload with a `request_log` is counted line by line: every
request the fetcher issued, each redirect hop the HTTP client followed included. A payload from
before the log existed has only `requests_per_host`, which the fetcher counted per call: that is
still a count, but it misses redirect hops and has no bytes or times, and the first line of the
output says so. Bytes are not filled in where nothing measured them.

Prior art for the fields: the HAR 1.2 format (W3C Web Performance WG draft, `entries[].
startedDateTime`, `response._transferSize`) and the browser's Network panel, which is what the
room will see beside this table. "Megabytes" are decimal (10^6 bytes), as the Network panel
shows them. Bytes are body bytes as received on the wire; headers are not counted, on either
side of the comparison, for a run's log. A HAR's `_transferSize` includes headers, which makes
the browser side of a comparison read slightly HIGHER, never the run.
"""
from __future__ import annotations

import argparse
import collections
import datetime as _dt
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
HARNESS = REPO / "assessment" / "harness"

#: The width, in seconds, of the window "peak requests per second" is counted over: the most
#: requests issued inside any one-second span. One second because the manners' standing rate is
#: stated per second (`params.yaml` `manners.requests_per_second_per_host`).
PEAK_WINDOW_S = 1.0
MB = 1_000_000

#: What the first line says when the count is not a per-exchange count.
FALLBACK_NOTE = ("counted per call by the fetcher (this run predates the request log); a "
                 "redirect the client followed is not counted, and bytes and times were not "
                 "recorded")


def _ts(s: str) -> _dt.datetime:
    return _dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def peak_per_second(times: list) -> int:
    """The most requests issued within any window of `PEAK_WINDOW_S` seconds (half-open, so
    two requests exactly one standing gap apart fall in different windows)."""
    ts = sorted(times)
    best, j = 0, 0
    for i, t in enumerate(ts):
        while (t - ts[j]).total_seconds() >= PEAK_WINDOW_S:
            j += 1
        best = max(best, i - j + 1)
    return best


def summarize_lines(lines: list, *, label: str, method: str, user_agent,
                    source: str) -> dict:
    """The traffic fields over request lines `{issued_at, host, path, method, status, bytes,
    elapsed_ms}`. Start is the first request issued; end is the last response received."""
    if not lines:
        raise SystemExit(f"REFUSING: {source} has no requests to summarize")
    starts = [_ts(r["issued_at"]) for r in lines]
    ends = [_ts(r["issued_at"]) + _dt.timedelta(milliseconds=int(r.get("elapsed_ms") or 0))
            for r in lines]
    start, end = min(starts), max(ends)
    elapsed = (end - start).total_seconds()
    by_host = collections.Counter(r["host"] for r in lines)
    bytes_host = collections.Counter()
    for r in lines:
        bytes_host[r["host"]] += int(r["bytes"] or 0)
    total = len(lines)
    return {
        "label": label, "method": method, "source": source, "exact_count": True,
        "started_at": start.isoformat(timespec="milliseconds"),
        "ended_at": end.isoformat(timespec="milliseconds"),
        "elapsed_seconds": round(elapsed, 3),
        "requests_total": total,
        "requests_by_host": dict(sorted(by_host.items())),
        "hosts_contacted": len(by_host),
        "bytes_total": sum(bytes_host.values()),
        "bytes_by_host": dict(sorted(bytes_host.items())),
        "mean_requests_per_second": round(total / elapsed, 3) if elapsed > 0 else None,
        "peak_requests_per_second": peak_per_second(starts),
        "user_agent": user_agent,
    }


def _user_agent_of(payload: dict):
    """The UA the run identified itself with: `params.yaml`'s, when its hash is the one the run
    recorded (the UA is inside the hash, `scan.model.params_hash`). Otherwise `None` and the
    reason, never a guess."""
    sys.path.insert(0, str(HARNESS))
    from scan import load_params
    from scan.model import params_hash
    params = load_params()
    if payload.get("params_hash") == params_hash(params):
        return params["manners"]["user_agent"], None
    return None, ("params.yaml has changed since this run (params_hash differs), so the "
                  "User-Agent it sent is not read from today's file")


def agency_names(codes: list) -> list:
    """Each body's name as `scan/targets.yaml` gives it (`CENSUS` -> `Census Bureau`), the code
    itself when the file does not list it."""
    import yaml
    doc = yaml.safe_load((HARNESS / "scan" / "targets.yaml").read_text(encoding="utf-8"))
    names = {str(a.get("code")).upper(): a.get("name") for a in doc.get("agencies") or []}
    return [names.get(str(c).upper()) or str(c) for c in codes]


def from_payload(path: Path) -> tuple:
    """(summary, request lines) for a cycle payload."""
    payload = json.loads(path.read_text(encoding="utf-8"))
    cycle = payload.get("cycle") or path.stem
    targets = payload.get("spot_targets")
    label = (f"One run of the readiness diagnostic on the {', '.join(agency_names(targets))}"
             if targets else f"Readiness diagnostic run {cycle}")
    ua, ua_note = _user_agent_of(payload)
    lines = payload.get("request_log")
    if lines is not None:
        s = summarize_lines(lines, label=label, method=(
            "Counted from the run's request log: one line per request the diagnostic sent, "
            "redirects included. Bytes are file bytes received; headers not counted."),
            user_agent=ua, source=str(path))
    else:
        per = payload.get("requests_per_host") or {}
        if not per:
            raise SystemExit(f"REFUSING: {path} has neither `request_log` nor "
                             f"`requests_per_host`; there is nothing to count")
        s = {"label": label, "method": FALLBACK_NOTE, "source": str(path),
             "exact_count": False, "started_at": None, "ended_at": None,
             "elapsed_seconds": None, "requests_total": sum(per.values()),
             "requests_by_host": dict(sorted(per.items())), "hosts_contacted": len(per),
             "bytes_total": None, "bytes_by_host": None, "mean_requests_per_second": None,
             "peak_requests_per_second": None, "user_agent": ua}
        lines = []
    s["cycle"] = cycle
    if ua_note:
        s["user_agent_note"] = ua_note
    return s, lines


def from_har(path: Path, label: str) -> dict:
    """The same fields from a HAR 1.2 export. Bytes per entry: Chrome's `_transferSize` when
    present, else `bodySize` when the browser knew it, else `content.size`."""
    har = json.loads(path.read_text(encoding="utf-8"))
    entries = (har.get("log") or {}).get("entries") or []
    lines, uas = [], collections.Counter()
    import urllib.parse
    for e in entries:
        req, resp = e.get("request") or {}, e.get("response") or {}
        parts = urllib.parse.urlsplit(req.get("url", ""))
        if parts.scheme not in ("http", "https"):
            continue        # data: and blob: URLs never left the browser
        size = resp.get("_transferSize")
        if not isinstance(size, (int, float)) or size < 0:
            size = resp.get("bodySize")
        if not isinstance(size, (int, float)) or size < 0:
            size = (resp.get("content") or {}).get("size") or 0
        lines.append({"issued_at": e["startedDateTime"], "host": parts.netloc,
                      "path": parts.path or "/", "method": req.get("method", "GET"),
                      "status": resp.get("status"), "bytes": int(size),
                      "elapsed_ms": int(round(float(e.get("time") or 0)))})
        for h in req.get("headers") or []:
            if str(h.get("name", "")).lower() == "user-agent":
                uas[h.get("value")] += 1
    ua = uas.most_common(1)[0][0] if uas else None
    return summarize_lines(lines, label=label, method=(
        f"Read from a browser HAR export ({path.name}): one line per request the page made. "
        f"Bytes are transfer sizes as the browser reports them."), user_agent=ua,
        source=str(path))


def write_tsv(lines: list, path: Path) -> None:
    cols = ("issued_at", "host", "path", "method", "status", "bytes")
    out = ["\t".join(cols)]
    for r in lines:
        out.append("\t".join(str(r.get(c, "")) for c in cols))
    path.write_text("\n".join(out) + "\n", encoding="utf-8")


def _mb(b) -> str:
    return "not measured" if b is None else f"{b / MB:.2f}"


def render_md(s: dict) -> str:
    out = [s["method"] if not s.get("exact_count") else f"Method: {s['method']}", "",
           f"# {s['label']}", ""]
    rows = [("Started", s.get("started_at") or "not recorded"),
            ("Finished", s.get("ended_at") or "not recorded"),
            ("Seconds, first request to last response",
             "not recorded" if s.get("elapsed_seconds") is None else f"{s['elapsed_seconds']:g}"),
            ("Requests", str(s["requests_total"])),
            ("Hosts contacted", str(s["hosts_contacted"])),
            ("Megabytes received", _mb(s.get("bytes_total"))),
            ("Mean requests per second",
             "not measured" if s.get("mean_requests_per_second") is None
             else f"{s['mean_requests_per_second']:.2f}"),
            ("Peak requests in any one second",
             "not measured" if s.get("peak_requests_per_second") is None
             else str(s["peak_requests_per_second"])),
            ("Identified itself as", s.get("user_agent") or
             s.get("user_agent_note") or "not recorded")]
    out += ["| | |", "|---|---|"] + [f"| {k} | {v} |" for k, v in rows] + [""]
    out += ["| Host | Requests | Megabytes |", "|---|---:|---:|"]
    for h, n in s["requests_by_host"].items():
        b = (s.get("bytes_by_host") or {}).get(h) if s.get("bytes_by_host") else None
        out.append(f"| {h} | {n} | {_mb(b)} |")
    return "\n".join(out) + "\n"


def _cell(v, fmt) -> str:
    return "not measured" if v is None else fmt(v)


def average_rate(s: dict):
    """Requests over seconds. Computed from the two counts whenever both exist, so a baseline
    that recorded only totals (the Resource Timing reading) still has one."""
    n, t = s.get("requests_total"), s.get("elapsed_seconds")
    return n / t if n is not None and t else None


def compare(a: dict, b: dict) -> str:
    """One small table, `a` and `b` as its two columns.

    The task's five rows, and one more: the average rate. The 2026-12-10 dry run sent more
    requests than one homepage visit and spread them over five minutes; without the rate the
    table shows the first and hides the second, which is the manners claim."""
    rows = [
        ("Requests", lambda s: s.get("requests_total"), str),
        ("Hosts contacted", lambda s: s.get("hosts_contacted"), str),
        ("Megabytes", lambda s: s.get("bytes_total"), lambda v: f"{v / MB:.2f}"),
        ("Seconds", lambda s: s.get("elapsed_seconds"), lambda v: f"{v:.1f}"),
        ("Average requests per second", average_rate, lambda v: f"{v:.1f}"),
        ("Peak requests per second", lambda s: s.get("peak_requests_per_second"), str),
    ]
    out = [f"| | {a['label']} | {b['label']} |", "|---|---:|---:|"]
    for name, get, fmt in rows:
        out.append(f"| {name} | {_cell(get(a), fmt)} | {_cell(get(b), fmt)} |")
    return "\n".join(out) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--from", dest="payload", metavar="PAYLOAD")
    g.add_argument("--har", metavar="FILE")
    g.add_argument("--compare", nargs=2, metavar=("A", "B"))
    ap.add_argument("--label", default="One visit to the census.gov homepage",
                    help="with --har: the column name the comparison shows")
    ap.add_argument("--out", default=None, metavar="PATH",
                    help="with --har: the .traffic.json to write (default beside the HAR); "
                         "with --compare: a .md to write the table to")
    a = ap.parse_args(argv)
    if a.payload:
        p = Path(a.payload)
        s, lines = from_payload(p)
        stem = p.with_suffix("")
        Path(f"{stem}.traffic.json").write_text(json.dumps(s, indent=1) + "\n",
                                                encoding="utf-8")
        md = render_md(s)
        Path(f"{stem}.traffic.md").write_text(md, encoding="utf-8")
        if lines:
            write_tsv(lines, Path(f"{stem}.requests.tsv"))
        print(md, end="")
        return 0
    if a.har:
        p = Path(a.har)
        s = from_har(p, a.label)
        out = Path(a.out) if a.out else p.with_suffix(".traffic.json")
        out.write_text(json.dumps(s, indent=1) + "\n", encoding="utf-8")
        print(render_md(s), end="")
        return 0
    sa, sb = (json.loads(Path(x).read_text(encoding="utf-8")) for x in a.compare)
    table = compare(sa, sb)
    if a.out:
        Path(a.out).write_text(table, encoding="utf-8")
    print(table, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
