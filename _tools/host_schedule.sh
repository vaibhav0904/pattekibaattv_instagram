#!/bin/bash
# Puts the host's timetable (agent/SYNC.md section 1) into Hermes's scheduler. Safe to run again: it first removes
# every job named pkb-*, then adds them back.
# Last updated: 23 Dec 2026 · first version
#
# usage: bash _tools/host_schedule.sh [--scripts-only]
#   --scripts-only   only the plain scripts (pull, alarms, sender); no AI job is scheduled
# Every entry runs _tools/host_run.sh with no AI of Hermes's own around it (--no-agent), in India time.
set -u
export HOME=${HOME:-/home/node}
SCR="$HOME/.hermes/scripts"; mkdir -p "$SCR"
RUN="$HOME/pattekibaattv_instagram/_tools/host_run.sh"

hermes cron list 2>/dev/null | grep -o 'pkb-[a-z0-9-]*' | sort -u | while read -r n; do hermes cron remove "$n" >/dev/null 2>&1; done

add() {  # add <name> <schedule> <host_run args...>
  local name=$1 when=$2; shift 2
  local guard=""
  [ "$name" = "pkb-monthly" ] && guard='[ "$(TZ=Asia/Kolkata date -d tomorrow +%d)" = 01 ] || exit 0'
  printf '#!/bin/bash\n%s\nexec bash %s %s\n' "$guard" "$RUN" "$*" > "$SCR/$name.sh"
  chmod 700 "$SCR/$name.sh"
  hermes cron create "$when" --name "$name" --script "$name.sh" --no-agent --timezone Asia/Kolkata \
    --deliver local --catch-up off >/dev/null 2>&1 && echo "added $name ($when)" || echo "FAILED $name"
}

add pkb-morning  "0 8 * * *"        morning
add pkb-alarms   "5 7-23 * * *"     alarms
add pkb-send     "*/15 7-23 * * *"  send
if [ "${1:-}" != "--scripts-only" ]; then
  add pkb-daily      "30 8 * * *"     agent daily
  add pkb-early-read "45 8 * * *"     agent early-read
  add pkb-verdict    "50 8 * * *"     agent verdict
  add pkb-weekly     "0 9 * * 1"      agent weekly
  add pkb-pings-am   "0 10 * * *"     agent pings
  add pkb-readings   "0 12 * * 1,4"   agent readings
  add pkb-graph      "30 12 * * 1,4"  agent graph
  add pkb-pings-pm   "0 20 * * *"     agent pings
  add pkb-scouting   "0 21 * * 1"     agent scouting
  add pkb-nightly    "0 22 * * *"     agent nightly
  add pkb-monthly    "30 22 28-31 * *" agent monthly
fi
hermes cron list 2>/dev/null | grep -c 'pkb-' | sed 's/^/pkb jobs now: /'
