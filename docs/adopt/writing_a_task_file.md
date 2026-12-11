# Writing a task file: the check lines

1. Each Part of a task file ends with an `Acceptance:` list, and each item in it is one `check:` line: a shell command in backticks that exits 0 when the Part is done.
2. Before a dispatched session may end, the Stop gate runs every `check:` line of every Part the session declared complete, in the session's worktree; a red check keeps the session working, and a green one is the evidence the merge round needs.
3. A task file with no `check:` line gives the Stop gate nothing to run, so the merge round runs this repository's own gate, `dispatch.gate_command` in `seldon.yaml` (it seeds the worktree from the primary checkout, then runs `make gate-task`), and merges only if that passes.
4. That gate is a floor and is slower than a Part's own checks, which name what the Part changed. Write the checks. Before AR-009 the floor did not exist, and AR-005, AR-006 and AR-007 were left unmerged (`ungated`) for want of a check line.
5. Worked example, Part A of `cc_tasks/2026-12-02_AR-004_main_is_green_again_and_the_two_factory_filings_are_answered.md`, copied as written:

```markdown
Acceptance:
- `check: /opt/anaconda3/bin/python -m pytest tests/test_brief_pack.py -q` passes.
- `check: test -f docs/evidence/ar004/part_a.md` passes.
```
