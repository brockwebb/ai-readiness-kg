"""Crawler manners: the scanner obeys the file it measures. **No model calls.**

Task §2.4. RFC 9309 — an instrument that measures robots.txt compliance and then ignores
robots.txt is not an instrument, it is a hypocrite with a user agent. Identified UA, one
request per second per host, exponential backoff on 429/503, no forms, no logins, no
query-string fuzzing.

The one carve-out is stated in `params.yaml` and is not a loophole: `/robots.txt`,
`/sitemap*.xml`, `/llms.txt`, `/data.json` and `/.well-known/*` are always fetched, because
they ARE the object of measurement. A robots.txt that disallows `/robots.txt` cannot thereby
hide it from a measurement OF robots.txt. Every other path is fetched only if allowed for this
UA, and a disallow is recorded as an Observation with `error_class: robots_disallowed` — a
refusal is evidence, not an absence.

The carve-out yields to one thing: a `robots.txt` that is UNREACHABLE (5xx, or a network
failure on the read). RFC 9309 §2.3.1.4 says the crawler "MUST assume complete disallow", and
that is an instruction about the server, not a rule in a file the carve-out could override —
so every fetch to that netloc but `/robots.txt` itself is refused for the cycle
(`robots_access`, `cc_tasks/2026-09-18_manners_status_and_b5_control.md` decision 1).

A host's `Crawl-delay` slows us down and never speeds us up: the interval to a netloc is
`max(standing, Crawl-delay)` for the group that applies to this UA, and a delay above
`manners.crawl_delay_max_s` sets the host aside for the cycle
(`cc_tasks/2026-10-11_manners_honours_crawl_delay.md`; see `crawl_delay_of`).
"""
from __future__ import annotations

import collections
import logging
import math
import threading
import urllib.parse
from pathlib import Path

VERSION = "0.1.0"

#: The parsed-rules slot for a netloc whose `robots.txt` is UNREACHABLE. A sentinel rather than
#: a parsed "Disallow: /" so the refusal can say why, and so nobody mistakes it for the host's
#: own policy: an unreachable file declares nothing.
DISALLOW_ALL = object()

_log = logging.getLogger("scan.manners")

#: The two spellings Protego reads, and so the two this module scans for values it ignored.
_CRAWL_DELAY_FIELDS = ("crawl-delay", "crawl delay")


def _delay_seconds(value) -> float | None:
    """A `Crawl-delay` value as non-negative finite seconds, or `None` when it is not one.

    Protego casts with `float()` and keeps what casts, so `-5`, `nan` and `inf` reach us as
    numbers; none is a delay a host could have meant, and each is ignored like `soon` is."""
    try:
        x = float(value)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) and x >= 0 else None


def crawl_delay_of(rp, text: str, user_agent: str) -> tuple:
    """`(delay_s or None, ignored)` for one parsed robots.txt. **Pure.**

    `cc_tasks/2026-10-11_manners_honours_crawl_delay.md` decision 1. RFC 9309 (corpus/kernel/
    rfc-9309-robots-exclusion-protocol.md) does not define `Crawl-delay`; its §2.2.4 "Other
    Records" lets a crawler interpret records the RFC does not define. The value is the one in
    the group that applies to `user_agent`, chosen by Protego's matcher, which is the same
    matcher `allowed()` asks for Allow and Disallow, so one group answers both questions.

    `ignored` lists every `Crawl-delay` line in the file whose value is not a non-negative
    number, `{"line", "value"}`, 1-based. Logged and recorded, never guessed at: Protego drops
    an unparseable value silently, and a host that wrote `Crawl-delay: soon` asked for something
    a reader of the cycle should be able to see we did not do.
    """
    ignored = []
    for n, raw in enumerate(text.splitlines(), 1):
        field, sep, value = raw.split("#", 1)[0].partition(":")
        if sep and field.strip().lower() in _CRAWL_DELAY_FIELDS:
            if _delay_seconds(value.strip()) is None:
                ignored.append({"line": n, "value": value.strip()})
    if rp is None or rp is DISALLOW_ALL:
        return None, ignored
    return _delay_seconds(rp.crawl_delay(user_agent)), ignored


