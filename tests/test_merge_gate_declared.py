"""The repository declares a gate the merge round runs when a branch brings no evidence.

`cc_tasks/2026-12-11_AR-009_a_branch_with_no_check_line_is_still_gated_and_the_three_stranded_tasks_are_closed.md`
Part A. The incident: AR-005, AR-006 and AR-007 did their work and passed their tests, and were
left in kept worktrees blocked `ungated`, because their task files carried no `check:` line and
this repository declared no `dispatch.gate_command` (seldon `commands/dispatch_worktree.py`, the
`ungated` branch; AR-006 RESULT §1). The key is the floor; these tests keep it there.

The seed script is run against a scratch primary and a scratch worktree made with `git worktree
add`, so nothing here reads or writes this checkout's data or the real primary.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parent.parent
SEED = REPO / "scripts" / "seed_worktree_from_primary.sh"
DAILY = REPO / "scripts" / "jobs" / "airkg_daily_suite.sh"


def _gate_command() -> str | None:
    dispatch = yaml.safe_load((REPO / "seldon.yaml").read_text(encoding="utf-8")).get("dispatch") or {}
    return dispatch.get("gate_command")


def test_gate_command_is_declared_and_not_empty():
    """Absent or empty, a branch with no `check:` line is blocked `ungated` again."""
    cmd = _gate_command()
    assert isinstance(cmd, str) and cmd.strip(), (
        "seldon.yaml dispatch.gate_command is absent or empty: the merge round has no gate to run for a "
        "branch whose task file names no check, and blocks it `ungated` (AR-009 Part A)")


def test_gate_command_seeds_then_runs_a_make_tier_that_exists():
    """Seeding comes first (an unseeded worktree is red on data), and the tier it names is a real target."""
    cmd = _gate_command() or ""
    assert cmd.startswith("bash scripts/seed_worktree_from_primary.sh &&"), cmd
    tier = re.search(r"make (\S+)\s*$", cmd)
    assert tier, f"gate_command does not end in a make target: {cmd!r}"
    makefile = (REPO / "Makefile").read_text(encoding="utf-8")
    assert re.search(rf"^{re.escape(tier.group(1))}:", makefile, re.M), f"Makefile has no target {tier.group(1)}"


def _seed_exclude(path: Path) -> str:
    m = re.search(r"^SEED_EXCLUDE=(.*)$", path.read_text(encoding="utf-8"), re.M)
    assert m, f"no SEED_EXCLUDE line in {path}"
    return m.group(1)


def test_seed_exclusions_match_the_daily_suite_job():
    """One list of what is never seeded (logs, session state, credentials); two copies must not drift."""
    assert _seed_exclude(SEED) == _seed_exclude(DAILY)


def _git(cwd: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True)


@pytest.fixture()
def scratch(tmp_path: Path):
    """A primary with ignored data, a log, a linked lane and a session-written file; a worktree of it."""
    if shutil.which("git") is None or not Path("/usr/bin/rsync").exists():
        pytest.skip("git or /usr/bin/rsync not present")
    primary = tmp_path / "primary"
    primary.mkdir()
    _git(primary, "init", "-q", "-b", "main")
    _git(primary, "config", "user.email", "t@example.invalid")
    _git(primary, "config", "user.name", "t")
    (primary / ".gitignore").write_text("data/\nlogs/\nlane/\nstate/\n", encoding="utf-8")
    shutil.copy(SEED, primary / "seed.sh")
    _git(primary, "add", ".gitignore", "seed.sh")
    _git(primary, "commit", "-q", "-m", "init")
    (primary / "data").mkdir()
    (primary / "data" / "a.txt").write_text("primary a\n", encoding="utf-8")
    (primary / "data" / "b.txt").write_text("primary b\n", encoding="utf-8")
    (primary / "logs").mkdir()
    (primary / "logs" / "x.log").write_text("log\n", encoding="utf-8")
    (primary / "lane").mkdir()
    (primary / "lane" / "shared.txt").write_text("lane\n", encoding="utf-8")
    (primary / "state" / "docling").mkdir(parents=True)
    (primary / "state" / "docling" / "d.txt").write_text("docling\n", encoding="utf-8")
    (primary / "state" / "index.db").write_text("index\n", encoding="utf-8")
    wt = tmp_path / "wt"
    _git(primary, "worktree", "add", "-q", "--detach", str(wt))
    # What the dispatcher links in (`dispatch.worktree_links`): a lane, and a link nested in a seeded dir.
    (wt / "lane").symlink_to(primary / "lane")
    (wt / "state").mkdir()
    (wt / "state" / "docling").symlink_to(primary / "state" / "docling")
    # What the session wrote: an ignored file the seed must not overwrite.
    (wt / "data").mkdir()
    (wt / "data" / "a.txt").write_text("session wrote a\n", encoding="utf-8")  # a size of its own: rsync skips on size+mtime
    return primary, wt


def _run(wt: Path, env_primary: str | None) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if k != "SELDON_PRIMARY_CHECKOUT"}
    if env_primary is not None:
        env["SELDON_PRIMARY_CHECKOUT"] = env_primary
    return subprocess.run(["bash", "seed.sh"], cwd=wt, env=env, capture_output=True, text=True)


def test_seed_copies_ignored_data_and_leaves_links_logs_and_session_files_alone(scratch):
    primary, wt = scratch
    before = sorted(p.relative_to(primary).as_posix() for p in primary.rglob("*") if ".git" not in p.parts)
    out = _run(wt, str(primary))
    assert out.returncode == 0, out.stdout + out.stderr
    assert (wt / "lane").is_symlink() and (wt / "state" / "docling").is_symlink(), "a worktree link was replaced"
    assert (wt / "data" / "b.txt").read_text(encoding="utf-8") == "primary b\n"
    assert (wt / "data" / "a.txt").read_text(encoding="utf-8") == "session wrote a\n", "a session's file was overwritten"
    assert (wt / "state" / "index.db").read_text(encoding="utf-8") == "index\n"
    assert not (wt / "logs").exists(), "logs/ is excluded and was seeded"
    after = sorted(p.relative_to(primary).as_posix() for p in primary.rglob("*") if ".git" not in p.parts)
    assert after == before, "the seed wrote into the primary"


def test_seed_without_the_primary_variable_stops_loud(scratch):
    _, wt = scratch
    out = _run(wt, None)
    assert out.returncode == 2
    assert "SELDON_PRIMARY_CHECKOUT" in out.stdout


def test_seed_in_the_primary_itself_has_nothing_to_do(scratch):
    primary, _ = scratch
    env = {**os.environ, "SELDON_PRIMARY_CHECKOUT": str(primary)}
    out = subprocess.run(["bash", "seed.sh"], cwd=primary, env=env, capture_output=True, text=True)
    assert out.returncode == 0, out.stdout + out.stderr
    assert "nothing to seed" in out.stdout
