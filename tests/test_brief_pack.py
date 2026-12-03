"""The brief's material pack is a generated view: `cc_tasks/2026-09-22_brief_material_pack_v2.md`.

What is asserted, and why each is the right test:

* **Idempotence** (decision 1): regenerate and byte-compare, the guard every generated view here
  uses (`mcp/airkg_doc.py --check`, `scripts/score.py --check`; `go generate` + `git diff
  --exit-code` is the general form). The graph-free pages are compared in every run. The pages
  that read the projection are compared when Neo4j answers and SKIPPED with the reason when it
  does not, the same rule `tests/test_framework_projection_roundtrip.py` follows: a projection
  question cannot be answered without the projection, and answering it from nothing would pass.
* **Mermaid parses** (decision 4): every ```mermaid block is rendered by `mmdc`, the Mermaid
  project's own CLI, which is a parser and not a lint. Skipped, with the reason, if `mmdc` is
  not installed.
* **Every cited file exists**, and every `file:line` is inside its file. A citation into another
  repository names the commit it was read at (`seldon@<sha12>:path:line`) and is checked at that
  commit, never against that repository's working tree
  (`cc_tasks/2026-10-10_brief_pack_cites_seldon_at_a_pinned_commit.md` decision 1), so a commit
  in the other repository cannot change this repository's verdict.
* **No bare numeral in prose** that the page's number ledger does not hold. Prose is every line
  outside tables, code blocks, block quotes, headings and the generator comment, with
  backticked spans, URLs and identifiers (`§5b`, `DN-007`, dates) removed.
* **Every runbook command is copied from its source**: the source text is in the source file.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "mcp"))

import build_brief_pack as B  # noqa: E402

OUT = B.OUT


def _pack_files() -> dict:
    return {str(p.relative_to(OUT)): p for p in OUT.rglob("*") if p.is_file()}


@pytest.fixture(scope="module")
def graph():
    import airkg_tools as T
    g = T.Graph()
    if not g.available():
        pytest.skip(f"Neo4j unreachable, graph pages of the brief pack unverified: {g.error}")
    return g


@pytest.fixture(scope="module")
def full(graph):
    return B.render(graph)


def test_graph_free_pages_regenerate_byte_for_byte():
    files = B.render(None)
    assert files, "the graph-free render produced nothing"
    for name, text in files.items():
        assert (OUT / name).is_file(), f"{name} is generated but not on disk"
        assert (OUT / name).read_text(encoding="utf-8") == text, f"{name} drifted"


def test_a_second_render_is_identical():
    assert B.render(None) == B.render(None)


def test_full_pack_regenerates_byte_for_byte_and_nothing_else_is_there(full):
    on_disk = set(_pack_files()) - {B.CAPTURE.name}
    assert on_disk == set(full), (sorted(on_disk - set(full)), sorted(set(full) - on_disk))
    for name, text in full.items():
        assert (OUT / name).read_text(encoding="utf-8") == text, f"{name} drifted"


def test_every_page_names_its_generator_record_commit_and_cycle():
    s = B.Sources(None)
    for name, p in _pack_files().items():
        if name == B.CAPTURE.name or name.endswith(".json"):
            continue
        first = p.read_text(encoding="utf-8").splitlines()[0]
        assert B.GENERATOR in first and s.record_commit[:12] in first and s.cycle in first, name


def _mermaid_blocks():
    for name, p in sorted(_pack_files().items()):
        if not name.endswith(".md"):
            continue
        text = p.read_text(encoding="utf-8")
        for i, m in enumerate(re.finditer(r"```mermaid\n(.*?)```", text, re.S)):
            yield f"{name}#{i}", m.group(1)


def test_there_are_four_architecture_diagrams():
    assert len([k for k, _ in _mermaid_blocks() if k.startswith("E_architecture.md")]) == 4


@pytest.mark.parametrize("key,src", list(_mermaid_blocks()))
def test_every_mermaid_block_parses(key, src, tmp_path):
    mmdc = shutil.which("mmdc")
    if mmdc is None:
        pytest.skip("mmdc not installed; the Mermaid in the brief pack is not validated")
    i = tmp_path / "d.mmd"
    i.write_text(src, encoding="utf-8")
    r = subprocess.run([mmdc, "-i", str(i), "-o", str(tmp_path / "d.svg"), "-q"],
                       capture_output=True, text=True, timeout=120)
    assert r.returncode == 0 and (tmp_path / "d.svg").is_file(), f"{key}: {r.stderr[-800:]}"


_PATH = re.compile(r"`((?:seldon@[0-9a-f]{12}:|seldon/)?[\w./-]+\.(?:py|md|json|jsonl|yaml|yml|csv|sh|pdf|html|cff))"
                   r"(?::(\d+)|::[\w]+)?`")


def _cited_lines(path: str) -> list | None:
    """The cited file's lines, or None when it does not exist. A `seldon@<sha>:` citation is read
    at that commit; None for the whole check when the Seldon repository is not on this machine
    is the caller's business."""
    if path.startswith("seldon@"):
        sha, inner = path[len("seldon@"):].split(":", 1)
        text = B.pinned_text(inner, sha)        # fails loud on a sha the checkout lacks
        return None if text is None else text.splitlines()
    if path.startswith("appendix/"):
        target = OUT / path       # a link inside the pack
    else:
        target = REPO / path
    if not target.is_file():
        return None
    # A PDF or other binary is cited by name only; it has no lines to be inside.
    return target.read_text(encoding="utf-8").splitlines() if target.suffix != ".pdf" else []