def robots_access(status, error_class: str | None = None) -> tuple:
    """`(robots_status, decision, rfc9309_clause)` for one read of a `robots.txt`. **Pure.**

    RFC 9309 §2.3.1 (corpus/kernel/rfc-9309-robots-exclusion-protocol.md), clause by clause,
    and nothing added to it:

    * §2.3.1.1 Successful Access — a 2xx: "the crawler MUST follow the parseable rules".
    * §2.3.1.2 Redirects — followed by the client under `manners.follow_redirects` /
      `max_redirects` (five, the RFC's "at least five"), and the table applies to the FINAL
      response. "If there are more than five consecutive redirects, crawlers MAY assume that
      the robots.txt file is unavailable": `redirect_loop` is unavailable, and so is a final
      3xx the client could not follow — no robots.txt was reached either way.
    * §2.3.1.3 "Unavailable" — "status codes ... in the 400-499 range": "the crawler MAY access
      any resources on the server". 429 is in that range and is read as the RFC reads it; the
      fetcher has already retried it under `backoff_on_status` before this table sees it.
    * §2.3.1.4 "Unreachable" — "server or network errors ... the crawler MUST assume complete
      disallow ... server errors are identified by status codes in the 500-599 range." A
      transport failure (timeout, reset, DNS, anything `classify_exception` names) is the
      network half of the same clause.
    """
    if status is None:
        if error_class == "redirect_loop":
            return "unavailable", "allow_all", "2.3.1.2"
        return "unreachable", "disallow_all", "2.3.1.4"
    if 200 <= status < 300:
        return "successful", "rules", "2.3.1.1"
    if 300 <= status < 400:
        return "unavailable", "allow_all", "2.3.1.2"
    if 400 <= status < 500:
        return "unavailable", "allow_all", "2.3.1.3"
    return "unreachable", "disallow_all", "2.3.1.4"


