#!/usr/bin/env python3
"""Build the generated half of the Friday demo folder from the record: slides and handout.

`cc_tasks/2026-12-10_AR-005_friday_demo_pack_traffic_summary_census_run_and_the_demo_folder.md`
Part C items 3 to 5. Writes, into `demo/2026-12-11/` (or `--out`):

* `SLIDES.pptx`, four slides (AR-006 added slide 3 and the two figures). Slide 1 is the USAFacts grid with the counts the DN-020 builder
  reads (`readiness_rollup_build.rung_rows` over the cycle of record: checks per level, agencies
  of sixteen passing all of them). Slide 2 is the traffic comparison: one homepage visit against
  the dry run, from the two `.traffic.json` files `scripts/traffic_summary.py` wrote. Slide 3 is
  one line.
* `HANDOUT.md` and `HANDOUT.pdf` (rendered from the Markdown by this script, the repo's rule for
  a reader-facing document), two pages at most: the three questions of `QUESTIONS.md` with
  answers read from the record, the comparison table, the band line and the FCSM 26-01 line.
* copies of the DN-020 one-page, the explainer and figure 3.

No number on either is typed by hand. The build refuses a page that carries a check code, a rule
or task id, a hash, an em dash, the word AI, or "scan"/"probe" (`plain_hits`; the operator's
vocabulary ruling of 2026-10-16 and the task's Part C reader rule).

**Which three fixes.** The second question asks for Census's top three. The answer mirrors what
the MCP server gives Claude Desktop (`get_prescriptions(body="CENSUS")`, ranked by how many
agencies fail the check now, over Census's latest measurement), one fix per check: the action
the public instrument names as that check's fix line where the check has one
(`assessment/instrument/RULE-*.yaml` `fix_line_check`), otherwise the first-ranked action on it.

    /opt/anaconda3/bin/python3 scripts/friday_demo_build.py
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "mcp"))
sys.path.insert(0, str(REPO / "assessment" / "harness"))

import yaml  # noqa: E402

OUT = REPO / "demo" / "2026-12-11"
INSTRUMENT = REPO / "assessment" / "instrument"
MANIFEST = REPO / "corpus" / "manifest.json"
#: The run the slides and the handout quote: the second run of 2026-12-10, on Census hosts only
#: (AR-006 Part C; the first, AR-005 Part B, reached three other hosts and stays on the log).
RUN_TRAFFIC = REPO / "state" / "spot_census_2026-12-10b.traffic.json"
#: The body the questions are about, and the check the first question names, by its plain name
#: as the record gives it (`rf_name_brief`), so no code is typed here.
BODY = "CENSUS"
BODY_PLAIN = "Census"
Q1_CHECK = "The data page is in the site's list of pages"
COPIES = [REPO / "reports" / "dn020" / "ICSP_SI_Readiness_One_Page.pdf",
          REPO / "reports" / "dn020" / "SI_Readiness_Working_Group_Explainer.pdf",
          REPO / "reports" / "figures" / "dn020" / "3.png"]

QUESTIONS = [
    "Using the ai-readiness-kg tools: in plain language, what does the check 'the data page is in "
    "the site's list of pages' test, why does it matter, and what does passing look like? Five "
    "sentences at most.",
    "Using the ai-readiness-kg tools: what are the top three things Census should fix first? For "
    "each, the fix in one sentence, the rough effort, and the source it rests on.",
    "Now explain the first one to an agency head in two sentences.",
]

BAND_LINE = "Effort and cost are rough relative bands. They are not a schedule or a budget."
DISCLOSURE = ("How this was made. This handout and the slides were produced by a program from the "
              "project's framework record and the run of 10 December 2026; every count on them is "
              "read from that record, not typed by hand. The wording was drafted with Anthropic's "
              "Claude Opus 5.5, through Claude Code under a commercial subscription, on 10 December "
              "2026, and is the project's own. This note follows FCSM 26-01 on disclosing the use "
              "of generative SI.")

#: Slide styling (Part C item 3): Calibri, white ground, black or grey text, orange for accent.
FONT = "Calibri"
BLACK, GREY, LIGHT_GREY = (0x1A, 0x1A, 0x1A), (0x59, 0x59, 0x59), (0xD9, 0xD9, 0xD9)
ORANGE = (0xE8, 0x77, 0x22)
WHITE = (0xFF, 0xFF, 0xFF)

TRACKS = ["access", "context", "evaluation"]


# ------------------------------------------------------------------------------ plain text

_PLAIN_RULES = [
    ("check code", re.compile(r"\b[A-G][0-9]{1,2}\b")),
    ("rule id", re.compile(r"\bRULE-|\brule_id\b")),
    ("task or decision id", re.compile(r"\b(?:DN|DD|AD|AR|PL)-[0-9]{2,3}\b|cc_tasks")),
    ("record id", re.compile(r"\b(?:usaf|spec|act|ind|con|crit):[\w:.-]+")),
    ("hash", re.compile(r"\b[0-9a-f]{8,}\b")),
    ("em dash", re.compile("—")),
    ("AI", re.compile(r"\bAI\b")),
    ("scan or probe", re.compile(r"\b(?:scan|scans|scanned|scanning|probe|probes|probed)\b",
                                 re.IGNORECASE)),
    ("backtick", re.compile(r"`")),
]


def plain_hits(text: str) -> list[str]:
    """What a reader with no technical background must not meet in a demo file."""
    hits = []
    for name, pat in _PLAIN_RULES:
        hits += [f"{name}: {m.group(0)!r}" for m in pat.finditer(text)]
    if re.search(r"\bSI\b", text) and "SI (superintelligence)" not in text:
        hits.append("SI used without 'SI (superintelligence)' on first use")
    return hits


def si(text: str) -> str:
    return re.sub(r"\bAI\b", "SI", text)


def plain(text: str) -> str:
    """A record string made fit for the page: SI for AI, no code spans, no em dashes."""
    t = si(str(text)).replace("`", "").replace("—", ",").replace("–", "-")
    return re.sub(r"\s+", " ", t).strip()


def word(n: int) -> str:
    import dn020_documents_build as N
    return N.word(n)


# ------------------------------------------------------------------------------ record reads

def grid_cells() -> dict:
    """{(track, level): {checks, passing}} and the basics, exactly as the DN-020 builder reads
    them (`rung_rows` over the cycle of record's grid)."""
    import diagnostic_package as D
    import instrument as I
    import readiness_rollup_build as R
    g = D.load_framework()
    grid = I.load_grid(I.load_config())
    cells, basics = {}, []
    for r in R.rung_rows(g, grid):
        parts = r["rung"].split(":")
        if parts[1] == "pre":
            basics.append({"name": r["label"].split(",", 1)[-1].strip(),
                           "checks": r["check_count"], "passing": r["passing_n"]})
        else:
            cells[(parts[1], int(parts[2]))] = {"checks": r["check_count"],
                                                "passing": r["passing_n"]}
    # The grid's own sentence saying what was measured and when (`scripts/summary_grid.py`).
    measured = next((s.strip() for s in re.split(r"(?<=\.)\s+", grid.get("footnote") or "")
                     if s.strip().startswith("Measured")), None)
    if measured is None:
        raise SystemExit("FATAL: the grid's footnote no longer says when it was measured")
    return {"cells": cells, "basics": basics, "cycle": grid["cycle"],
            "agencies": len(grid["rows"]), "measured": measured}


def specs_by_leg() -> dict:
    g = json.loads((REPO / "framework" / "ai_readiness_framework.json").read_text())
    return {n["properties"]["leg"]: n["properties"] for n in g["nodes"]
            if n["labels"] == ["MeasurementSpec"] and n["properties"].get("leg")}


def fix_line_actions() -> dict:
    """leg -> (action id, fix line) from the public instrument's entries."""
    out = {}
    for p in sorted(INSTRUMENT.glob("RULE-*.yaml")):
        e = yaml.safe_load(p.read_text(encoding="utf-8"))
        flc = e.get("fix_line_check") or {}
        leg = re.match(r"RULE-(.+)-v\d+\.yaml$", p.name).group(1)
        if flc.get("action"):
            out[leg] = (flc["action"], flc.get("new_fix_line") or flc.get("fix_line"))
    return out


def doc_titles(technique_source: list) -> list[str]:
    entries = json.loads(MANIFEST.read_text(encoding="utf-8"))["entries"]
    titles = []
    for t in technique_source or []:
        m = re.search(r"\(doc_id `([^`]+)`\)", t)
        if not m:
            continue
        e = entries.get(m.group(1))
        if e is None:
            raise SystemExit(f"FATAL: technique source cites {m.group(1)!r}, not in the manifest")
        title = plain(e["identity"]["title"])
        if title not in titles:
            titles.append(title)
    return titles


def q1_answer(specs: dict) -> list[str]:
    leg = next((l for l, p in specs.items() if p.get("rf_name_brief") == Q1_CHECK), None)
    if leg is None:
        raise SystemExit(f"FATAL: no check in the record is named {Q1_CHECK!r}")
    p = specs[leg]
    return [plain(p["rf_question"]), plain(p["rf_what_client_does"]),
            plain(p["rf_why_short"]), plain(p["rf_pass"])]


def q2_fixes(specs: dict, n: int = 3) -> dict:
    """Census's top `n` fixes, one per check, in the MCP server's order."""
    import airkg_tools as T
    tools = T.Tools(graph=None)
    pres = tools.get_prescriptions(body=BODY)
    if "error" in pres:
        raise SystemExit(f"FATAL: get_prescriptions: {pres['error']}")
    named = fix_line_actions()
    rec = json.loads((REPO / "framework" / "ai_readiness_framework.json").read_text())
    indicators = {n["properties"]["code"]: n["properties"] for n in rec["nodes"]
                  if "AssessmentIndicator" in n["labels"] and n["properties"].get("code")}
    by_id = {a["id"]: a for a in pres["actions"]}
    fixes, seen = [], set()
    for a in pres["actions"]:
        if a["leg"] in seen:
            continue
        seen.add(a["leg"])
        chosen, line = a, None
        if a["leg"] in named and named[a["leg"]][0] in by_id:
            chosen, line = by_id[named[a["leg"]][0]], named[a["leg"]][1]
        sp = specs.get(a["leg"], {})
        ind = indicators.get(a["leg"], {})
        # A check outside the public sixteen carries no `rf_*` reader fields; its name is the
        # indicator's `plain_name`, and its "why" the construct the action serves, both from the
        # record (`value.constructs_served` is what `get_prescriptions` itself returns).
        served = chosen["value"].get("constructs_served") or []
        why = (sp.get("rf_why_short") or sp.get("rf_why_it_matters")
               or (f"It serves one part of the framework: {served[0]}." if served else ""))
        fixes.append({
            "check": plain(sp.get("rf_name_brief") or sp.get("rf_plain_name")
                           or ind.get("plain_name") or chosen["title"]),
            "fix": plain(line or chosen["title"]).rstrip(".") + ".",
            "effort": chosen["effort"], "cost": chosen["cost"],
            "sources": doc_titles(chosen["technique_source"]),
            "why": plain(why),
            "agencies_failing": chosen["value"]["bodies_failing_now"],
            "agencies": chosen["value"]["bodies_on_the_cycle_of_record"]})
        if len(fixes) == n:
            break
    if len(fixes) < n:
        raise SystemExit(f"FATAL: {BODY} has {len(fixes)} failing checks with a fix, wanted {n}")
    return {"fixes": fixes, "measured_from": pres["failing_legs_from"]}


def traffic(baseline: Path, run: Path) -> tuple:
    for p in (baseline, run):
        if not p.exists():
            raise SystemExit(f"FATAL: {p} is missing; run scripts/traffic_summary.py first")
    return (json.loads(baseline.read_text(encoding="utf-8")),
            json.loads(run.read_text(encoding="utf-8")))


# ------------------------------------------------------------------------------ handout

def _decap(s: str) -> str:
    """Lower the first letter to continue a sentence, unless it starts an acronym (OMB)."""
    return s[0].lower() + s[1:] if len(s) > 1 and s[1].islower() else s


def _effort_words(f: dict) -> str:
    cost = ("no added cost" if f["cost"] == "none"
            else f"a cost of {str(f['cost']).replace('_', ' ')}")
    return f"rough effort: {f['effort']}, {cost}"


def handout_markdown(q1: list, q2: dict, base: dict, run: dict) -> str:
    import traffic_summary as TS
    first = q2["fixes"][0]
    L = ["# The readiness diagnostic: three questions, answered from the record", "",
         "The readiness diagnostic asks whether a program, such as an SI (superintelligence) "
         "assistant, can find, read and use an agency's data. Each check looks at one thing a "
         "website does or does not do.", ""]
    L += [f"## 1. {QUESTIONS[0]}", ""] + [" ".join(q1), ""]
    L += [f"## 2. {QUESTIONS[1]}", ""]
    for i, f in enumerate(q2["fixes"], 1):
        head = "" if f["check"].rstrip(".") == f["fix"].rstrip(".") else f"**{f['check']}.** "
        L.append(f"{i}. {head}{f['fix']} ({_effort_words(f)}.) "
                 f"Source: {'; '.join(f['sources']) or 'the project record'}.")
    L += ["", f"## 3. {QUESTIONS[2]}", "",
          f"{first['fix'].rstrip('.')}, which takes {first['effort']} of work by a rough "
          f"reckoning. {word(first['agencies_failing']).capitalize()} of the "
          f"{word(first['agencies'])} statistical agencies miss this today, and "
          f"{_decap(first['why'])}", ""]
    L += ["## What one run costs a website", "", TS.compare(base, run).rstrip(), "",
          "The diagnostic waits at least one second between requests to the same site, on "
          "purpose.", "", BAND_LINE, "", DISCLOSURE, ""]
    return "\n".join(L)


def render_pdf(md: Path, pdf: Path) -> None:
    header = ("#set text(hyphenate: false, font: (\"Calibri\", \"Carlito\", \"Liberation Sans\"))\n"
              "#set par(justify: false, leading: 0.6em, spacing: 0.7em)")
    cmd = ["pandoc", str(md), "--from=markdown+pipe_tables-smart", "--pdf-engine=typst",
           "--variable", "papersize=us-letter", "--variable", "fontsize=10.5pt",
           "--variable", "margin-x=1.8cm", "--variable", "margin-y=1.5cm",
           "--variable", f"header-includes={header}", "-o", str(pdf)]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=REPO)
    if r.returncode:
        raise SystemExit(f"FATAL: pandoc/typst failed for {md.name}:\n{r.stderr[-1500:]}")