def _outside_fences(text: str) -> str:
    """Captured command output and diagrams are quoted, not cited: a path the report prints
    relative to its own directory is the report's, not the pack's."""
    return re.sub(r"```.*?```", "", text, flags=re.S)


def test_every_cited_file_exists_and_every_line_is_inside_it():
    bad = []
    for name, p in _pack_files().items():
        if not name.endswith(".md"):
            continue
        for m in _PATH.finditer(_outside_fences(p.read_text(encoding="utf-8"))):
            path, line = m.group(1), m.group(2)
            if path.startswith("seldon/"):
                bad.append(f"{name}: {path} cites the Seldon working tree, not a commit")
                continue
            if "/" not in path and not (REPO / path).exists():
                continue          # a bare file name in prose, e.g. the page's own CSV
            if path.startswith("seldon@") and not B.SELDON_REPO.is_dir():
                continue          # the Seldon repository is not on this machine
            lines = _cited_lines(path)
            if lines is None:
                bad.append(f"{name}: {path} does not exist")
            elif line and int(line) > len(lines):
                bad.append(f"{name}: {path}:{line} is past the end of the file")
    assert not bad, "\n".join(bad)


def test_every_seldon_citation_names_the_pinned_commit():
    """Decision 2: the pin lives in one place, so a page citing any other commit is a page the
    pin did not produce."""
    pin = B.SELDON_PIN[:12]
    cited = {m.group(1) for _, p in _pack_files().items()
             for m in re.finditer(r"seldon@([0-9a-f]+):", p.read_text(encoding="utf-8"))}
    assert cited == {pin}, cited


def _git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True,
                          text=True).stdout.strip()


@pytest.fixture
def scratch_seldon(tmp_path, monkeypatch):
    """A throwaway repository standing in for the Seldon checkout: one commit whose `def target`
    is on line 3, then a working-tree edit that moves it to line 5."""
    repo = tmp_path / "seldon"
    repo.mkdir()
    _git(repo, "init", "-q")
    f = repo / "m.py"
    f.write_text("# a\n# b\ndef target():\n    pass\n", encoding="utf-8")
    _git(repo, "add", "m.py")
    _git(repo, "-c", "user.name=t", "-c", "user.email=t@t", "-c", "core.hooksPath=/dev/null",
         "commit", "-q", "-m", "c1")
    sha = _git(repo, "rev-parse", "HEAD")
    f.write_text("# a\n# b\n# c\n# d\ndef target():\n    pass\n", encoding="utf-8")
    monkeypatch.setattr(B, "SELDON_REPO", repo)
    monkeypatch.setattr(B, "SELDON_PIN", sha)
    return repo, sha


def test_a_seldon_citation_is_read_at_the_pin_not_from_the_working_tree(scratch_seldon):
    _, sha = scratch_seldon
    assert B.sym(B.SeldonFile("m.py"), "target") == f"seldon@{sha[:12]}:m.py:3"


def test_a_pin_the_seldon_checkout_lacks_fails_naming_the_sha(scratch_seldon, monkeypatch):
    """Decision 4: no fallback to the working tree."""
    missing = "0123456789abcdef0123456789abcdef01234567"
    monkeypatch.setattr(B, "SELDON_PIN", missing)
    with pytest.raises(SystemExit, match=missing):
        B.sym(B.SeldonFile("m.py"), "target")
    with pytest.raises(SystemExit, match=missing):
        B.pinned_text("m.py", missing)


