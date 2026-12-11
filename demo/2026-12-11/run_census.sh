#!/usr/bin/env bash
# Run the readiness diagnostic on census.gov, by hand, and show what it cost the website.
#
#   bash demo/2026-12-11/run_census.sh
#
# One line, no arguments. It does not publish, project or commit, and it does not need Neo4j.
#
# What it does, for the maintainer (cc_tasks/2026-12-10_AR-005_friday_demo_pack_traffic_summary_
# census_run_and_the_demo_folder.md Part B):
#   1. prints the clock;
#   2. runs `assessment/harness/scan/run.py --target CENSUS` (the spot cycle of
#      cc_tasks/2026-09-19_spot_scan_RESULT.md section 0), naming this task as the order it
#      fulfils, and picking DD-041's rerun letter itself when today's spot already exists. The
#      manners are the runner's own: control fixtures first, robots.txt first, the standing gap
#      per host, the declared User-Agent;
#      Since AR-006 (cc_tasks/2026-12-10_AR-006_the_demo_run_stays_on_census_hosts_and_the_
#      demo_pack_reaches_main.md Part B) it always passes `--agency-hosts-only`: the run
#      contacts Census's own hosts (the frame's site key census.gov) and loopback, nothing
#      else; a check whose evidence is elsewhere is recorded "not run", never a fail;
#   3. prints the clock and the elapsed time, then `scripts/traffic_summary.py` for the run,
#      then the comparison against the homepage baseline (a HAR at homepage.har when the
#      operator has dropped one there, otherwise homepage_baseline.traffic.json).
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../.." && pwd)"
cd "$REPO" || exit 2
# The interpreter that carries the harness's dependencies (CLAUDE.md "Commands").
PY="${AIRKG_PYTHON:-/opt/anaconda3/bin/python3}"
# The order a run names as the one it fulfils. AR-007 (the sitemap check follows a sitemap
# index; Census run again on 2026-12-11) is the newest order for this run; AR-006 was before it.
TASK="cc_tasks/2026-12-11_AR-007_the_sitemap_check_follows_a_sitemap_index_and_census_is_run_again_today.md"
mkdir -p logs

# The runner names a spot by the UTC day and refuses a second one that day without a letter.
DAY="$(date -u +%Y-%m-%d)"
BASE="state/spot_census_${DAY}"
RERUN=""
if [ -e "${BASE}.json" ]; then
  for l in b c d e f g h i j k l m n o p q r s t u v w x y z; do
    if [ ! -e "${BASE}${l}.json" ]; then RERUN="$l"; break; fi
  done
  if [ -z "$RERUN" ]; then echo "Too many runs today. Nothing was started."; exit 2; fi
fi
CYCLE="spot_census_${DAY}${RERUN}"
LOG="logs/run_census_${CYCLE}.log"

START=$(date +%s)
echo "Started:  $(date '+%H:%M:%S %Z, %A %d %B %Y')"
echo "Running the readiness diagnostic on census.gov. Checks run first on this computer,"
echo "then on census.gov at one request per second at most. Full log: ${LOG}"
echo

# The runner's progress lines are shown; its closing JSON summary goes to the log only (it
# begins with a line that is a lone "{"). Unbuffered, so a line appears when it is printed and
# not when a pipe's buffer fills (the 2026-12-10 dry run showed nothing for minutes without it).
PYTHONUNBUFFERED=1 "$PY" assessment/harness/scan/run.py --target CENSUS --agency-hosts-only --task "$TASK" \
    ${RERUN:+--rerun "$RERUN"} 2>&1 \
  | tee "$LOG" | awk '/^\{$/{quiet=1} !quiet{print; fflush()}'
RC=${PIPESTATUS[0]}

END=$(date +%s)
ELAPSED=$((END - START))
echo
echo "Finished: $(date '+%H:%M:%S %Z')"
echo "Elapsed:  $((ELAPSED / 60)) min $((ELAPSED % 60)) s (from start, including the checks run on this computer first)"
if [ "$RC" -ne 0 ]; then
  echo "The run stopped with an error (exit $RC). See ${LOG}. Use dry_run_output.txt instead."
  exit "$RC"
fi
echo

"$PY" scripts/traffic_summary.py --from "state/${CYCLE}.json" || exit $?
echo

if [ -f "$HERE/homepage.har" ]; then
  "$PY" scripts/traffic_summary.py --har "$HERE/homepage.har" \
      --out "$HERE/homepage.traffic.json" > /dev/null || exit $?
  BASELINE="$HERE/homepage.traffic.json"
else
  BASELINE="$HERE/homepage_baseline.traffic.json"
fi
echo "One visit to the homepage, against one run of the diagnostic:"
echo
"$PY" scripts/traffic_summary.py --compare "$BASELINE" "state/${CYCLE}.traffic.json"

# AR-006 Part B step 4: the last lines are the hosts this run contacted, read from the run's own
# request log, so the room sees the list. Loopback (this computer's own checks) is not on it:
# those run against a test server here and send nothing out.
echo
echo "Websites this run contacted:"
"$PY" -c 'import json,sys
d = json.load(open(sys.argv[1]))
for h, n in sorted(d["requests_by_host"].items()):
    print(f"  {h}  ({n} requests)")' "state/${CYCLE}.traffic.json"