class Fetcher:
    """A rate-limited, robots-respecting HTTP client. One per run, shared by every worker.

    **Thread-safe, with politeness per netloc and nothing across netlocs** (DN-013-R2,
    `cc_tasks/2026-10-07_parallel_hosts_and_fast_gate.md` decision 1). `run.run_cycle` runs one
    worker per surface netloc, and two workers can still reach ONE netloc: an off-roster host
    several bodies declare (`www.usda.gov`), or a sibling a collector follows. So every netloc
    has its own re-entrant lock, held from the robots gate through the request and its
    backoff, and that lock is the only thing that netloc's clock, robots cache and request
    count are read or written under. Two workers on one netloc therefore wait on one clock
    and never have two requests in flight to it, which is what the serial runner guaranteed
    by construction. Workers on different netlocs share no lock but the bookkeeping one, which
    is never held across I/O.

    Prior art, adopted: Heritrix's per-host frontier queues with a politeness delay between
    requests to one host, and Scrapy's `CONCURRENT_REQUESTS_PER_DOMAIN` with `DOWNLOAD_DELAY`.
    Ours is the stricter Heritrix setting, one request in flight per host. The rate, the UA,
    robots-first and the refusal rules are unchanged.

    Re-entrant because the gate fetches: `raw_get` on a netloc reads that netloc's
    `robots.txt` through `raw_get` again, and `raw_head`'s GET fallback is a `raw_get` on the
    same URL. No path takes a second netloc's lock while holding one (a redirect is followed
    inside the HTTP client, under the requested netloc's lock), so the locks cannot deadlock.
    The HTTP client is shared: httpx's sync transport is httpcore's `ConnectionPool`, which
    guards its pool state with a thread lock (`_optional_thread_lock`, httpcore 1.0.9), and
    `tests/test_parallel_hosts.py` drives one client from several workers.
    """

    def __init__(self, params: dict, client=None, clock=None, contact_scope=None) -> None:
        """`clock` defaults to the real one. A caller that wants virtual time passes it here
        and nowhere else; `run.py::main` does not accept one, so a cycle against real hosts
        cannot be constructed unthrottled (`cc_tasks/2026-09-10_virtual_time.md` decision 1).

        `contact_scope` is None (every host the collectors name may be contacted, as before) or
        `{"bodies": [...], "site_keys": [...], "loopback": [...]}`: the hosts this run may
        contact, which `run.py --agency-hosts-only` builds from the frame (AR-006 Part B). A
        URL outside it raises `OutsideBodyHosts` before its robots read and before any request;
        a redirect hop outside it is refused before it is sent."""
        import httpx
        from .clock import REAL
        self.p = params["manners"]
        self.params = params
        self.clock = clock or REAL
        self._last: dict = {}
        self._robots: dict = {}
        #: netloc -> the `Crawl-delay` that applies to this UA, in seconds, when one does.
        #: Written under that netloc's lock by the robots read, read under it by `_wait`.
        self._crawl_delay: dict = {}
        #: netloc -> the refusal reason, for a netloc whose delay is over the ceiling.
        self._over_ceiling: dict = {}
        #: netloc -> its lock (see the class docstring). Created on first contact under
        #: `_locks_guard`, so two workers reaching a new netloc at once get the same lock.
        self._host_locks: dict = {}
        self._locks_guard = threading.Lock()
        #: Guards the containers every netloc appends to (`request_times`, `requests`,
        #: `robots_log`). Held for one append, never across I/O or a sleep.
        self._book = threading.Lock()
        #: Per netloc, the times at which a request was issued, on THIS fetcher's clock. The
        #: limiter's contract is a minimum gap between consecutive requests to one host, and
        #: under a virtual clock that contract is assertable instead of merely slept through
        #: (decision 2).
        self.request_times: dict = {}
        #: Requests actually issued, per host. Counted here rather than derived from
        #: Observations because an Observation is not a request: A1/A3's link probe issues one
        #: HEAD per link and records them inside ONE observation's `parsed`, and a 429 retry or
        #: a HEAD-refused GET fallback issues a second request under the same record. This is
        #: the number the manners claim is about — what this scanner asked of someone else's
        #: server — so it is the number the cycle reports (`cc_tasks/2026-09-07_scan_run_2.md`
        #: §2, which asserts the shared link probe against it).
        self.requests: collections.Counter = collections.Counter()
        #: One line per netloc whose `robots.txt` this fetcher read: the status, what RFC 9309
        #: §2.3.1 makes of it, and the decision taken. The manners log line
        #: (`cc_tasks/2026-09-18_manners_status_and_b5_control.md` decision 1): the cycle
        #: payload carries it, so the template's manners gate can replay each decision from the
        #: cycle's own record rather than trusting that the fetcher took it.
        self.robots_log: list = []
        #: One line per HTTP exchange this fetcher made: wall-clock time issued, host, path,
        #: method, status, bytes received. Recording only, read by no rule, verdict or
        #: re-derivation (`cc_tasks/2026-12-10_AR-005_friday_demo_pack_traffic_summary_census_
        #: run_and_the_demo_folder.md` Part A): `scripts/traffic_summary.py` reads it to say
        #: what one run asked of a website. A redirect the HTTP client followed is a request
        #: the server answered, so each hop in `resp.history` gets its own line; `requests`
        #: above counts one per call and so reads lower by the redirects. `bytes` is
        #: `num_bytes_downloaded`, the body as it came over the wire (before decompression),
        #: which is what a browser's transfer size measures; headers are not counted.
        self.request_log: list = []
        self.client = client or httpx.Client(
            follow_redirects=self.p["follow_redirects"],
            max_redirects=self.p["max_redirects"],
            timeout=httpx.Timeout(connect=self.p["connect_timeout_seconds"],
                                  read=self.p["read_timeout_seconds"],
                                  write=self.p["read_timeout_seconds"],
                                  pool=self.p["read_timeout_seconds"]),
            headers={"User-Agent": self.p["user_agent"]})
        #: AR-006 Part B. None means no bound, and then nothing below runs: the behaviour of a
        #: run without `--agency-hosts-only` is exactly what it was.
        self.contact_scope = contact_scope
        #: Per thread, the responses of the exchange in flight, so a redirect chain refused at
        #: a hop still logs the hops the server did answer (`_record_responses`).
        self._hops = threading.local()
        if contact_scope is not None:
            # httpx calls request hooks before EVERY request it sends, redirect hops included,
            # and response hooks after every response; an exception in a hook propagates out of
            # `client.get`. That is the one place a followed redirect can be stopped before it
            # leaves this machine without changing how redirects are followed.
            hooks = dict(self.client.event_hooks)
            hooks["request"] = list(hooks.get("request") or []) + [self._scope_request_hook]
            hooks["response"] = list(hooks.get("response") or []) + [self._scope_response_hook]
            self.client.event_hooks = hooks

    # ---------------------------------------------------------------- scope (AR-006)
    def in_scope(self, url_or_host: str) -> bool:
        """Whether this run may contact the URL's host: always without a scope; with one, a
        loopback host or a host on one of the body's sites (`same_site`, RFC 6265 §5.1.3)."""
        if self.contact_scope is None:
            return True
        host = netloc_of(url_or_host)
        if host in set(self.contact_scope.get("loopback") or ()):
            return True
        return any(same_site(host, k) for k in self.contact_scope.get("site_keys") or ())

    def _check_scope(self, url: str) -> None:
        from .errors import OutsideBodyHosts, note_for
        if not self.in_scope(url):
            raise OutsideBodyHosts(f"{url} ({note_for('outside_body_hosts')})")

    def _scope_request_hook(self, request) -> None:
        self._check_scope(str(request.url))

    def _scope_response_hook(self, response) -> None:
        hops = getattr(self._hops, "list", None)
        if hops is not None:
            hops.append(response)

    def _send(self, method: str, url: str, issued: str, t0: float):
        """`client.get`/`client.head`, logging the answered hops of a chain the scope cut."""
        from .errors import OutsideBodyHosts
        self._hops.list = []
        try:
            return (self.client.get if method == "GET" else self.client.head)(url)
        except OutsideBodyHosts:
            elapsed = int((self.clock.now() - t0) * 1000)
            self._record_responses(method, url, self._hops.list, issued, elapsed)
            raise
        finally:
            self._hops.list = None

    # ---------------------------------------------------------------- locks
    def host_lock(self, netloc: str):
        """The one lock for `netloc`: its clock, its robots cache and its in-flight request."""
        with self._locks_guard:
            lock = self._host_locks.get(netloc)
            if lock is None:
                lock = self._host_locks[netloc] = threading.RLock()
            return lock

    # ---------------------------------------------------------------- rate
    def _wait(self, host: str) -> None:
        """Hold `host` to its gap. Called with `host`'s lock held, so the read of the last
        stamp, the sleep and the new stamp are one step for that netloc."""
        gap = max(self._standing_interval(), self._crawl_delay.get(host, 0.0))
        last = self._last.get(host)
        if last is not None:
            delta = self.clock.now() - last
            if delta < gap:
                self.clock.sleep(gap - delta)
        stamp = self.clock.now()
        self._last[host] = stamp
        with self._book:
            self.request_times.setdefault(host, []).append(stamp)
            self.requests[host] += 1

    def _record(self, method: str, url: str, resp, issued_at: str, elapsed_ms: int) -> None:
        """Append one `request_log` line per exchange in `resp` (its redirect hops first).
        Called after the response is in hand; touches nothing a collector or rule reads.

        A response built by hand (a test's stub client) may carry no request and no wire
        count; it is logged against the URL asked for and the length of its body."""
        self._record_responses(method, url, list(getattr(resp, "history", None) or []) + [resp],
                               issued_at, elapsed_ms)

    def _record_responses(self, method: str, url: str, responses: list, issued_at: str,
                          elapsed_ms: int) -> None:
        lines = []
        for r in responses:
            try:
                asked = str(r.request.url)
            except (AttributeError, RuntimeError):   # httpx raises RuntimeError when unset
                asked = url
            parts = urllib.parse.urlsplit(asked)
            got = getattr(r, "num_bytes_downloaded", None)
            if not isinstance(got, int):
                got = len(getattr(r, "content", b"") or b"")
            lines.append({"issued_at": issued_at, "host": parts.netloc,
                          "path": parts.path or "/", "method": method,
                          "status": r.status_code, "bytes": got,
                          "elapsed_ms": elapsed_ms})
        with self._book:
            self.request_log.extend(lines)

    @staticmethod
    def _wall() -> str:
        import datetime as _dt
        return _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="milliseconds")

    def _standing_interval(self) -> float:
        return 1.0 / float(self.p["requests_per_second_per_host"])

    def _pace(self, netloc: str, rp, txt: str) -> dict:
        """Read the host's `Crawl-delay` into this netloc's pace, and return the fields the
        robots log line carries for it (decision 3: the interval used, and its source).

        Over `manners.crawl_delay_max_s` the netloc is set aside for the cycle (decision 2):
        `_gate` refuses every fetch to it but `/robots.txt`, naming the delay and the ceiling,
        and no interval is recorded because none is used. Both schemes of one netloc share
        one clock, so a second robots read on it can only lengthen the interval."""
        delay, ignored = crawl_delay_of(rp, txt, self.p["user_agent"])
        ceiling = float(self.p["crawl_delay_max_s"])
        for bad in ignored:
            _log.warning("%s robots.txt line %d: Crawl-delay %r is not a non-negative number "
                         "of seconds; ignored", netloc, bad["line"], bad["value"])
        standing = self._standing_interval()
        if delay is not None and delay > ceiling:
            self._over_ceiling[netloc] = (
                f"Crawl-delay: {delay:g} s for this client exceeds manners.crawl_delay_max_s "
                f"{ceiling:g} s; host not fetched this cycle")
            interval, source = None, "crawl_delay_over_ceiling"
        else:
            if delay is not None:
                self._crawl_delay[netloc] = max(delay, self._crawl_delay.get(netloc, 0.0))
            interval = max(standing, self._crawl_delay.get(netloc, 0.0))
            source = "crawl_delay" if interval > standing else "standing"
        return {"crawl_delay_s": delay, "crawl_delay_ignored": ignored,
                "crawl_delay_max_s": ceiling, "interval_s": interval,
                "interval_source": source}

    # ---------------------------------------------------------------- robots
    def _robots_for(self, base: str):
        """The parsed rules for `base`, `None` for "no rules: allow all", or `DISALLOW_ALL`.

        **Keyed on the STATUS before the body is read** (`cc_tasks/2026-09-18_manners_status_
        and_b5_control.md` decision 1). This parsed the body whatever the status, so a 5xx with
        an empty body — and any exception on the read, which was swallowed — meant allow-all:
        the opposite of RFC 9309 §2.3.1.4, which the fetcher claims to follow. The table is
        `robots_access`, at the top of this module, with the RFC's clauses beside it.

        One read per netloc per fetcher, cached for the cycle (a cycle is one pass, so the
        §2.3.1.4 allowance to treat a LONG-standing 5xx as unavailable never applies), and one
        line on `robots_log` per read, which is what the cycle's manners gate replays.
        """
        with self.host_lock(urllib.parse.urlsplit(base).netloc):
            return self._robots_for_locked(base)

    def _robots_for_locked(self, base: str):
        """`_robots_for`, with the netloc's lock held: the cache test and the read are one
        step, so two workers asking at once read `robots.txt` once."""
        if base in self._robots:
            return self._robots[base]
        from protego import Protego
        from .errors import classify_exception
        url = urllib.parse.urljoin(base, "/robots.txt")
        status, final_url, error_class, r = None, None, None, None
        try:
            r = self.raw_get(url)
            status, final_url = r["status"], r["final_url"]
        except Exception as exc:                  # the read failed; classified, never guessed
            error_class = classify_exception(exc)
        robots_status, decision, clause = robots_access(status, error_class=error_class)
        txt = ""
        if decision == "rules":
            txt = r["body"].decode("utf-8", "replace") if r["body"] else ""
            self._robots[base] = Protego.parse(txt) if txt.strip() else None
        elif decision == "disallow_all":
            self._robots[base] = DISALLOW_ALL
        else:
            self._robots[base] = None
        netloc = urllib.parse.urlsplit(base).netloc
        line = {
            "netloc": netloc, "url": url, "status": status,
            "final_url": final_url, "error_class": error_class,
            "robots_status": robots_status, "decision": decision, "rfc9309": clause,
            "read_at": self.clock.now(), **self._pace(netloc, self._robots[base], txt)}
        with self._book:
            self.robots_log.append(line)
        return self._robots[base]

    def robots_status(self, url: str) -> str | None:
        """`successful`, `unavailable` or `unreachable` for this URL's netloc, or `None` when
        its robots.txt has not been read by this fetcher."""
        netloc = urllib.parse.urlsplit(url).netloc
        with self._book:
            log = list(self.robots_log)
        return next((r["robots_status"] for r in reversed(log)
                     if r["netloc"] == netloc), None)

    def ensure_robots(self, url: str) -> None:
        """Read and parse this netloc's `robots.txt` BEFORE anything else is asked of it.

        `cc_tasks/2026-09-09_closeout_and_manners.md` decision 1, and it is strictly stronger
        than `allowed()`. `always_fetch_paths` short-circuits `allowed()` to True without ever
        consulting robots, which is right for the permission question (a `robots.txt` that
        disallows `/robots.txt` cannot thereby hide it from a measurement OF robots.txt) and
        wrong for the manners question. Cycle 3 issued `GET https://samhsa.gov/sitemap.xml`,
        a carve-out path on a netloc nothing had read robots for, and `allowed()` would have
        waved it through.

        The bootstrap is the one exemption and it is structural: fetching `/robots.txt` cannot
        require having fetched `/robots.txt`.
        """
        parts = urllib.parse.urlsplit(url)
        if (parts.path or "/") == "/robots.txt":
            return
        self._robots_for(f"{parts.scheme}://{parts.netloc}")

    def _gate(self, url: str) -> None:
        """Robots-first, then obey. Raises `RobotsDisallowed` rather than returning, so a
        collector that never checked cannot mistake a refusal for a response.

        The message names an UNREACHABLE robots.txt and its clause when that is the reason,
        because the class (`robots_disallowed`) is the same either way and a collector that
        records `f"{type(exc).__name__}: {exc}"` then carries the reason on the Observation.
        """
        from .errors import RobotsDisallowed
        # AR-006 Part B: before the robots read, so a host outside the scope does not get
        # even its robots.txt asked for.
        self._check_scope(url)
        self.ensure_robots(url)
        # Decision 2 of `cc_tasks/2026-10-11_manners_honours_crawl_delay.md`. Before
        # `allowed()` and over the carve-out, like an unreachable robots.txt: the ceiling is
        # about the host, not a rule in its file. Raised here and not answered by `allowed()`,
        # because `allowed()` is the permission question and the host permitted it; what the
        # host asked for is a pace this cycle will not keep. The class is `robots_disallowed`
        # (BLIND, not requested), the same refusal the unreachable case raises, and the reason
        # rides on the message a collector records.
        parts = urllib.parse.urlsplit(url)
        if (parts.path or "/") != "/robots.txt":
            with self.host_lock(parts.netloc):
                reason = self._over_ceiling.get(parts.netloc)
            if reason:
                raise RobotsDisallowed(f"{url} ({reason})")
        if not self.allowed(url):
            if self._robots_unreachable(url):
                raise RobotsDisallowed(
                    f"{url} (robots_status: unreachable; RFC 9309 §2.3.1.4 complete "
                    f"disallow)")
            raise RobotsDisallowed(url)

    def _robots_unreachable(self, url: str) -> bool:
        parts = urllib.parse.urlsplit(url)
        with self.host_lock(parts.netloc):
            return self._robots.get(f"{parts.scheme}://{parts.netloc}") is DISALLOW_ALL

    def allowed(self, url: str) -> bool:
        parts = urllib.parse.urlsplit(url)
        path = parts.path or "/"
        # The bootstrap, and A4's own measurement: fetching `/robots.txt` never needs
        # permission from `/robots.txt`, reachable or not.
        if path == "/robots.txt":
            return True
        rp = self._robots_for(f"{parts.scheme}://{parts.netloc}")
        # RFC 9309 §2.3.1.4: "the crawler MUST assume complete disallow". Checked BEFORE the
        # measurement carve-out, because the carve-out answers "may a robots.txt RULE hide the
        # object of measurement" (no), and an unreachable robots.txt has no rules — what it
        # says is that the server is failing, and the instruction is to stop asking it things.
        if rp is DISALLOW_ALL:
            return False
        if any(path.startswith(p) for p in self.p["always_fetch_paths"]):
            return True
        if rp is None:
            return True
        return bool(rp.can_fetch(url, self.p["user_agent"]))

    # ---------------------------------------------------------------- fetch
    def raw_get(self, url: str) -> dict:
        """One GET, rate-limited, with backoff. Returns a dict; raises nothing for HTTP
        status. `body` is the WHOLE body — `max_body_bytes` is null by default and a cap must
        be set explicitly to exist (§2.3).

        **Robots-first is enforced here and not in the collectors** (DD-062). It was the
        collectors' job and three of them never did it: `sitemap.fetch`, `dcat.fetch_catalog`
        and `lighthouse.fetch` issued GETs with no robots read at all. An obligation every
        caller must remember is an obligation some caller will forget, and the one that forgot
        reached federal hosts.
        """
        host = urllib.parse.urlsplit(url).netloc
        # The netloc's lock, from the robots gate to the last retry: a 429's backoff is the
        # host asking EVERY worker to slow down, not only the one it answered.
        with self.host_lock(host):
            self._gate(url)
            attempts = 0
            while True:
                self._wait(host)
                issued = self._wall()
                t0 = self.clock.now()
                resp = self._send("GET", url, issued, t0)
                elapsed = int((self.clock.now() - t0) * 1000)
                self._record("GET", url, resp, issued, elapsed)
                if (resp.status_code in self.p["backoff_on_status"]
                        and attempts < self.p["max_retries"]):
                    self.clock.sleep(float(self.p["backoff_base_seconds"]) ** (attempts + 1))
                    attempts += 1
                    continue
                body = resp.content
                cap = self.p.get("max_body_bytes")
                if cap is not None:
                    body = body[:int(cap)]
                return {"status": resp.status_code, "headers": dict(resp.headers),
                        "body": body, "elapsed_ms": elapsed, "final_url": str(resp.url)}


    def raw_head(self, url: str) -> dict:
        """One HEAD, same manners. A1-v2 and A3-v2 need the per-link `Content-Type` their
        specs say to read ("for each, HEAD and read Content-Type and file extension"); v1
        classified on the href suffix alone, so an extensionless endpoint serving `text/csv`
        was invisible to it.

        A host that answers 405/501 is retried once as a GET, because refusing HEAD is a
        server quirk and reading it as "this link has no content type" would score the quirk
        as a property of the product.

        Robots-first applies here too (DD-062); see `raw_get`.
        """
        host = urllib.parse.urlsplit(url).netloc
        with self.host_lock(host):
            self._gate(url)
            self._wait(host)
            issued = self._wall()
            t0 = self.clock.now()
            resp = self._send("HEAD", url, issued, t0)
            elapsed = int((self.clock.now() - t0) * 1000)
            self._record("HEAD", url, resp, issued, elapsed)
            if resp.status_code in self.params.get("link_probe", {}).get(
                    "fallback_get_on_status", []):
                got = self.raw_get(url)
                return {**got, "method": "GET", "head_refused_status": resp.status_code}
            return {"status": resp.status_code, "headers": dict(resp.headers), "body": b"",
                    "elapsed_ms": elapsed, "final_url": str(resp.url), "method": "HEAD"}