def prose_numerals(text: str) -> list:
    out, fence = [], False
    for line in text.splitlines():
        if line.startswith("```"):
            fence = not fence
            continue
        s = line.lstrip()
        if fence or s.startswith(("|", ">", "<!--", "#")):
            continue
        line = re.sub(r"`[^`]*`", " ", line)
        line = re.sub(r"https?://\S+", " ", line)
        line = re.sub(r"§\d+[a-z]?", " ", line)
        line = re.sub(r"\b[A-Z]{2,}-\d+\b", " ", line)
        line = re.sub(r"\b\d{4}-\d{2}-\d{2}\b", " ", line)
        line = re.sub(r"^\s*(\d+\.|\*)\s", " ", line)
        out += re.findall(r"(?<![\w.])\d+(?:\.\d+)?(?![\w.])", line)
    return out


def test_no_bare_numeral_in_prose_that_the_ledger_does_not_hold():
    ledger_path = OUT / "numbers.json"
    ledger = json.loads(ledger_path.read_text(encoding="utf-8")) if ledger_path.is_file() else {}
    bad = []
    for name, p in _pack_files().items():
        if not name.endswith(".md"):
            continue
        held = {x["value"] for x in ledger.get(name, [])}
        for n in prose_numerals(p.read_text(encoding="utf-8")):
            if n not in held:
                bad.append(f"{name}: {n}")
    assert not bad, "numerals in prose with no ledger entry:\n" + "\n".join(bad)


def test_the_numeral_scan_sees_a_typed_number():
    assert prose_numerals("There are 12 checks.") == ["12"]
    assert prose_numerals("| 12 | table |\n`12` and DN-007 and §5b and 2026-09-22") == []


@pytest.mark.parametrize("step", B.DEMO_STEPS, ids=[s["id"] for s in B.DEMO_STEPS])
def test_every_runbook_command_is_copied_from_its_source(step):
    src = (REPO / step["source"]).read_text(encoding="utf-8")
    assert step["source_text"] in src, f"{step['source']} does not document {step['source_text']!r}"


def test_the_capture_covers_every_step_with_the_command_it_shows():
    cap = json.loads(B.CAPTURE.read_text(encoding="utf-8"))
    got = {x["id"]: x["run"] for x in cap["steps"]}
    assert got == {s["id"]: s["run"] for s in B.DEMO_STEPS}


def test_kept_verbatim_column_is_the_grounding_test_over_the_usafacts_documents():
    """`cc_tasks/2026-09-22_brief_deck_assembly.md` decision 7: the column is measured, not
    asked. Re-derived here from the CSV and the corpus with `grounding.is_grounded` directly, so
    a generator that wrote the column by any other rule fails."""
    import csv
    from kg.extraction.grounding import is_grounded
    s = B.Sources(None)
    rows = list(csv.reader((OUT / "B_usafacts_delta.csv").read_text(encoding="utf-8")
                           .splitlines()[1:]))
    head, body = rows[0], rows[1:]
    col = {h: i for i, h in enumerate(head)}
    assert len(body) == len(s.inds)
    for r in body:
        got = r[col["kept_verbatim_or_restated"]]
        if r[col["criterion"]] not in B.USAFACTS_CRITERIA:
            assert got == "n/a (added criterion)", r[col["code"]]
            continue
        hits = [d for f in B.VERBATIM_FIELDS for d in B.USAFACTS_DOCS
                if is_grounded(r[col[f]], s.usafacts[d])]
        assert got == (f"verbatim ({hits[0]})" if hits else "restated"), r[col["code"]]


def test_the_verbatim_test_sees_a_quoted_string():
    s = B.Sources(None)
    text = s.usafacts[B.USAFACTS_DOCS[0]]
    probe = " ".join(text.split()[20:28])
    assert s.kept({"criterion_code": "A", "construct": probe, "indicator": "x"}) == \
        f"verbatim ({B.USAFACTS_DOCS[0]})"
    assert s.kept({"criterion_code": "A", "construct": "zz no such text zz",
                   "indicator": "qq nor this qq"}) == "restated"
    assert s.kept({"criterion_code": "E", "construct": probe, "indicator": ""}) == \
        "n/a (added criterion)"


def test_the_guides_words_for_itself_ground_on_the_page_they_are_cited_to(monkeypatch):
    """`cc_tasks/2026-09-24_brief_narrative_v3.md` decision 1: page B quotes the guide's own
    description of itself. Re-derived here with `grounding.is_grounded` and the PDF's text
    layer, so a quotation that stopped grounding, or a page number that moved, fails."""
    from pypdf import PdfReader
    from kg.extraction.grounding import is_grounded
    s = B.Sources(None)
    path = REPO / s.manifest[B.GUIDE_SELF_DOC]["identity"]["canonical_path"]
    pages = [p.extract_text() or "" for p in PdfReader(str(path)).pages]
    page_b = (OUT / "B_usafacts_delta.md").read_text(encoding="utf-8")
    assert len(B.GUIDE_SELF_QUOTES) == 2
    for q in B.GUIDE_SELF_QUOTES:
        assert is_grounded(q, s.usafacts[B.GUIDE_SELF_DOC]), q
        (n,) = [i + 1 for i, t in enumerate(pages) if is_grounded(q, t)]
        assert f"> {q} (`{B.GUIDE_SELF_DOC}`, PDF p. {n})" in page_b, q
    monkeypatch.setattr(B, "GUIDE_SELF_QUOTES", ("USAFacts rejects every criterion it names.",))
    with pytest.raises(SystemExit, match="does not ground"):
        s.guide_self_quotes()


