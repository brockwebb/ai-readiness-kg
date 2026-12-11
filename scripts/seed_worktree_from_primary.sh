#!/bin/bash
# seed_worktree_from_primary.sh — copy the primary checkout's gitignored inputs into the tree this
# runs in, so a gate run there is red only for code, never for want of data.
# Task: cc_tasks/2026-12-11_AR-009_a_branch_with_no_check_line_is_still_gated_and_the_three_stranded_tasks_are_closed.md Part A.
#
# WHY. `seldon.yaml dispatch.gate_command` is run by the merge round in the task's worktree (seldon
# `commands/dispatch_worktree.py::_gate`). A dispatched worktree has only tracked files and the
# `dispatch.worktree_links`; the suite also reads corpus binaries, `state/substrate_md`, the corpus
# index and more, which are gitignored. Unseeded, the fast tier goes red on data, not code: AR-006's
# first gate (`tests/test_requirements.py`: `corpus/pilot/aidrin-hiniduma-2024.pdf is not on disk`)
# and AR-009's control run (`logs/ar009_unseeded_gate_fast.log`).
#
# PRIOR ART. `scripts/jobs/airkg_daily_suite.sh`, which seeds its own worktree from the same list
# (`git ls-files --others --ignored --exclude-standard --directory` in the checkout) less the same
# exclusions. SEED_EXCLUDE below is that job's value, character for character;
# `tests/test_merge_gate_declared.py` fails if the two drift.
#
# HOW IT DIFFERS FROM THE DAILY JOB, AND WHY.
#   * Copy with `--ignore-existing`, never `--delete`: the tree is a session's worktree, and what the
#     session wrote there (ignored or not) is its record; the gate must not overwrite or remove it.
#   * A path whose destination, or any directory above it inside the tree, is a symlink is skipped:
#     those are `dispatch.worktree_links`, which point INTO the primary. Copying through one would
#     write into the primary checkout, the thing a worktree gate exists not to do.
#   * Run in the primary itself (a gate by hand there), it has nothing to seed and says so.
#
# The primary's path comes from SELDON_PRIMARY_CHECKOUT, which Seldon's gate runner sets on every
# gate it runs (`gate_plan.run`, `WT.PRIMARY_CHECKOUT_ENV`). Missing, this stops with exit 2.
set -u

SEED_EXCLUDE='^(logs/|\.seldon/|\.claude/|handoffs/|tmp/|\.venv/|venv/|env/|ENV/|\.env$|\.worktrees/|.*__pycache__/|\.pytest_cache/|\.mypy_cache/|\.ruff_cache/|\.hypothesis/|htmlcov/|build/|dist/|.*\.egg-info/|.*\.log$|.*\.DS_Store$|\.vscode/|\.idea/|.*\.sw[po]$|state/evidence_staging/)'

say() { echo "seed: $*"; }

PRIMARY="${SELDON_PRIMARY_CHECKOUT:-}"
if [ -z "$PRIMARY" ]; then
  say "FAILED: SELDON_PRIMARY_CHECKOUT is not set (Seldon's gate runner sets it; by hand, export it to the primary checkout's path)"
  exit 2
fi
if [ ! -d "$PRIMARY" ]; then
  say "FAILED: SELDON_PRIMARY_CHECKOUT=$PRIMARY is not a directory"
  exit 2
fi

TREE="$(git rev-parse --show-toplevel)" || { say "FAILED: not inside a git work tree"; exit 2; }
PRIMARY="$(cd "$PRIMARY" && pwd -P)"
TREE="$(cd "$TREE" && pwd -P)"
if [ "$PRIMARY" = "$TREE" ]; then
  say "this tree is the primary checkout; nothing to seed"
  exit 0
fi

# True when $1 (tree-relative) or any directory above it inside the tree is a symlink.
through_link() {
  local p="$1"
  p="${p%/}"
  while [ -n "$p" ] && [ "$p" != "." ]; do
    [ -L "$TREE/$p" ] && return 0
    case "$p" in */*) p="${p%/*}" ;; *) p="" ;; esac
  done
  return 1
}

list="$(cd "$PRIMARY" && git ls-files --others --ignored --exclude-standard --directory)" \
  || { say "FAILED: could not list the ignored paths of $PRIMARY"; exit 2; }

seeded=0; linked=0
while IFS= read -r rel; do
  [ -z "$rel" ] && continue
  printf '%s\n' "$rel" | grep -Eq "$SEED_EXCLUDE" && continue
  # `--directory` lists an ignored directory with a trailing slash; the paths built below add their own.
  rel="${rel%/}"
  if through_link "$rel"; then
    linked=$((linked + 1))
    continue
  fi
  src="$PRIMARY/$rel"; dst="$TREE/$rel"
  mkdir -p "$(dirname "$dst")" || { say "FAILED: mkdir for $rel"; exit 2; }
  if [ -d "$src" ]; then
    # A link nested below a seeded directory is left alone too: rsync would replace it with a
    # directory (or write through it), so each one is excluded by its anchored path.
    excludes=()
    if [ -d "$dst" ]; then
      while IFS= read -r l; do
        [ -n "$l" ] && excludes+=("--exclude=/${l#"$dst"/}")
      done < <(find "$dst" -mindepth 1 -type l 2>/dev/null)
    fi
    linked=$((linked + ${#excludes[@]}))
    /usr/bin/rsync -a --ignore-existing ${excludes[@]+"${excludes[@]}"} "$src/" "$dst/" \
      || { say "FAILED: seed $rel"; exit 2; }
  else
    /usr/bin/rsync -a --ignore-existing "$src" "$dst" || { say "FAILED: seed $rel"; exit 2; }
  fi
  seeded=$((seeded + 1))
done <<< "$list"

say "$seeded ignored path(s) seeded from $PRIMARY into $TREE; $linked left to their worktree links"
exit 0
