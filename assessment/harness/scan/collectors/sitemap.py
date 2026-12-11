"""Sitemap and discovery-surface observation for A5, via `ultimate-sitemap-parser`.

Reads the sitemap at the path robots.txt DECLARES where there is one, not only the fixed
`/sitemap.xml` — closing one of the four probe-depth gaps `assessment_protocol.md` §9 lists so
that nobody rediscovers them.

**A declaration is followed only within the SITE** (`cc_tasks/2026-09-09_closeout_and_manners.md`
decision 3). Cycle 3 followed two declarations onto apex netlocs and, because this collector
called `raw_get` directly, did so without reading those netlocs' `robots.txt` first. Robots-first
now lives in the fetcher, and the site bound lives here: an off-site declaration is recorded
with its URL and never requested, because it names somebody else's site.
"""
from __future__ import annotations

import gzip
import urllib.parse
import xml.etree.ElementTree as ET

from ..errors import classify_exception, classify_status
from ..manners import same_site, site_key
from ..model import Observation, store_evidence

#: 0.2.0 (AR-007): a sitemap INDEX is followed to its child sitemaps, each an Observation of
#: its own; an index's `covers_product` is False (its entries are sitemaps, not pages).
VERSION = "0.2.0"

#: The two bytes every gzip member starts with (RFC 1952 §2.3.1).
_GZIP_MAGIC = b"\x1f\x8b"


def fetch(fetcher, leg: str, doc_id: str, product_url: str, params: dict,
          declared_sitemaps: list | None = None, spec_code: str | None = None) -> list:
    parts = urllib.parse.urlsplit(product_url)
    base = f"{parts.scheme}://{parts.netloc}"
    obs, seen = [], set()
    candidates = list(declared_sitemaps or []) + [
        urllib.parse.urljoin(base, p) for p in params["manners"]["always_fetch_paths"]
        if "sitemap" in p]
    declared = set(declared_sitemaps or [])
    budget = {"left": int(params["a5_discovery"]["index_children_cap"])}
    for url in candidates + [urllib.parse.urljoin(base, p)
                             for p in params["a5_discovery"]["well_known_probes"]]:
        if url in seen:
            continue
        seen.add(url)
        # DECISION 3 (`cc_tasks/2026-09-09_closeout_and_manners.md`): a `robots.txt` may name
        # its sitemap on any host, and following the name off the SITE is not discovery, it is
        # a second site. The declaration is evidence and is recorded with its URL; no request
        # is made. Same-site siblings ARE followed: `www.samhsa.gov` declaring
        # `samhsa.gov/sitemap.xml` is one site by the registrable-domain test, and the fetcher
        # reads that netloc's own robots.txt before touching it (DD-062).
        if url in declared and not same_site(url, product_url):
            obs.append(Observation.make(
                spec_code or leg, leg, doc_id, url, "sitemap", VERSION, params,
                {"method": None, "url": url, "not_requested": True},
                {"status": None, "headers": {}, "body_sha256": None, "body_path": None,
                 "bytes": 0, "elapsed_ms": 0},
                parsed={"present": None, "served_content_type": None,
                        "wrong_content_type": None, "kind": "sitemap",
                        "covers_product": None, "url_count": None,
                        "declared_by": base, "declared_site": site_key(product_url),
                        "sitemap_site": site_key(url)},
                error_class="sitemap_off_site"))
            continue
        o, children = _read(fetcher, leg, doc_id, url, product_url, params, spec_code)
        obs.append(o)
        if children is not None and not _found(obs):
            obs.extend(_follow(fetcher, leg, doc_id, url, children, product_url, params,
                               spec_code, depth=1, budget=budget, seen=seen, so_far=obs))
    return obs


def _found(obs: list) -> bool:
    """Whether any file read so far for this surface lists the product page."""
    return any((o.parsed or {}).get("covers_product") for o in obs)


