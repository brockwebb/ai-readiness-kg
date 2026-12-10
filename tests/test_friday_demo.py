"""The Friday demo folder is usable by a person with no technical background.

`cc_tasks/2026-12-10_AR-005_friday_demo_pack_traffic_summary_census_run_and_the_demo_folder.md`
Part C and "Done when": the six items exist, a reader finds no code, id or hash in them, the run
sheet is one page of forty lines at most, the README ten lines, the questions page the three
prompts and nothing else, and the run is one line with no arguments.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))

import friday_demo_build as F                                          # noqa: E402

DEMO = REPO / "demo" / "2026-12-11"
ITEMS = ["RUNSHEET.md", "QUESTIONS.md", "SLIDES.pptx", "HANDOUT.pdf", "README.md",
         "ICSP_SI_Readiness_One_Page.pdf", "SI_Readiness_Working_Group_Explainer.pdf", "3.png"]


def test_every_item_of_the_folder_exists():
    missing = [i for i in ITEMS + ["run_census.sh", "dry_run_output.txt",
                                   "homepage_baseline.traffic.json"]
               if not (DEMO / i).exists()]
    assert not missing


@pytest.mark.parametrize("name", ["RUNSHEET.md", "QUESTIONS.md", "README.md", "HANDOUT.md"])
def test_a_reader_meets_no_code_id_hash_or_em_dash(name):
    assert F.plain_hits((DEMO / name).read_text(encoding="utf-8")) == []


def test_the_slides_carry_no_code_id_or_hash():
    pptx = pytest.importorskip("pptx")
    prs = pptx.Presentation(str(DEMO / "SLIDES.pptx"))
    # AR-006 Part C item 4: the decision-support slide is slide 3, "What comes next" slide 4.
    assert len(prs.slides) == 4
    text = []
    for s in prs.slides:
        for sh in s.shapes:
            if sh.has_text_frame:
                text.append(sh.text_frame.text)
            if getattr(sh, "has_table", False) and sh.has_table:
                text += [c.text for r in sh.table.rows for c in r.cells]
    assert F.plain_hits("\n".join(text)) == []


@pytest.mark.parametrize("stem", ["traffic", "decision_support"])
def test_the_figures_exist_as_svg_and_png_and_carry_no_code_id_or_hash(stem):
    """AR-006 Part C items 4 and 5: both figures, drawn as SVG with a PNG beside each, and the
    words on them held to the same rule as every other file in the folder."""
    svg = (DEMO / f"{stem}.svg").read_text(encoding="utf-8")
    assert (DEMO / f"{stem}.png").stat().st_size > 0
    assert F.svg_texts(svg).strip()
    assert F.plain_hits(F.svg_texts(svg)) == []


def test_the_traffic_figure_has_one_mark_per_request_of_the_run_it_names():
    """Drawn to scale from the data: one mark per request of each side, no more, no fewer."""
    import json
    svg = (DEMO / "traffic.svg").read_text(encoding="utf-8")
    run = json.loads(F.RUN_TRAFFIC.read_text(encoding="utf-8"))
    base = json.loads((DEMO / "homepage_baseline.traffic.json").read_text(encoding="utf-8"))
    assert svg.count(f'fill="{F.HEX_ORANGE}"/>') == base["requests_total"]
    assert svg.count(f'fill="{F.HEX_BLACK}"/>') == run["requests_total"]


def test_the_plain_text_check_can_fail():
    """Positive control: each thing the folder must not carry is caught."""
    for bad in ("check A5 failed", "RULE-A5-v2", "cc_tasks/x.md", "AR-005", "sha 5166e78c75",
                "one — two", "AI tools", "a scan of the site", "`code`",
                "SI tools without the gloss"):
        assert F.plain_hits(bad), bad


def test_the_run_sheet_and_readme_are_short():
    assert len((DEMO / "RUNSHEET.md").read_text().splitlines()) <= 40
    assert len((DEMO / "README.md").read_text().splitlines()) <= 10


def test_the_questions_page_is_the_three_prompts_and_nothing_else():
    paras = [p.strip() for p in (DEMO / "QUESTIONS.md").read_text().split("\n\n") if p.strip()]
    assert paras == F.QUESTIONS


def test_the_handout_is_two_pages_at_most():
    pypdf = pytest.importorskip("pypdf")
    assert len(pypdf.PdfReader(str(DEMO / "HANDOUT.pdf")).pages) <= 2


def test_the_run_is_one_line_with_no_arguments_and_publishes_nothing():
    sh = (DEMO / "run_census.sh").read_text()
    assert "--target CENSUS" in sh
    code = "\n".join(l for l in sh.splitlines() if not l.lstrip().startswith("#"))
    for forbidden in ("publish.py", "build_projection", "git commit", "git push", "$1"):
        assert forbidden not in code, forbidden
    assert "run_census.sh" in (DEMO / "RUNSHEET.md").read_text()
    assert re.search(r"^\s+bash demo/2026-12-11/run_census\.sh$",
                     (DEMO / "README.md").read_text(), re.M)


def test_the_dry_run_output_has_a_count_bytes_and_elapsed_time():
    out = (DEMO / "dry_run_output.txt").read_text()
    assert re.search(r"^Elapsed:", out, re.M)
    assert re.search(r"\| Requests \| \d+ \|", out)
    assert re.search(r"\| Megabytes received \| [\d.]+ \|", out)