#: The two spellings of the one same-host policy. `probes.same_host_only` is the key; the
#: `link_probe` one is where it used to live and is kept readable because the 2026-09-07 and
#: 2026-09-07b cycles were measured under it and their params sets are recovered from git by
#: hash for the re-derivation gate.
_SAME_HOST_KEYS = (("probes", "same_host_only"), ("link_probe", "same_host_only"))


#: One leading `www.` and nothing else. Stripping every leading label would make
#: `nces.ed.gov` into `ed.gov`, which is the merge DD-063 exists to undo.
_WWW = "www."


def netloc_of(url_or_host: str) -> str:
    """The bare, lowercased host of a URL or a host string: no scheme, no port, no userinfo."""
    host = url_or_host or ""
    if "//" in host:
        host = urllib.parse.urlsplit(host).netloc
    return host.split("@")[-1].rsplit(":", 1)[0].strip("[]").lower()


def site_key(url_or_host: str) -> str:
    """The SITE KEY of a roster host: the host with one leading `www.` stripped.

    **DD-063, superseding DD-062's registrable-domain definition.** The Public Suffix List
    answers a different question from the one this harness asks. It gave `usda.gov` for
    `www.ers.usda.gov`, `ed.gov` for `nces.ed.gov` and `ojp.gov` for `bjs.ojp.gov`, so the
    frame's 22 netlocs collapsed to 17 sites, three separately recognized statistical agencies
    became one contact unit, and every netloc under a department domain came into scope. The
    registrable domain is the right unit for cookie scope and the wrong one for "which host is
    this agency".

    The roster host IS the unit. Stripping one `www.` is the whole of the normalisation,
    because `www.samhsa.gov` and `samhsa.gov` are the same site by anyone's reading and that
    single pair is the entire real-world case cycle 3 produced.
    """
    host = netloc_of(url_or_host)
    return host[len(_WWW):] if host.startswith(_WWW) else host


