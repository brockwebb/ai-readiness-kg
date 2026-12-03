#!/usr/bin/env python3
"""Append ONE decided row to `dispositions.yaml` (AR-004 Part C checkpoint; ~/GitHub/CLAUDE.md section 15).

    python docs/evidence/ar004/append_disposition.py '<json object>'
    python docs/evidence/ar004/append_disposition.py --done        # ids already decided, one per line

The row is validated before it is written: the id must be one of `fac62_statements.json`'s, not already in the
file, and the disposition one of the four with the field it requires. The append holds an exclusive lock, is
flushed and fsynced, so parallel readers append whole rows and a kill loses at most the row being written. An
invalid row is refused with the reason and nothing is written.
"""
from __future__ import annotations

import fcntl
import json
import os
import re
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
OUT = HERE / "dispositions.yaml"
STATEMENTS = HERE / "fac62_statements.json"
REQUIRED = {"restates": "holds", "superseded": "superseded_by", "need_nothing_holds": "need",
            "not_a_need_or_decision": "why"}
NEED_DISPOSITIONS = {"built", "planned", "deferred", "undecided"}


def done() -> set:
    return set(re.findall(r"^- id: (U-[0-9a-f]+)$", OUT.read_text(encoding="utf-8"), re.M))


def validate(row: dict, known: set) -> None:
    for k in ("id", "disposition", "his_words", "source_read", "note"):
        if k not in row:
            raise SystemExit(f"REFUSED: row lacks `{k}`")
    if row["id"] not in known:
        raise SystemExit(f"REFUSED: {row['id']} is not a statement of the filing")
    if row["disposition"] not in REQUIRED:
        raise SystemExit(f"REFUSED: disposition must be one of {sorted(REQUIRED)}")
    need = REQUIRED[row["disposition"]]
    if not row.get(need):
        raise SystemExit(f"REFUSED: disposition {row['disposition']} requires `{need}`")
    if not isinstance(row["his_words"], bool):
        raise SystemExit("REFUSED: his_words must be true or false")
    if row["disposition"] == "need_nothing_holds":
        n = row["need"]
        if not (isinstance(n, dict) and n.get("statement") and n.get("disposition") in NEED_DISPOSITIONS):
            raise SystemExit(f"REFUSED: need must carry `statement` and `disposition` in {sorted(NEED_DISPOSITIONS)}")
        if n["disposition"] == "planned" and not n.get("task"):
            raise SystemExit("REFUSED: a planned need names its task")
        if n["disposition"] == "deferred" and not (n.get("reason") and n.get("ends_when")):
            raise SystemExit("REFUSED: a deferred need carries `reason` and `ends_when`")


def main(argv: list) -> int:
    if argv == ["--done"]:
        print("\n".join(sorted(done())))
        return 0
    if len(argv) != 1:
        raise SystemExit(__doc__)
    row = json.loads(argv[0])
    known = {s["id"] for s in json.loads(STATEMENTS.read_text(encoding="utf-8"))}
    validate(row, known)
    order = ["id", "disposition", "his_words", "source_read"] + [k for k in row if k not in
                                                                  ("id", "disposition", "his_words", "source_read")]
    text = yaml.safe_dump([{k: row[k] for k in order}], sort_keys=False, allow_unicode=True, width=110)
    with OUT.open("a", encoding="utf-8") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        try:
            if row["id"] in done():
                raise SystemExit(f"REFUSED: {row['id']} is already decided (checkpoint skip)")
            fh.write(text)
            fh.flush()
            os.fsync(fh.fileno())
        finally:
            fcntl.flock(fh, fcntl.LOCK_UN)
    yaml.safe_load(OUT.read_text(encoding="utf-8"))  # the file still parses after the append
    print(f"appended {row['id']} {row['disposition']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