def pdf_text_and_pages(pdf: Path) -> tuple:
    from pypdf import PdfReader
    rd = PdfReader(str(pdf))
    return "\n".join(p.extract_text() or "" for p in rd.pages), len(rd.pages)


# ------------------------------------------------------------------------------ figures
#
# AR-006 Part C item 4 (`cc_tasks/2026-12-10_AR-006_the_demo_run_stays_on_census_hosts_and_the_
# demo_pack_reaches_main.md`): two figures drawn by code as SVG, with PNG copies, white ground,
# black and grey, orange for accent, no logos, no em dashes, no "AI". The PNG is what the slides
# carry: python-pptx 1.0.2 inserts raster pictures only, and an SVG part would need a hand-built
# `asvg:svgBlip` extension with a PNG fallback anyway.

#: The SVG-to-PNG converter (librsvg). Found on PATH; a missing one is a refusal, never a
#: figure silently left out.
RSVG = "rsvg-convert"
#: PNG scale over the SVG's own size, so the slide picture stays sharp on a projector.
PNG_ZOOM = 2
SVG_FONT = "Calibri, Carlito, Arial, sans-serif"
HEX_BLACK, HEX_GREY, HEX_RULE, HEX_ORANGE = "#1A1A1A", "#595959", "#BFBFBF", "#E87722"