def test_page_h_reconciles_48_and_49_in_the_records_own_counts():
    """`cc_tasks/2026-09-24_brief_narrative_v4.md` decision 2: page H's first sentence states why
    the record holds one more indicator node than `counts.indicators`. Re-derived here from the
    record, not from the page's ledger, so a write-back that moves either count, or promotes the
    candidate, fails until the pack is regenerated."""
    from framework_writeback import _candidate_ids
    rec = json.loads(B.RECORD.read_text(encoding="utf-8"))
    inds = [n for n in rec["nodes"] if "AssessmentIndicator" in n["labels"]]
    cand = _candidate_ids(rec) & {n["id"] for n in inds}
    assert len(inds) == rec["counts"]["indicators"] + rec["counts"]["candidate_indicators"]
    assert len(cand) == rec["counts"]["candidate_indicators"]
    codes = ", ".join(f"`{n['properties']['code']}`" for n in inds if n["id"] in cand)
    page_h = (OUT / "H_limits.md").read_text(encoding="utf-8")
    assert (f"The record holds {len(inds)} indicator nodes, and its `counts.indicators` is "
            f"{rec['counts']['indicators']}: `counts.candidate_indicators` is "
            f"{rec['counts']['candidate_indicators']}, {codes}, whose record `status` is "
            "`candidate`") in page_h
    ledger = {(e["source"], e["value"]) for e in
              json.loads((OUT / "numbers.json").read_text(encoding="utf-8"))["H_limits.md"]}
    assert ("record counts.indicators", str(rec["counts"]["indicators"])) in ledger
    assert ("AssessmentIndicator nodes in the record", str(len(inds))) in ledger


# ------------------------------------------------------------------------------ AR-004
# `cc_tasks/2026-12-02_AR-004_main_is_green_again_and_the_two_factory_filings_are_answered.md`
# Part A: H embedded ResearchTask `8a9a89d7`'s state from the live projection; the prune job
# withdrew it on 2026-11-22 and the committed page went stale with no code change, holding the
# daily suite red for ten days. A generated page reads Seldon artifact state at `EVENTS_PIN`.

#: The commit that recorded the prune's withdrawal of `8a9a89d7` (event `6a3da07f`); its parent
#: still holds the task `proposed`. Real history, so the test needs no fixture repository.
PRUNE_COMMIT = "0c0537c14d5a8b7118fed62db1aa88ffe8f5d01b"
NSDS_TASK = "8a9a89d7-4e40-4f1c-8fcf-1f68c0abf8b7"


def test_pages_that_name_seldon_artifacts_render_without_the_graph():
    """F and H can no longer read the live projection: they are in the graph-free render."""
    files = B.render(None)
    assert {"F_results_pointer.md", "H_limits.md"} <= set(files)
    assert not {"F_results_pointer.md", "H_limits.md"} & set(B.GRAPH_PAGES)


def test_a_task_state_is_read_at_the_events_pin_not_the_live_store():
    before = B.pinned_artifacts(PRUNE_COMMIT + "~1")[NSDS_TASK]
    after = B.pinned_artifacts(PRUNE_COMMIT)[NSDS_TASK]
    assert (before["state"], after["state"]) == ("proposed", "withdrawn")
    assert after["props"]["terminal_reason"] == "stale 60 days, no trigger seen"


def test_h_states_each_roadmap_task_as_the_pin_projects_it():
    text = (OUT / "H_limits.md").read_text(encoding="utf-8")
    assert f"`{B.EVENTS_PIN[:12]}`" in text
    named = {aid: a for aid, a in B.pinned_artifacts().items() if aid.startswith(B.ROADMAP_TASKS)}
    assert len(named) == len(B.ROADMAP_TASKS)
    for aid, a in named.items():
        assert f"* `{aid[:8]}` ({a['state']}):" in text


def test_an_events_pin_the_checkout_lacks_fails_naming_the_sha():
    missing = "0123456789abcdef0123456789abcdef01234567"
    with pytest.raises(SystemExit, match=missing):
        B.pinned_artifacts(missing)
