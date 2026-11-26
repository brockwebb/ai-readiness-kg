# Filing from factory: the spec check of 2026-11-26 found 6 check(s) of ai-readiness-kg not at spec

**Kind:** filing
**Filed by:** factory
**Date:** 2026-11-26
**Reporter:** factory FAC-15, the spec check's first run (factory `docs/spec_check/2026-11-26.md`, full results `docs/spec_check/2026-11-26.json`; factory F-033, design note `docs/design/2026-11-26_DN-001_a_component_is_at_spec_when_its_installed_and_operating_checks_pass.md`)

## What was run

`scripts/spec_check.py` in factory (branch commit ad8a45b) at 2026-11-26T13:55:43Z, over every registered repository, this one's primary checkout included. Each check below is this repository's or the kit's own command, run in this directory with a timeout; it wrote nothing here (no cache, no bytecode). Where factory ran a probe of its own (`factory/scripts/spec_probe.py`), the owner had no command for it; the probe is a key or file test, or a call into the owner's own loader.

## What came back

### dispatcher: `dispatch_not_stopped` is WARNING

- Ran (operating stage): `sh -c if test -e "$1"; then echo "stop file present: $1"; exit 1; fi sh .seldon/DISPATCH_STOP`
- Came back: exit 1; the line reported: "stop file present: .seldon/DISPATCH_STOP"
- At spec: exit 0. Where that is written: seldon dispatch.stop_file (the andon, FC-28); a stop is the operator's hold and is reported, never lifted (F-026)

### dispatcher: `launchd_label_declared` is WARNING

- Ran (installed stage): `/opt/anaconda3/bin/python factory/scripts/spec_probe.py keys seldon.yaml dispatch.launchd_label`
- Came back: exit 1; the line reported: "seldon.yaml has no dispatch.launchd_label"
- At spec: exit 0. Where that is written: seldon SEL-019 (`seldon project new` declares and loads the launch agent); `seldon go` reports dispatch on only while it is loaded

### systems engineering documents: `projections_declared` is WARNING

- Ran (installed stage): `/opt/anaconda3/bin/python factory/scripts/spec_probe.py keys seldon.yaml docs.projections`
- Came back: exit 1; the line reported: "seldon.yaml has no docs.projections"
- At spec: exit 0. Where that is written: the operator, 2026-11-26 item A: "all projects require systems engineering documents" (docs/2026-11-26_operator_dictation_spec_check_catalog_names_roles.md); seldon AD-013-R2 (projections declared in docs.projections)

### seldon project: `seldon_verify` is WARNING

- Ran (operating stage): `seldon verify`
- Came back: exit 1; the line reported: "⚠ Blocks and waits      1 finding(s)"
- At spec: exit 0 is OK, 1 is WARNING, 2 is CRITICAL; OK is at spec. Where that is written: constitution section 14 (`seldon verify` after an edit to a tracked artifact); seldon verify's own exit codes

### seldon project: `seldon_yaml_project_new_blocks` is WARNING

- Ran (installed stage): `/opt/anaconda3/bin/python factory/scripts/spec_probe.py keys seldon.yaml environment.packages desktop_commit.scan.command decisions.repository`
- Came back: exit 1; the line reported: "seldon.yaml has no environment.packages, desktop_commit.scan.command, decisions.repository"
- At spec: exit 0. Where that is written: seldon SEL-019 (`seldon project new` writes environment and desktop_commit.scan); seldon AD-033-R13 (a project with no decisions block is reported, and project new declares one)

### squiddy graph (graphs/ai-readiness): `artifacts_match_spec` is CRITICAL

- Ran (installed stage): `/Users/brock/GitHub/squiddy/.venv/bin/squiddy init graphs/ai-readiness --check`
- Came back: exit 1; the line reported: "drifted      config.yaml"
- At spec: exit 0. Where that is written: squiddy K-001 (one spec file renders the graph; `squiddy init --check` reports drift between the spec and its artifacts)

## What factory does not know

Whether each finding is already known here, intended, or in hand. A WARNING is a requirement older repositories may predate or the operator's own hold (seldon AD-032 FC-08); it is reported, not lifted. Factory changes nothing in this repository; the spec check runs again at the start of every factory coordinator session, so a finding that is answered here drops off its next report.
