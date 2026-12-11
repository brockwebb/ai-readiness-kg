#!/usr/bin/env bash
. "$(dirname "$0")/check_protected_lib.sh"
# The write set of `cc_tasks/2026-12-11_AR-010_the_demo_stack_lands_on_main.md`, which carries
# AR-005 to AR-008 onto main by cherry-pick and adds nothing to the instrument: its own writes are
# `docs/evidence/ar010/landed.md`, this script and its RESULT. AR-008's assertions
# (scripts/check_protected_ar008.sh) are kept whole below, asserted against the commit the task
# branched from (`git merge-base HEAD main`, or AR010_BASE).
#
# AR-008's header, kept for the lines below it:
# The write set of `cc_tasks/2026-12-11_AR-008_all_sixteen_run_again_today_with_the_corrected_
# check.md`, which carries AR-005, AR-006 and AR-007 (scripts/check_protected_ar007.sh, whose
# assertions are kept whole below) and adds one run of all sixteen bodies and its table.
# AR-007's write set, as it described it:
#
#   * the cycle of record unchanged: `docs/reports/publication.yaml`, every `state/scan_*`
#     payload, every existing matrix under `docs/reports/`, the framework record;
#   * the instrument unchanged except the one collector this task changes
#     (`collectors/sitemap.py`) and the two keys it adds to `params.yaml` (`a5_discovery.
#     index_children_cap`, `index_max_depth`); rules, runner, model, publish, rederive unchanged;
#   * the event log, the corpus and `docs/reports/` only GROW. A file under `events/` that
#     existed at the base may be appended to (a withdrawal overlay goes on the shard its
#     Finding sits on) and must keep its base bytes as a prefix; nothing else is modified.
set -u
cd "$(dirname "$0")/.." || exit 2
fail=0
BASE="${AR010_BASE:-$(command git merge-base HEAD main)}"

moved_since() {   # paths modified, added or deleted since BASE, tracked or not
  { git diff --name-only "$BASE" -- "$@"; git ls-files --others --exclude-standard -- "$@"; } \
    | sed '/^$/d' | sort -u
}

# 1. Byte-identical outright.
for p in 'framework/' 'kg/' 'docs/reports/publication.yaml' 'reports/' \
         'assessment/harness/scan/rules/' \
         'assessment/harness/scan/runner.py' 'assessment/harness/scan/model.py' \
         'assessment/harness/scan/publish.py' 'assessment/harness/scan/rederive.py' \
         'assessment/instrument/' \
         'controls.yaml' 'dixie_evidence.yaml' 'seldon.yaml' 'CLAUDE.md' 'LICENSE' 'LICENSE-DATA'; do
  moved=$(moved_since "$p")
  if [ -n "$moved" ]; then
    echo "FAIL protected path moved: $p"; echo "$moved" | sed 's/^/       /'; fail=1
  fi
done
moved=$(moved_since 'assessment/harness/scan/collectors/' | grep -v '^assessment/harness/scan/collectors/sitemap.py$')
if [ -n "$moved" ]; then echo "FAIL a collector other than sitemap.py moved:"; echo "$moved" | sed 's/^/       /'; fail=1; fi
moved=$(moved_since 'state/' | grep -E '^state/scan_')
if [ -n "$moved" ]; then echo "FAIL a frame cycle payload moved:"; echo "$moved" | sed 's/^/       /'; fail=1; fi

# params.yaml: only lines ADDED, and only under a5_discovery's two new keys and their comment.
removed=$(git diff -U0 "$BASE" -- assessment/harness/scan/params.yaml | grep -E '^-[^-]' || true)
if [ -n "$removed" ]; then echo "FAIL params.yaml lost or changed a line:"; echo "$removed" | sed 's/^/       /'; fail=1; fi
added_keys=$(git diff -U0 "$BASE" -- assessment/harness/scan/params.yaml | grep -E '^\+\s+[a-z_]+:' | sed 's/^+ *//; s/:.*//' | sort -u | tr '\n' ' ')
if [ -n "$added_keys" ] && [ "$added_keys" != "index_children_cap index_max_depth " ]; then
  echo "FAIL params.yaml gained keys other than the two AR-007 adds: $added_keys"; fail=1
fi

# 2. Append-only trees: nothing existing deleted or renamed; an existing events shard may only grow.
for p in 'events/' 'corpus/' 'docs/reports/' 'state/'; do
  moved=$(git diff --name-only --diff-filter=DR "$BASE" -- "$p")
  if [ -n "$moved" ]; then
    echo "FAIL an existing file under $p was removed:"; echo "$moved" | sed 's/^/       /'; fail=1
  fi
