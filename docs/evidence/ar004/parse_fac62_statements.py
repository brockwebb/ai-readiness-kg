#!/usr/bin/env python3
"""Parse the FAC-62 filing's statement lines into `fac62_statements.json` (AR-004 Part C).

The filing (`cc_tasks/2026-11-27_filing_from_factory_fac62_what_the_operator_said_here_that_nothing_cites.md`)
writes one statement per line: id, document date, extractor type, `path#Ln[-Lm]`, the quotation and the
extractor's reading. Every statement line must parse; one that does not stops the run naming it, so the
count read here is the filing's count and not the parser's.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
FILING = REPO / "cc_tasks" / "2026-11-27_filing_from_factory_fac62_what_the_operator_said_here_that_nothing_cites.md"
OUT = Path(__file__).resolve().parent / "fac62_statements.json"
LINE = re.compile(r'^- `(U-[0-9a-f]+)` (\d{4}-\d\d-\d\d), (\w+), `([^`#]+)#L(\d+)(?:-L?(\d+))?`: (.*)$')
BODY = re.compile(r'^"(.*)" \(read as: (.*)\)$')


def main() -> int:
    rows, group = [], None
    for n, line in enumerate(FILING.read_text(encoding="utf-8").splitlines(), 1):
        if line.startswith("### G"):
            group = line[4:].split(":")[0]
        if not line.startswith("- `U-"):
            continue
        m = LINE.match(line)
        q = BODY.match(m.group(7)) if m else None
        if not q:
            sys.exit(f"FATAL: filing line {n} does not parse: {line[:160]}")
        rid, date, kind, src, a, b, _ = m.groups()
        rows.append({"id": rid, "group": group, "date": date, "type": kind, "source": src,
                     "line_from": int(a), "line_to": int(b or a), "quote": q.group(1),
                     "reading": q.group(2), "filing_line": n})
    if len({r["id"] for r in rows}) != len(rows):
        sys.exit("FATAL: a statement id repeats in the filing")
    OUT.write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(len(rows), dict(Counter(r["type"] for r in rows)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