def _esc(s: str) -> str:
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;"))


def _svg_text(x, y, s, *, size=16, color=HEX_BLACK, bold=False, anchor="start") -> str:
    weight = ' font-weight="bold"' if bold else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{SVG_FONT}" font-size="{size}" '
            f'fill="{color}" text-anchor="{anchor}"{weight}>{_esc(s)}</text>')


def _rate_words(rate: float) -> str:
    return f"about {round(rate)}" if rate >= 10 else f"about {rate:.1f}"


def _totals_words(t: dict) -> str:
    n, mb, s = t["requests_total"], t["bytes_total"] / 1e6, t["elapsed_seconds"]
    secs = f"{s:.0f}" if s >= 10 else f"{s:g}"
    return (f"{n} requests, {mb:.2f} megabytes, {secs} seconds: "
            f"{_rate_words(n / s)} requests per second")


def run_request_seconds(run: dict) -> list[float]:
    """Seconds from the run's first request to each request, from the run's own request log
    (the payload `run["source"]` names). Every mark on the lower axis is one of these."""
    import datetime as dt
    src = REPO / run["source"]
    log = json.loads(src.read_text(encoding="utf-8")).get("request_log")
    if not log:
        raise SystemExit(f"FATAL: {run['source']} carries no request_log; the figure would "
                         f"have nothing to draw")
    t = sorted(dt.datetime.fromisoformat(r["issued_at"]).timestamp() for r in log)
    if len(t) != run["requests_total"]:
        raise SystemExit(f"FATAL: {len(t)} request-log lines against requests_total "
                         f"{run['requests_total']} in {run['source']}")
    return [x - t[0] for x in t]