done
for p in 'corpus/' 'docs/reports/' 'state/'; do
  moved=$(git diff --name-only --diff-filter=M "$BASE" -- "$p")
  if [ -n "$moved" ]; then
    echo "FAIL an existing file under $p was modified:"; echo "$moved" | sed 's/^/       /'; fail=1
  fi
done
while IFS= read -r f; do
  [ -z "$f" ] && continue
  n=$(git cat-file -s "$BASE:$f")
  if ! cmp -s <(git show "$BASE:$f") <(head -c "$n" "$f"); then
    echo "FAIL $f was edited, not appended to"; fail=1
  fi
done < <(git diff --name-only --diff-filter=M "$BASE" -- 'events/')

# 2b. AR-010 Part A step 2: no task file that exists at BASE is modified, deleted or renamed. The
#     dispatcher refuses such a branch (`spec_modified` / `foreign_spec_modified`), and the
#     task-file prefixes in section 3 would otherwise admit one.
moved=$(git diff --name-only --diff-filter=MDR "$BASE" -- 'cc_tasks/')
if [ -n "$moved" ]; then
  echo "FAIL an existing task file changed:"; echo "$moved" | sed 's/^/       /'; fail=1
fi

# 3. Every path that moved is on the list (a prefix ends in /).
ALLOWED=(
  # AR-005 and AR-006, carried (see scripts/check_protected_ar006.sh for each line's reason).
  'assessment/harness/scan/manners.py' 'assessment/harness/scan/run.py'
  'scripts/traffic_summary.py' 'scripts/friday_demo_build.py' 'scripts/check_protected_ar005.sh'
  'tests/test_traffic_summary.py' 'tests/test_friday_demo.py' 'tests/test_parallel_hosts.py'
  'demo/2026-12-11/'
  'events/cycle-spot_census_2026-12-10.jsonl' 'events/raw/'
  'corpus/evidence/scan/'
  'state/spot_census_2026-12-10'
  'docs/reports/scan_matrix_' 'docs/reports/generated/'
  'cc_tasks/2026-12-10_AR-005_'
  'docs/design/mcp_over_the_graph.md' 'docs/evidence/claims.yaml'
  'seldon_events.jsonl' 'tests/test_standing_guards.py'
  'assessment/harness/scan/errors.py' 'scripts/tag_requirements.py'
  'tests/test_agency_hosts_only.py' 'tests/test_scan_harness_v3.py' 'tests/test_scan_run_2.py'
  'docs/brief/E_architecture.md' 'scripts/check_protected_ar006.sh'
  'cc_tasks/2026-12-10_AR-006_'
  # AR-007: the collector and its two params, its test; the run of 2026-12-11 (payload, shard,
  # matrices: prefixes above and below); the withdrawal script and the shard it appends to
  # (above); the two tests that counted every withdrawal on the log, now scoped to their own
  # cycle; the tool map, regenerated for the collector's new version; this script; the RESULT.
  'assessment/harness/scan/collectors/sitemap.py' 'assessment/harness/scan/params.yaml'
  'tests/test_sitemap_index_followed.py' 'tests/test_resnapshot_rj4.py'
  'state/spot_census_2026-12-11' 'events/cycle-spot_census_2026-12-11.jsonl'
  'scripts/withdraw_dec10_census_a5_findings.py' 'docs/design/scan_tool_map.md'
  'scripts/check_protected_ar007.sh'
  'cc_tasks/2026-12-11_AR-007_'
  # AR-008: the run of all sixteen on 2026-12-11. Its payload, request log and traffic summary;
  # its events sit on the Census shard above (publish.shard_for), its matrices under
  # scan_matrix_, its bodies under corpus/evidence/scan/, its table and builder under
  # demo/2026-12-11/, the measured-cycle count in test_standing_guards.py (all above); this
  # script; the RESULT.
  'state/spot_multi_2026-12-11' 'scripts/check_protected_ar008.sh'
  'cc_tasks/2026-12-11_AR-008_'
  # AR-010: the commit map, this script, the RESULT. A task-file prefix here would also admit an
  # edit to that task's own file; section 2b refuses that before this list is read.
  'docs/evidence/ar010/' 'scripts/check_protected_ar010.sh'
  'cc_tasks/2026-12-11_AR-010_'
)
while IFS= read -r path; do
  [ -z "$path" ] && continue
  [ -L "$path" ] && ! git ls-files --error-unmatch -- "$path" >/dev/null 2>&1 && continue
  ok=0
  for a in "${ALLOWED[@]}"; do case "$path" in "$a"*) ok=1; break ;; esac; done
  if [ "$ok" = 0 ]; then echo "FAIL not in the write set: $path"; fail=1; fi
done < <(moved_since .)

if [ "$fail" = 0 ]; then echo "PROTECTED PATHS OK"; fi
exit "$fail"
