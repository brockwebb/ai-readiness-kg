"""The request log counts every request a run sends, and `traffic_summary.py` reports it.

`cc_tasks/2026-12-10_AR-005_friday_demo_pack_traffic_summary_census_run_and_the_demo_folder.md`
Part A: "One test with a loopback fixture: N requests made, N counted, bytes equal."

The server here is a real `http.server` on 127.0.0.1 that counts, on ITS side, every request it
answered and every body byte it wrote. The fetcher is the real `scan.manners.Fetcher` over a
real `httpx.Client`, on a `VirtualClock` so the standing gap costs no wall time. The two counts
are compared exactly; a robots read, a followed redirect and a HEAD are all in the run, because
those are the requests a count by call would miss or merge.
"""
from __future__ import annotations

import http.server
import json
import sys
import threading
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "assessment" / "harness"))
sys.path.insert(0, str(REPO / "scripts"))

from scan import load_params                                        # noqa: E402
from scan.clock import VirtualClock                                 # noqa: E402
from scan.manners import Fetcher                                    # noqa: E402

import traffic_summary as ts                                        # noqa: E402

BODIES = {"/robots.txt": b"User-agent: *\nAllow: /\n",
          "/b": b"<html>" + b"x" * 5000 + b"</html>",
          "/c": b"y" * 12345}


class _Counting(http.server.BaseHTTPRequestHandler):
    seen: list = []          # (method, path, body bytes written)

    def _answer(self, with_body: bool) -> None:
        # Each request is recorded BEFORE its response is written (AR-006). Recorded after, the
        # client could read the last response and the test assert before this handler thread
        # appended: the 2026-12-10 gate saw 5 of 6 at the assert and 6 in the traceback.
        if self.path == "/a":                       # one redirect hop the client follows
            self.seen.append((self.command, self.path, 0))
            self.send_response(302)
            self.send_header("Location", "/b")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        body = BODIES.get(self.path, b"not found")
        self.seen.append((self.command, self.path, len(body) if with_body else 0))
        self.send_response(200 if self.path in BODIES else 404)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if with_body:
            self.wfile.write(body)

    def do_GET(self):        # noqa: N802
        self._answer(True)

    def do_HEAD(self):       # noqa: N802
        self._answer(False)

    def log_message(self, *a):
        pass


@pytest.fixture()
def server():
    _Counting.seen = []
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Counting)
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    try:
        yield f"http://127.0.0.1:{srv.server_address[1]}", _Counting.seen
    finally:
        srv.shutdown()
        srv.server_close()


def test_n_requests_made_n_counted_bytes_equal(server, tmp_path):
    base, seen = server
    f = Fetcher(load_params(), clock=VirtualClock())
    f.raw_get(f"{base}/a")          # robots read + 302 + the page it points at
    f.raw_get(f"{base}/c")
    f.raw_head(f"{base}/c")
    f.raw_get(f"{base}/missing")

    # The server's side: robots, /a, /b, /c, HEAD /c, /missing.
    assert len(seen) == 6
    assert len(f.request_log) == len(seen)
    assert sum(r["bytes"] for r in f.request_log) == sum(n for *_, n in seen)
    assert sorted((r["method"], r["path"]) for r in f.request_log) == sorted(
        (m, p) for m, p, _ in seen)
    # The per-call counter misses the redirect hop; the log is what the server saw.
    assert sum(f.requests.values()) == len(seen) - 1

    # And the summary counts the log line by line.
    payload = tmp_path / "spot_x_2026-12-10.json"
    payload.write_text(json.dumps({"cycle": "spot_x_2026-12-10", "spot_targets": ["X"],
                                   "params_hash": "not-today", "request_log": f.request_log}))
    assert ts.main(["--from", str(payload)]) == 0
    s = json.loads((tmp_path / "spot_x_2026-12-10.traffic.json").read_text())
    assert s["exact_count"] is True
    assert s["requests_total"] == 6
    assert s["bytes_total"] == sum(n for *_, n in seen)
    assert s["hosts_contacted"] == 1
    assert s["user_agent"] is None and "params_hash differs" in s["user_agent_note"]
    tsv = (tmp_path / "spot_x_2026-12-10.requests.tsv").read_text().splitlines()
    assert len(tsv) == 1 + 6


def test_a_payload_without_the_log_says_so_on_its_first_line(tmp_path, capsys):
    payload = tmp_path / "scan_old.json"
    payload.write_text(json.dumps({"cycle": "scan_old", "params_hash": "x",
                                   "requests_per_host": {"www.census.gov": 241}}))
    assert ts.main(["--from", str(payload)]) == 0
    first = capsys.readouterr().out.splitlines()[0]
    assert first == ts.FALLBACK_NOTE
    s = json.loads((tmp_path / "scan_old.traffic.json").read_text())
    assert s["requests_total"] == 241 and s["bytes_total"] is None


def test_peak_is_the_most_requests_in_any_one_second():
    import datetime as dt
    t0 = dt.datetime(2026, 12, 10, tzinfo=dt.timezone.utc)
    at = [t0 + dt.timedelta(seconds=s) for s in (0, 1.0, 2.0, 2.1, 2.2, 3.5)]
    assert ts.peak_per_second(at) == 3


def test_har_and_compare(tmp_path, capsys):
    har = {"log": {"entries": [
        {"startedDateTime": "2026-12-09T18:10:00.000Z", "time": 100,
         "request": {"method": "GET", "url": "https://www.census.gov/",
                     "headers": [{"name": "User-Agent", "value": "Chrome"}]},
         "response": {"status": 200, "_transferSize": 2_000_000}},
        {"startedDateTime": "2026-12-09T18:10:00.500Z", "time": 2000,
         "request": {"method": "GET", "url": "https://cdn.example.com/a.js", "headers": []},
         "response": {"status": 200, "bodySize": -1, "content": {"size": 3_000_000}}},
        {"startedDateTime": "2026-12-09T18:10:00.600Z", "time": 0,
         "request": {"method": "GET", "url": "data:image/png;base64,xx", "headers": []},
         "response": {"status": 200, "content": {"size": 10}}}]}}
    hp = tmp_path / "homepage.har"
    hp.write_text(json.dumps(har))
    assert ts.main(["--har", str(hp)]) == 0
    s = json.loads((tmp_path / "homepage.traffic.json").read_text())
    assert (s["requests_total"], s["hosts_contacted"], s["bytes_total"]) == (2, 2, 5_000_000)
    assert s["elapsed_seconds"] == 2.5 and s["user_agent"] == "Chrome"
    capsys.readouterr()
    run = dict(s, label="One run", elapsed_seconds=300.0, peak_requests_per_second=None)
    rp = tmp_path / "run.traffic.json"
    rp.write_text(json.dumps(run))
    assert ts.main(["--compare", str(tmp_path / "homepage.traffic.json"), str(rp)]) == 0
    table = capsys.readouterr().out
    assert "| Megabytes | 5.00 | 5.00 |" in table
    assert "| Peak requests per second | 2 | not measured |" in table