def traffic_svg(base: dict, run: dict, seconds: list[float]) -> str:
    """Two time axes of one length in seconds, one above the other, as long as the run.

    Top: the homepage's requests, one mark each, all inside its first `elapsed_seconds`. The
    baseline records no time per request, so the marks are stacked inside that window and not
    placed at times nobody measured: what the figure asserts is only that all of them fall
    inside it, which the measurement says. Bottom: one mark per request of the run at its real
    time, stacked where two land in the same column. One scale for both."""
    W, X0, L = 1200, 60, 1080
    span = max(seconds[-1], run["elapsed_seconds"], base["elapsed_seconds"])
    T = 60 * (int(span // 60) + 1)                     # the axis ends on a whole minute
    px = L / T
    mark_h, gap = 2.2, 0.35
    yT, yB = 330, 540
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="610" '
           f'viewBox="0 0 {W} 610">', f'<rect width="{W}" height="610" fill="#FFFFFF"/>']

    def axis(y):
        out.append(f'<line x1="{X0}" y1="{y}" x2="{X0 + L}" y2="{y}" stroke="{HEX_GREY}" '
                   f'stroke-width="1.5"/>')
        for m in range(0, T + 1, 60):
            x = X0 + m * px
            out.append(f'<line x1="{x:.1f}" y1="{y}" x2="{x:.1f}" y2="{y + 6}" '
                       f'stroke="{HEX_GREY}" stroke-width="1"/>')
            out.append(_svg_text(x, y + 22, f"{m // 60} min", size=13, color=HEX_GREY,
                                 anchor="middle"))

    # Top: the homepage, a pile at the left edge.
    w_top = max(base["elapsed_seconds"] * px, 2.0)
    for i in range(base["requests_total"]):
        y = yT - (i + 1) * (mark_h + gap)
        out.append(f'<rect x="{X0:.1f}" y="{y:.2f}" width="{w_top:.2f}" height="{mark_h}" '
                   f'fill="{HEX_ORANGE}"/>')
    out.append(_svg_text(X0 + 40, 60, base["label"], size=22, bold=True))
    out.append(_svg_text(X0 + 40, 88, f"Every request inside the first "
                                      f"{base['elapsed_seconds']:g} seconds, piled at the left "
                                      f"edge.", size=15, color=HEX_GREY))
    axis(yT)
    out.append(_svg_text(X0, yT + 50, _totals_words(base), size=17))

    # Bottom: the run, one mark per request at its own time.
    out.append(_svg_text(X0, yB - 80, "One run of the readiness diagnostic", size=22, bold=True))
    out.append(_svg_text(X0, yB - 54, "Every request at the moment it was sent, from the "
                                      "run's own log.", size=15, color=HEX_GREY))
    stacks: dict = {}
    for s in seconds:
        col = int(s * px / 2)                       # two-pixel columns
        k = stacks.get(col, 0)
        stacks[col] = k + 1
        y = yB - (k + 1) * (mark_h + gap)
        out.append(f'<rect x="{X0 + col * 2:.1f}" y="{y:.2f}" width="1.6" height="{mark_h}" '
                   f'fill="{HEX_BLACK}"/>')
    axis(yB)
    out.append(_svg_text(X0, yB + 50, _totals_words(run), size=17))
    out.append("</svg>")
    return "\n".join(out) + "\n"


#: Decision support figure (Part C item 4): who asks, what they ask, how long the answer is.
PERSONAS = [("Executive", "Where does my agency stand?", "One paragraph", 34),
            ("Manager", "What should we fix first?", "One page", 62),
            ("Developer", "What exactly does this check test?", "The full detail", 96)]


def decision_support_svg() -> str:
    W, H = 1200, 600
    bx, by, bw, bh = 880, 40, 280, 520
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
           f'viewBox="0 0 {W} {H}">', f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>',
           "<defs>",
           f'<marker id="ho" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" '
           f'markerHeight="9" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{HEX_ORANGE}"/>'
           f"</marker>",
           f'<marker id="hg" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" '
           f'markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{HEX_GREY}"/>'
           f"</marker>", "</defs>",
           f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="#FFFFFF" '
           f'stroke="{HEX_BLACK}" stroke-width="2.5"/>',
           _svg_text(bx + bw / 2, by + bh / 2 - 6, "The framework", size=24, bold=True,
                     anchor="middle"),
           _svg_text(bx + bw / 2, by + bh / 2 + 24, "and the evidence", size=24, bold=True,
                     anchor="middle")]
    for i, (who, ask, page, ph) in enumerate(PERSONAS):
        cy = 100 + i * 180
        hx = 90
        # A plain figure: head, body, arms, legs.
        out += [f'<circle cx="{hx}" cy="{cy - 38}" r="15" fill="none" stroke="{HEX_BLACK}" '
                f'stroke-width="2.5"/>',
                f'<line x1="{hx}" y1="{cy - 23}" x2="{hx}" y2="{cy + 15}" stroke="{HEX_BLACK}" '
                f'stroke-width="2.5"/>',
                f'<line x1="{hx - 20}" y1="{cy - 8}" x2="{hx + 20}" y2="{cy - 8}" '
                f'stroke="{HEX_BLACK}" stroke-width="2.5"/>',
                f'<line x1="{hx}" y1="{cy + 15}" x2="{hx - 14}" y2="{cy + 42}" '
                f'stroke="{HEX_BLACK}" stroke-width="2.5"/>',
                f'<line x1="{hx}" y1="{cy + 15}" x2="{hx + 14}" y2="{cy + 42}" '
                f'stroke="{HEX_BLACK}" stroke-width="2.5"/>',
                _svg_text(hx, cy + 66, who, size=18, bold=True, anchor="middle")]
        # The question: grey, straight from the person to the box, its words above it.
        out += [_svg_text(160, cy - 26, f"“{ask}”", size=18, color=HEX_GREY),
                f'<line x1="150" y1="{cy - 14}" x2="{bx - 6}" y2="{cy - 14}" '
                f'stroke="{HEX_GREY}" stroke-width="1.5" marker-end="url(#hg)"/>']
        # The answer: orange, from the box back to the person, a page of its length hanging
        # from it, the page's name beside the page.
        out.append(f'<line x1="{bx - 2}" y1="{cy + 18}" x2="158" y2="{cy + 18}" '
                   f'stroke="{HEX_ORANGE}" stroke-width="3.5" marker-end="url(#ho)"/>')
        px_, py_ = 560, cy + 8
        out.append(f'<rect x="{px_}" y="{py_:.1f}" width="46" height="{ph}" fill="#FFFFFF" '
                   f'stroke="{HEX_ORANGE}" stroke-width="2"/>')
        for k in range(int((ph - 10) // 8)):
            ly = py_ + 8 + k * 8
            out.append(f'<line x1="{px_ + 7}" y1="{ly:.1f}" x2="{px_ + 39}" y2="{ly:.1f}" '
                       f'stroke="{HEX_RULE}" stroke-width="2"/>')
        out.append(_svg_text(px_ + 60, cy + 50, page, size=17, color=HEX_ORANGE, bold=True))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def svg_texts(svg: str) -> str:
    """The words a reader sees in an SVG: its text elements, unescaped."""
    import html
    return "\n".join(html.unescape(t) for t in re.findall(r"<text[^>]*>(.*?)</text>", svg))


def write_figure(svg: str, out: Path, stem: str) -> tuple[Path, Path]:
    exe = shutil.which(RSVG)
    if exe is None:
        raise SystemExit(f"FATAL: {RSVG} (librsvg) is not on PATH; the PNG copies of the "
                         f"figures cannot be made")
    svg_path, png_path = out / f"{stem}.svg", out / f"{stem}.png"
    svg_path.write_text(svg, encoding="utf-8")
    r = subprocess.run([exe, "--zoom", str(PNG_ZOOM), "--background-color", "white",
                        "-o", str(png_path), str(svg_path)], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"FATAL: {RSVG} failed on {svg_path.name}: {r.stderr[-800:]}")
    return svg_path, png_path


# ------------------------------------------------------------------------------ slides

def _rgb(c):
    from pptx.dml.color import RGBColor
    return RGBColor(*c)


def _tint(share: float):
    """White to orange by the share of agencies passing: the more pass, the stronger."""
    return tuple(round(w + (o - w) * (0.15 + 0.85 * share)) for w, o in zip(WHITE, ORANGE))


def _text(slide, x, y, w, h, lines, *, size=14, color=BLACK, bold=False, align=None):
    from pptx.util import Pt
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    for i, line in enumerate(lines if isinstance(lines, list) else [lines]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        if align is not None:
            p.alignment = align
        r = p.add_run()
        r.text = line
        r.font.name, r.font.size, r.font.bold = FONT, Pt(size), bold
        r.font.color.rgb = _rgb(color)
    return tb


def _box(slide, x, y, w, h, fill, lines, *, size=13, color=BLACK):
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
    from pptx.util import Pt
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
    s.fill.solid()
    s.fill.fore_color.rgb = _rgb(fill)
    s.line.color.rgb = _rgb(WHITE)
    tf = s.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    for i, (line, bold) in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = line
        r.font.name, r.font.size, r.font.bold = FONT, Pt(size), bold
        r.font.color.rgb = _rgb(color)
    return s


def _cell_lines(c: dict, agencies: int) -> list:
    if not c["checks"]:
        return [("not measured yet", False)]
    checks = f"{c['checks']} check" + ("" if c["checks"] == 1 else "s")
    return [(checks, True), (f"{c['passing']} of {agencies} agencies pass all", False)]


def build_slides(path: Path, g: dict, base: dict, run: dict, figures: dict) -> list[str]:
    """Write the deck; return every string on it, for the plain-text check. `figures` is
    `{stem: (svg path, png path, the figure's own words)}`."""
    import dn020_documents_build as N
    import traffic_summary as TS
    from pptx import Presentation
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.enum.text import PP_ALIGN
    from pptx.util import Inches, Pt
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    blank = prs.slide_layouts[6]
    texts = []

    def title(slide, t):
        _text(slide, Inches(0.6), Inches(0.35), Inches(12), Inches(0.9), t, size=32, bold=True)
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(1.15), Inches(1.2), Inches(0.07))
        bar.fill.solid()
        bar.fill.fore_color.rgb = _rgb(ORANGE)
        bar.line.fill.background()
        texts.append(t)

    # ---- slide 1: the grid ----
    s = prs.slides.add_slide(blank)
    title(s, f"Where the {word(g['agencies'])} agencies stand")
    x0, y0, lw, cw, rh = Inches(0.6), Inches(1.6), Inches(3.3), Inches(3.0), Inches(1.15)
    for j in range(3):
        _text(s, x0 + lw + cw * j, y0 - Inches(0.45), cw, Inches(0.4), f"Level {j + 1}",
              size=16, bold=True, color=GREY, align=PP_ALIGN.CENTER)
        texts.append(f"Level {j + 1}")
    questions = dict(N.TRACK_QUESTIONS)
    for i, track in enumerate(TRACKS):
        name = track.capitalize()
        y = y0 + rh * i
        _text(s, x0, y + Inches(0.15), lw - Inches(0.1), rh,
              [name, questions[name].capitalize()], size=15)
        texts += [name, questions[name].capitalize()]
        for j in range(3):
            c = g["cells"][(track, j + 1)]
            fill = LIGHT_GREY if not c["checks"] else _tint(c["passing"] / g["agencies"])
            lines = _cell_lines(c, g["agencies"])
            _box(s, x0 + lw + cw * j, y, cw, rh, fill, lines,
                 color=GREY if not c["checks"] else BLACK)
            texts += [t for t, _ in lines]
    yb = y0 + rh * 3 + Inches(0.15)
    _text(s, x0, yb + Inches(0.15), lw - Inches(0.1), rh, ["The basics", "Come first"], size=15)
    texts += ["The basics", "Come first"]
    bw = cw * 3 / len(g["basics"])
    for k, b in enumerate(g["basics"]):
        fill = LIGHT_GREY if not b["checks"] else _tint((b["passing"] or 0) / g["agencies"])
        lines = [(f"Basics: {b['name']}", True)] + [
            (t, False) for t, _ in _cell_lines(b, g["agencies"])]
        _box(s, x0 + lw + bw * k, yb, bw, rh, fill, lines)
        texts += [t for t, _ in lines]
    note = ("Darker orange: more agencies pass every check in that cell. Grey: not measured yet. "
            + g["measured"])
    _text(s, x0, Inches(6.75), Inches(12), Inches(0.5), note, size=12, color=GREY)
    texts.append(note)

    # ---- slide 2: the traffic comparison ----
    s = prs.slides.add_slide(blank)
    title(s, "What one run costs a website")
    rows = [line for line in TS.compare(base, run).strip().splitlines()
            if not line.startswith("|---")]
    cells = [[c.strip() for c in r.strip("|").split("|")] for r in rows]
    # AR-006 Part C item 4: the table on the left, the to-scale figure beside it on the right.
    tbl = s.shapes.add_table(len(cells), 3, Inches(0.4), Inches(1.5), Inches(5.6),
                             Inches(0.5) * len(cells)).table
    tbl.columns[0].width, tbl.columns[1].width, tbl.columns[2].width = (
        Inches(2.2), Inches(1.7), Inches(1.7))
    for i, row in enumerate(cells):
        for j, val in enumerate(row):
            cell = tbl.cell(i, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = _rgb(ORANGE if i == 0 else WHITE)
            tf = cell.text_frame
            tf.text = val
            for p in tf.paragraphs:
                for r in p.runs:
                    r.font.name, r.font.size = FONT, Pt(13 if i else 12)
                    r.font.bold = i == 0 or j == 0
                    r.font.color.rgb = _rgb(WHITE if i == 0 else BLACK)
            texts.append(val)
    note = ("The homepage: one load in Chrome, read from the browser. The run: every request "
            "counted from the run's own log. The diagnostic waits at least one second between "
            "requests to the same site, on purpose.")
    _text(s, Inches(0.4), Inches(6.3), Inches(12.5), Inches(1.0), note, size=14, color=GREY)
    texts.append(note)
    s.shapes.add_picture(str(figures["traffic"][1]), Inches(6.2), Inches(1.5),
                         width=Inches(6.9))
    texts.append(figures["traffic"][2])

    # ---- slide 3: decision support (AR-006 Part C item 4) ----
    s = prs.slides.add_slide(blank)
    title(s, "Ask in plain language, get an answer at your level")
    s.shapes.add_picture(str(figures["decision_support"][1]), Inches(1.2), Inches(1.5),
                         height=Inches(5.7))
    texts.append(figures["decision_support"][2])

    # ---- slide 4 ----
    s = prs.slides.add_slide(blank)
    title(s, "What comes next")
    line = "A standard decision report in a fixed format, the same every time."
    _text(s, Inches(0.6), Inches(3.0), Inches(12), Inches(1.2), line, size=30)
    texts.append(line)
    prs.save(str(path))
    return texts


# ------------------------------------------------------------------------------ main

def build(out: Path = OUT, run_traffic: Path = RUN_TRAFFIC) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    har = out / "homepage.traffic.json"
    baseline = har if har.exists() else out / "homepage_baseline.traffic.json"
    base, run = traffic(baseline, run_traffic)
    if not run.get("exact_count") or run.get("bytes_total") is None:
        raise SystemExit(f"FATAL: {run_traffic} is not a counted run with bytes")
    g = grid_cells()
    specs = specs_by_leg()
    q1 = q1_answer(specs)
    q2 = q2_fixes(specs)

    md = handout_markdown(q1, q2, base, run)
    md_path, pdf_path = out / "HANDOUT.md", out / "HANDOUT.pdf"
    md_path.write_text(md, encoding="utf-8")
    render_pdf(md_path, pdf_path)
    pdf_txt, pages = pdf_text_and_pages(pdf_path)
    figures = {}
    for stem, svg in (("traffic", traffic_svg(base, run, run_request_seconds(run))),
                      ("decision_support", decision_support_svg())):
        svg_path, png_path = write_figure(svg, out, stem)
        figures[stem] = (svg_path, png_path, svg_texts(svg))
    slide_texts = build_slides(out / "SLIDES.pptx", g, base, run, figures)

    failures = []
    if pages > 2:
        failures.append(f"HANDOUT.pdf is {pages} pages, at most 2")
    for name, text in (("HANDOUT.md", md), ("SLIDES.pptx", "\n".join(slide_texts)),
                       *((f"{k}.svg", v[2]) for k, v in figures.items())):
        failures += [f"{name}: {h}" for h in plain_hits(text)]
    for src in COPIES:
        if not src.exists():
            failures.append(f"missing source for a copy: {src.relative_to(REPO)}")
        else:
            shutil.copy2(src, out / src.name)
    report = {"generator": "scripts/friday_demo_build.py", "cycle_of_record": g["cycle"],
              "baseline": str(baseline.relative_to(REPO)),
              "run_traffic": str(run_traffic.relative_to(REPO)),
              "census_fixes_measured_from": q2["measured_from"],
              "handout_pages": pages, "failures": failures,
              "grid": {f"{t}:{l}": c for (t, l), c in sorted(g["cells"].items())},
              "basics": g["basics"],
              "fixes": q2["fixes"]}
    return report


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--run-traffic", default=str(RUN_TRAFFIC),
                    help="the run's .traffic.json (default: the second 2026-12-10 run, Census hosts only)")
    a = ap.parse_args(argv)
    report = build(Path(a.out), Path(a.run_traffic).resolve())
    print(json.dumps(report, indent=1))
    if report["failures"]:
        print("FAILED:\n  " + "\n  ".join(report["failures"]), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