def same_site(url_or_host: str, key_or_surface: str) -> bool:
    """Whether a netloc belongs to the site identified by `key_or_surface`.

    **Prior art: RFC 6265 §5.1.3 domain-matching**, adopted rather than invented. A string
    domain-matches a domain string if they are identical, or if the string is a suffix of it
    and the character immediately before the match is a dot. That is exactly the test a cookie
    uses to decide whether it may be sent to a host, and exactly the question here: does this
    netloc belong to the site we are measuring.

    `key_or_surface` may be a bare key or a full surface URL; both are reduced through
    `site_key`, so a caller cannot get the asymmetry wrong by passing the wrong one.
    """
    key = site_key(key_or_surface)
    host = netloc_of(url_or_host)
    if not key or not host:
        return False
    return host == key or host.endswith("." + key)


def same_host_only(params: dict) -> bool:
    """Whether a collector may dereference a URL it discovered on a surface but off its host.

    **One policy, read in one place.** `cc_tasks/2026-09-08_scan_harness_v4.md` §1.3: the
    switch was enforced in `collectors/links.probe` and nowhere else, so
    `collectors/v2clauses.follow_latest_pointer` dereferenced `public.govdelivery.com` from a
    Census surface (`cc_tasks/2026-09-07_scan_run_2_RESULT.md` §6.1). A policy enforced in one
    of the two places it applies is not a policy; it is a comment.

    Two keys that could hold different values would be two policies again, so a disagreement is
    a hard error rather than a precedence rule. A precedence rule makes the stale key
    unreadable in exactly the way that hides the defect: the reader sees `true` and the code
    obeys `false`.
    """
    seen = {}
    for section, key in _SAME_HOST_KEYS:
        block = params.get(section) or {}
        if key in block:
            seen[f"{section}.{key}"] = bool(block[key])
    if len(set(seen.values())) > 1:
        raise ValueError(
            f"the same-host policy is declared twice and the two disagree: {seen}. There is "
            f"ONE policy (params.probes.same_host_only); `link_probe.same_host_only` is the "
            f"superseded spelling kept readable for the cycles measured under it, and it may "
            f"not diverge from it.")
    #: Default TRUE, not false. The absent-key case is a params set that predates the policy,
    #: and every such set carried `link_probe.same_host_only: true`; defaulting to false would
    #: make a missing key mean "probe the whole internet", which is the wrong direction for a
    #: default that governs what this scanner asks of hosts it does not measure.
    return next(iter(seen.values()), True)


