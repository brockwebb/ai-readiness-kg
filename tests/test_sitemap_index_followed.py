"""The list-of-pages check (A5) follows a sitemap INDEX to the sitemaps it names.

`cc_tasks/2026-12-11_AR-007_the_sitemap_check_follows_a_sitemap_index_and_census_is_run_again_
today.md` Part A, and the defect it fixes (Seldon task `37a363eb`): `collectors/sitemap.py`
read the `<loc>` entries of every declared sitemap as if they were pages. In a sitemap index
(sitemaps.org protocol, "Using Sitemap index files") those entries are the addresses of MORE
sitemaps, so `covers_product` was false for every site that lists its pages through an index,
and www.census.gov, whose `/sitemapindex/census.xml` lists `/programs-surveys/acs.html`, read
"could not tell" on 2026-12-10.

Loopback only. The server is a stdlib `http.server` over a tmp directory, not a control
fixture: the control set is a pre-registered instrument (`fixture_expectations.py`) and this
test needs none of its machinery. Virtual time, so the per-host gap is asserted from the
fetcher's own stamps rather than waited for.
"""
from __future__ import annotations

import functools
import http.server
import socketserver
import sys
import threading
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "assessment" / "harness"))

from scan import load_params                                        # noqa: E402
from scan.clock import VirtualClock                                 # noqa: E402
from scan.collectors import robots as robots_col                    # noqa: E402
from scan.collectors import sitemap as sitemap_col                  # noqa: E402
from scan.manners import Fetcher                                    # noqa: E402
from scan.rules import judge as judge_rule                          # noqa: E402

NS = 'xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"'


def _urlset(urls):
    return (f'<?xml version="1.0" encoding="UTF-8"?><urlset {NS}>'
            + "".join(f"<url><loc>{u}</loc></url>" for u in urls) + "</urlset>")


def _index(urls):
    return (f'<?xml version="1.0" encoding="UTF-8"?><sitemapindex {NS}>'
            + "".join(f"<sitemap><loc>{u}</loc></sitemap>" for u in urls) + "</sitemapindex>")


class _Quiet(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map,
                      ".xml": "application/xml", ".txt": "text/plain"}

    def log_message(self, *a):  # noqa: D401 - silence the test output
        pass


@pytest.fixture
def site(tmp_path):
    """A loopback site whose robots.txt names a sitemap index and a small flat sitemap, the
    shape www.census.gov serves. Yields `(base, write)`; `write(name, text)` adds a file."""
    handler = functools.partial(_Quiet, directory=str(tmp_path))
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    base = f"http://127.0.0.1:{httpd.server_address[1]}"
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()

    def write(name, text):
        p = tmp_path / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    try:
        yield base, write
    finally:
        httpd.shutdown()
        httpd.server_close()


def _run(base, product, params):
    f = Fetcher(params, clock=VirtualClock())
    r = robots_col.fetch(f, "A4", "test:index", product, params)
    declared = ((r[0].parsed or {}).get("sitemaps") or []) if r else []
    obs = sitemap_col.fetch(f, "A5", "test:index", product, params, declared_sitemaps=declared)
    return f, obs, judge_rule("RULE-A5-v2", obs, params)


def _census_shape(base, write, n_children):
    """robots.txt names `/sitemapindex/sitemap.xml` (an index of `n_children` files) and
    `/sitemap.xml` (a flat list that does NOT name the product). The product is listed only
    in the LAST child, so a collector that stops short of it cannot find it."""
    product = f"{base}/programs-surveys/acs.html"
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {base}/sitemapindex/sitemap.xml\n"
                        f"Sitemap: {base}/sitemap.xml\n")
    write("sitemap.xml", _urlset([f"{base}/help/topics/a.html", f"{base}/help/topics/b.html"]))
    children = [f"{base}/sitemapindex/child{i}.xml" for i in range(n_children)]
    write("sitemapindex/sitemap.xml", _index(children))
    for i in range(n_children):
        pages = [f"{base}/page{i}.html"] + ([product] if i == n_children - 1 else [])
        write(f"sitemapindex/child{i}.xml", _urlset(pages))
    return product