def _blank_response(**extra) -> dict:
    return {"status": None, "headers": {}, "body_sha256": None, "body_path": None, "bytes": 0,
            "elapsed_ms": 0, **extra}


def _read(fetcher, leg, doc_id, url, product_url, params, spec_code, listed_in=None):
    """Fetch and parse one candidate. Returns `(Observation, children)`, where `children` is
    the list of child sitemap URLs when the file is a sitemap INDEX and None otherwise.

    `listed_in` is the index that named this file, None for a declared or fixed-path
    candidate. A child is read more strictly than a candidate, because nothing about a child
    is a guess: the site said this file is a sitemap, so a child that cannot be parsed is a
    file that went UNREAD (`parse_error`, BLIND), not an absence.
    """
    try:
        r = fetcher.raw_get(url)
    except Exception as exc:
        return Observation.make(spec_code or leg, leg, doc_id, url, "sitemap", VERSION, params,
                                {"method": "GET", "url": url},
                                _blank_response(error=f"{type(exc).__name__}: {exc}"),
                                parsed={"kind": "sitemap", "present": None,
                                        "covers_product": None, "url_count": None,
                                        **({"listed_in": listed_in} if listed_in else {})},
                                error_class=classify_exception(exc)), None
    digest, path = store_evidence(r["body"])
    ctype = (r["headers"].get("content-type") or "").split(";")[0].strip().lower()
    kind = "sitemap" if ("sitemap" in url or listed_in) else "discovery_file"
    body = r["body"]
    # A `.xml.gz` sitemap is the protocol's own compressed form. The fetch layer decodes a
    # `Content-Encoding: gzip` transfer itself (httpx); a FILE that is gzip arrives as gzip
    # bytes, whatever its content type, and is read here with the standard library.
    gzipped = body[:2] == _GZIP_MAGIC
    gzip_error = None
    if gzipped:
        try:
            body = gzip.decompress(body)
        except Exception as exc:  # recorded on the Observation below, never swallowed
            gzip_error = f"{type(exc).__name__}: {exc}"
    # As in robots.py and dcat.py: an XML path answered with HTML is absence, not a parse
    # failure. A discovery file may legitimately be text/plain (llms.txt) or JSON.
    wrong_type = bool(ctype) and not gzipped and (
        ("xml" not in ctype) if kind == "sitemap" else ctype.startswith("text/html"))
    parsed = {"present": r["status"] < 400 and bool(body.strip()) and not wrong_type,
              "served_content_type": ctype, "wrong_content_type": wrong_type,
              "kind": kind, "covers_product": None, "url_count": None}
    if listed_in:
        parsed["listed_in"] = listed_in
    if gzipped:
        parsed["gzip"] = True
    error_class = classify_status(r["status"], params)
    children = None
    if gzip_error:
        parsed["parse_error"] = gzip_error
        parsed["present"] = False
        error_class = error_class or "parse_error"
    elif parsed["present"] and parsed["kind"] == "sitemap":
        try:
            # Kept as it was in 0.1.0: the framework record names `ultimate-sitemap-parser` as
            # A5's pinned collector, and pyproject, the install closure and the adopter runbook
            # follow that pin. Nothing below calls it (AR-007 RESULT records this for a
            # follow-up); removing it is a change to the record, not to this collector.
            from usp.objects.page import SitemapPage  # noqa: F401
            from usp.tree import sitemap_tree_for_homepage  # noqa: F401
            # Parse the fetched bytes directly rather than re-crawling: the fetch above
            # already went through the manners layer, and usp's own tree walker would not.
            root = ET.fromstring(body)
            locs = [e.text.strip() for e in root.iter()
                    if (e.tag.endswith("}loc") or e.tag == "loc") and e.text]
            parsed["url_count"] = len(locs)
            parsed["sample"] = locs[:params["a5_discovery"]["sample_urls_retained"]]
            if root.tag.rsplit("}", 1)[-1] == "sitemapindex":
                # The `<loc>` entries of an index are sitemaps, not pages: the product cannot
                # be "in" an index, only in a file it names (AR-007, Seldon task 37a363eb).
                parsed["is_index"] = True
                parsed["covers_product"] = False
                children = locs
            else:
                parsed["is_index"] = False
                parsed["covers_product"] = product_url in locs
        except Exception as exc:  # recorded on the Observation, never swallowed
            parsed["parse_error"] = f"{type(exc).__name__}: {exc}"
            if listed_in:
                parsed["present"] = False
                error_class = error_class or "parse_error"
    return Observation.make(spec_code or leg, leg, doc_id, url, "sitemap", VERSION, params,
                            {"method": "GET", "url": url},
                            {"status": r["status"], "headers": r["headers"],
                             "body_sha256": digest, "body_path": path,
                             "bytes": len(r["body"]), "elapsed_ms": r["elapsed_ms"]},
                            parsed=parsed, error_class=error_class), children