def on_roster_host(url: str, surface_url: str, params: dict,
                   admitted: frozenset = frozenset()) -> bool:
    """True when `url` may be dereferenced while measuring the surface at `surface_url`.

    The single gate every collector that follows a discovered link goes through. A surface's
    own host is the subject of the measurement; anything else is somebody else's server, and
    A1, A3 and A8 all ask what the PRODUCT offers rather than what it links to.

    A surface URL with no host (the empty string a caller may pass when there is nothing to
    compare against) leaves the policy unenforceable, and the answer is True: refusing every
    URL because the caller gave us nothing to compare against would silently stop collecting.

    **`admitted`** is the set of hosts a body DECLARED for the leg being collected
    (`declarations.admitted_hosts`, DN-012 d3): its `api_base` host for A1/A2/A3/A9, its
    `inventory_urls` hosts for D4 and the legs that read it. The caller computes it for one
    body and one leg, so a declared host is reachable from that leg of that body and from
    nothing else. It is following the indicator to where it points, not a sweep (operator scope
    ruling 2026-09-08). Exact netloc match: a declaration names a host, never a domain.
    """
    if admitted and netloc_of(url) in {netloc_of(h) for h in admitted}:
        return True
    if not same_host_only(params):
        return True
    if not netloc_of(surface_url):
        return True
    # ONE test, shared with the declaration bound (DD-063 decision 2). This used to be netloc
    # equality while `sitemap.fetch` used a different comparison for declared URLs, which is
    # two contact policies wearing one name: a sibling netloc was off-limits to a link and
    # reachable through a `Sitemap:` line.
    return same_site(url, surface_url)


# `error_class_for(status)` lived here and knew only 4xx/5xx, so it could not tell a 404 (the
# measurement) from a 403 (the host declining this client). It is superseded by
# `scan.errors.classify_status(status, params)`, which reads the refusal statuses from params
# rather than from a constant — see `cc_tasks/2026-09-07_scan_harness_v3.md` §1.2.


def repo_root() -> Path:
    return Path(__file__).resolve().parents[3]
