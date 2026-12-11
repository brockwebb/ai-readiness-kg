#!/usr/bin/env bash
. "$(dirname "$0")/check_protected_lib.sh"
# Protected paths for `cc_tasks/2026-12-11_AR-009_a_branch_with_no_check_line_is_still_gated_and_the_three_stranded_tasks_are_closed.md`.
#
# AR-009 changes no check, rule, run or result ("What NOT to do"). Its write set is one config key,
# the seed script that key runs, one test file, two docs, its RESULT, this script, and the event
# log lines its graph writes appended. Asserted against the commit the task branched from
# (`git merge-base HEAD main`, or AR009_BASE). The AR-005..AR-008 stack is on main already
# (AR-010), so the per-task chain of earlier checks has nothing of this branch's to cover.
set -u
BASE="${AR009_BASE:-$(command git merge-base HEAD main)}"
fail=0
say() { echo "$*"; }

# 1. Every path that changed is on the list.
ALLOWED=(
  'seldon.yaml'
  'seldon_events.jsonl'
  'scripts/seed_worktree_from_primary.sh'
  'scripts/check_protected_ar009.sh'
  'tests/test_merge_gate_declared.py'
  'docs/adopt/writing_a_task_file.md'
  'docs/evidence/ar009/landed.md'
  'cc_tasks/2026-12-11_AR-009_a_branch_with_no_check_line_is_still_gated_and_the_three_stranded_tasks_are_closed_RESULT.md'
)
while IFS=$'\t' read -r status path rest; do
  [ -z "$path" ] && continue
  ok=0
  for a in "${ALLOWED[@]}"; do [ "$path" = "$a" ] && ok=1; done
  if [ $ok -eq 0 ]; then say "FAIL off-list path ($status): $path"; fail=1; fi
  case "$status" in A|M) ;; *) say "FAIL $path is $status, not added or modified"; fail=1 ;; esac
done < <(command git diff --name-status "$BASE" HEAD)

# 2. seldon.yaml: only lines ADDED, all inside the dispatch block's gate_command key and its comment.
removed="$(command git diff -U0 "$BASE" HEAD -- seldon.yaml | grep -E '^-[^-]' || true)"
[ -n "$removed" ] && { say "FAIL seldon.yaml lost lines:"; say "$removed"; fail=1; }
added="$(command git diff -U0 "$BASE" HEAD -- seldon.yaml | grep -E '^\+[^+]' | grep -Ev '^\+  #|^\+  gate_command: ' || true)"
[ -n "$added" ] && { say "FAIL seldon.yaml added lines other than gate_command and its comment:"; say "$added"; fail=1; }

# 3. The event log only grows: the base bytes are a prefix of HEAD's.
base_len="$(command git show "$BASE:seldon_events.jsonl" | wc -c | tr -d ' ')"
if ! cmp -s <(command git show "$BASE:seldon_events.jsonl") <(command git show "HEAD:seldon_events.jsonl" | head -c "$base_len"); then
  say "FAIL seldon_events.jsonl: the base bytes are not a prefix of HEAD's"; fail=1
fi

if [ $fail -eq 0 ]; then say "PROTECTED PATHS OK (base $BASE)"; fi
exit $fail
