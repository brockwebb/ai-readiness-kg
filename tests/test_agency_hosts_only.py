"""A run bounded to the agency's own hosts contacts nothing else, and says so on the record.

`cc_tasks/2026-12-10_AR-006_the_demo_run_stays_on_census_hosts_and_the_demo_pack_reaches_main.md`
Part B step 3: "a body whose frame names host A, a check that would read host B; with the option
on, zero requests reach B and the check carries the reason above; with the option off,
behaviour is exactly as before."

Two real `http.server`s on loopback count, on THEIR side, every request they answered. Host A is
`127.0.0.1:<port A>`, the body's site; host B is `localhost:<port B>`, a different host name, so
the scope test is the real one (`manners.same_site` on the host, port ignored). The scope here
declares no loopback exemption, because both fixtures are loopback and the exemption would
let B through; the real run's scope exempts loopback for the control fixtures only. The fetcher
is the real `scan.manners.Fetcher` over a real `httpx.Client` on a `VirtualClock`; the check is
the real DCAT collector (`dcat.fetch_catalog_url`), the one that read the department's data
inventory on the first dry run. A to B is also reached by a redirect, which is how the first dry
run reached nces.ed.gov.
"""
from __future__ import annotations

import http.server
import sys
import threading
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "assessment" / "harness"))

from scan import errors, load_params                                # noqa: E402
from scan.clock import VirtualClock                                 # noqa: E402
from scan.collectors import dcat                                    # noqa: E402
from scan.manners import Fetcher                                    # noqa: E402

REASON = ("not run: this check reads a site outside the agency's own (the department's data "
          "inventory, the federal data catalog)")
CATALOG = b'{"dataset": []}'


def _server(redirect_to: dict):
    seen: list = []

    class H(http.server.BaseHTTPRequestHandler):
        def _answer(self, with_body):
            seen.append((self.command, self.path))
            if self.path == "/away":
                self.send_response(302)
                self.send_header("Location", redirect_to["url"])
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            body = (b"User-agent: *\nAllow: /\n" if self.path == "/robots.txt" else CATALOG)
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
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

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, seen


@pytest.fixture()
def hosts():
    target: dict = {}
    a, seen_a = _server(target)
    b, seen_b = _server({})
    base_a = f"http://127.0.0.1:{a.server_address[1]}"
    base_b = f"http://localhost:{b.server_address[1]}"
    target["url"] = f"{base_b}/data.json"
    try:
        yield base_a, seen_a, base_b, seen_b
    finally:
        for s in (a, b):
            s.shutdown()
            s.server_close()


SCOPE = {"bodies": ["TEST"], "site_keys": ["127.0.0.1"], "loopback": []}


def _check(fetcher, base_a, base_b):
    """The department's inventory on B, read for a product on A; then A's page that redirects
    to B; then A's own inventory."""
    params = load_params()
    out = dcat.fetch_catalog_url(fetcher, "D4", "doc-a", f"{base_b}/data.json",
                                 f"{base_a}/product.html", params)
    red = fetcher_result(fetcher, f"{base_a}/away")
    own = dcat.fetch_catalog_url(fetcher, "D4", "doc-a", f"{base_a}/data.json",
                                 f"{base_a}/product.html", params)
    return out, red, own


def fetcher_result(fetcher, url):
    try:
        return fetcher.raw_get(url)
    except errors.OutsideBodyHosts as exc:
        return exc


def test_option_on_reaches_nothing_outside_and_says_why(hosts):
    base_a, seen_a, base_b, seen_b = hosts
    f = Fetcher(load_params(), clock=VirtualClock(), contact_scope=SCOPE)
    (obs,), red, (own,) = _check(f, base_a, base_b)

    assert seen_b == [], f"host B was contacted: {seen_b}"
    # The check on B is recorded as could-not-look, with the reason in plain words.
    assert obs.error_class == "outside_body_hosts"
    assert errors.is_blind(obs.error_class, errors.HARNESS_CURRENT)
    assert "outside_body_hosts" in errors.NOT_REQUESTED
    assert REASON in obs.response["error"]
    assert errors.note_for("outside_body_hosts") == REASON
    # The redirect off A is not followed; A's own answer to it is still on the request log.
    assert isinstance(red, errors.OutsideBodyHosts)
    assert ("GET", "/away") in seen_a
    assert any(r["path"] == "/away" and r["status"] == 302 for r in f.request_log)
    assert all(r["host"].startswith("127.0.0.1") for r in f.request_log)
    # A itself is measured as before.
    assert own.error_class is None and own.parsed["present"]


def test_option_off_is_exactly_as_before(hosts):
    base_a, seen_a, base_b, seen_b = hosts
    f = Fetcher(load_params(), clock=VirtualClock())
    (obs,), red, (own,) = _check(f, base_a, base_b)

    assert f.contact_scope is None
    assert obs.error_class is None and obs.parsed["present"]
    assert ("GET", "/data.json") in seen_b and ("GET", "/robots.txt") in seen_b
    assert red["status"] == 200 and red["final_url"] == f"{base_b}/data.json"
    assert own.error_class is None
    assert not f.client.event_hooks["request"] and not f.client.event_hooks["response"]


def test_census_scope_is_read_from_the_frame():
    """Part B step 1: the real list, from the frame, for CENSUS."""
    from scan import run as _run
    scope = _run.body_contact_scope(load_params(), ["CENSUS"])
    assert scope["site_keys"] == ["census.gov"]
    f = Fetcher(load_params(), clock=VirtualClock(), contact_scope=scope)
    for host in ("www.census.gov", "api.census.gov", "data.census.gov", "www2.census.gov",
                 "127.0.0.1", "localhost"):
        assert f.in_scope(f"https://{host}/x"), host
    for host in ("www.commerce.gov", "catalog.data.gov", "nces.ed.gov", "census.gov.example"):
        assert not f.in_scope(f"https://{host}/x"), host