def _unread(leg, doc_id, url, params, spec_code, listed_in, error_class, why):
    """A child sitemap the collector did not request: recorded with its URL and the reason,
    so the rule sees a file that went unread rather than no file at all."""
    return Observation.make(spec_code or leg, leg, doc_id, url, "sitemap", VERSION, params,
                            {"method": None, "url": url, "not_requested": True},
                            _blank_response(),
                            parsed={"present": None, "kind": "sitemap", "covers_product": None,
                                    "url_count": None, "listed_in": listed_in,
                                    "unread_because": why},
                            error_class=error_class)


def _follow(fetcher, leg, doc_id, index_url, children, product_url, params, spec_code, *,
            depth: int, budget: dict, seen: set, so_far: list) -> list:
    """Read the child sitemaps an index names, through the same fetcher (robots first, the
    per-host gap, the contact bound), each child an Observation of its own.

    Same-site only, as for a declaration (decision 3 of the 2026-09-09 closeout): a child on
    another site is recorded `sitemap_off_site` and not requested. `budget["left"]` is the
    per-surface cap (`a5_discovery.index_children_cap`); a child past it, or past
    `a5_discovery.index_max_depth`, is recorded `unprobed_over_cap` (BLIND: a file the site
    lists and nobody read). Stops, for this surface, once a file read lists the product.
    """
    out: list = []
    max_depth = int(params["a5_discovery"]["index_max_depth"])
    for child in children:
        if child in seen:
            continue
        seen.add(child)
        if _found(so_far) or _found(out):
            break
        if not same_site(child, product_url):
            out.append(Observation.make(
                spec_code or leg, leg, doc_id, child, "sitemap", VERSION, params,
                {"method": None, "url": child, "not_requested": True}, _blank_response(),
                parsed={"present": None, "kind": "sitemap", "covers_product": None,
                        "url_count": None, "listed_in": index_url,
                        "declared_site": site_key(product_url), "sitemap_site": site_key(child)},
                error_class="sitemap_off_site"))
            continue
        if depth > max_depth:
            out.append(_unread(leg, doc_id, child, params, spec_code, index_url,
                               "unprobed_over_cap",
                               f"named by an index nested deeper than "
                               f"a5_discovery.index_max_depth={max_depth}"))
            continue
        if budget["left"] <= 0:
            out.append(_unread(leg, doc_id, child, params, spec_code, index_url,
                               "unprobed_over_cap",
                               "the per-surface cap a5_discovery.index_children_cap was spent"))
            continue
        budget["left"] -= 1
        o, grandchildren = _read(fetcher, leg, doc_id, child, product_url, params, spec_code,
                                 listed_in=index_url)
        out.append(o)
        if grandchildren is not None:
            out.extend(_follow(fetcher, leg, doc_id, child, grandchildren, product_url,
                               params, spec_code, depth=depth + 1, budget=budget, seen=seen,
                               so_far=so_far + out))
    return out