def test_a_page_listed_only_in_an_index_child_passes_and_the_children_keep_the_gap(site):
    base, write = site
    params = load_params()
    product = _census_shape(base, write, 3)
    f, obs, finding = _run(base, product, params)
    assert finding.verdict == "pass", finding.reason
    child_obs = [o for o in obs if "/sitemapindex/child" in o.target_url]
    assert len(child_obs) == 3, [o.target_url for o in obs]
    assert any((o.parsed or {}).get("covers_product") for o in child_obs)
    idx = [o for o in obs if o.target_url.endswith("/sitemapindex/sitemap.xml")][0]
    assert idx.parsed["is_index"] is True and idx.parsed["covers_product"] is False
    # Each child an Observation of its own, naming the index that named it.
    assert all(o.parsed.get("listed_in") == idx.target_url for o in child_obs)
    # The gap: every request to this host, children included, at least the standing interval
    # after the one before it (`manners.requests_per_second_per_host`).
    host = base.split("//", 1)[1]
    gap = 1.0 / float(params["manners"]["requests_per_second_per_host"])
    stamps = f.request_times[host]
    assert len(stamps) >= 2 + 3 + 1  # robots, two declared, three children, and the probes
    assert all(b - a >= gap - 1e-9 for a, b in zip(stamps, stamps[1:])), stamps


def test_a_child_over_the_cap_is_unread_and_the_check_cannot_tell(site):
    base, write = site
    params = load_params()
    cap = int(params["a5_discovery"]["index_children_cap"])
    product = _census_shape(base, write, cap + 2)
    _f, obs, finding = _run(base, product, params)
    unread = [o for o in obs if o.error_class == "unprobed_over_cap"]
    assert len(unread) == 2, [(o.target_url, o.error_class) for o in obs]
    assert all(o.request.get("not_requested") for o in unread)
    assert finding.verdict == "error", (finding.verdict, finding.reason)


def test_every_list_read_and_the_page_in_none_fails(site):
    base, write = site
    params = load_params()
    _census_shape(base, write, 2)
    _f, _obs, finding = _run(base, f"{base}/not-listed.html", params)
    assert finding.verdict == "fail", finding.reason


def test_an_index_nested_in_an_index_is_followed_one_level_and_no_further(site):
    base, write = site
    params = load_params()
    product = f"{base}/deep.html"
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {base}/sitemap-top.xml\n")
    write("sitemap-top.xml", _index([f"{base}/mid.xml"]))
    write("mid.xml", _index([f"{base}/mid2.xml", f"{base}/leaf.xml"]))
    write("leaf.xml", _urlset([product]))
    write("mid2.xml", _index([f"{base}/too-deep.xml"]))
    write("too-deep.xml", _urlset([f"{base}/x.html"]))
    _f, obs, finding = _run(base, product, params)
    urls = {o.target_url: o for o in obs}
    assert f"{base}/leaf.xml" in urls and urls[f"{base}/leaf.xml"].parsed["covers_product"]
    assert urls[f"{base}/mid2.xml"].parsed["is_index"] is True
    deep = urls[f"{base}/too-deep.xml"]
    assert deep.error_class == "unprobed_over_cap" and deep.request.get("not_requested")
    assert finding.verdict == "pass", finding.reason


def test_a_gzipped_child_is_read(site, tmp_path):
    import gzip
    base, write = site
    params = load_params()
    product = f"{base}/zipped.html"
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {base}/sitemap-idx.xml\n")
    write("sitemap-idx.xml", _index([f"{base}/c.xml.gz"]))
    (tmp_path / "c.xml.gz").write_bytes(gzip.compress(_urlset([product]).encode()))
    _f, obs, finding = _run(base, product, params)
    assert finding.verdict == "pass", (finding.reason,
                                       [(o.target_url, o.parsed) for o in obs])


def test_the_two_december_census_a5_results_are_withdrawn_on_the_log():
    """AR-007 Part C step 1: the eight A5 Findings on CENSUS from `spot_census_2026-12-10` and
    `spot_census_2026-12-10b` carry a `finding_withdrawn` overlay naming the faulty method and
    the run that replaces them; nothing else of December's is withdrawn."""
    from kg import eventlog
    ws = [e for e in eventlog.replay() if e.get("event_type") == "finding_withdrawn"
          and str(e.get("cycle", "")).startswith("spot_census_2026-12-10")]
    assert len(ws) == 8 and len({w["finding_id"] for w in ws}) == 8
    assert {w["cycle"] for w in ws} == {"spot_census_2026-12-10", "spot_census_2026-12-10b"}
    assert {w["leg"] for w in ws} == {"A5"}
    assert all(w["replaced_by"] == "spot_census_2026-12-11" and "sitemap INDEX" in w["reason"]
               for w in ws)
