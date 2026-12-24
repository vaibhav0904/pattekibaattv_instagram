#!/bin/bash
# Host rehearsal (Phase C step 7): one case's jobs run by Hermes in a fresh sandbox, with one model.
# Last updated: 23 Dec 2026 · --reasoning none: with any thinking level Sarvam rejects Hermes's second request (duplicate reasoning_content) · first version
#
# usage: bash tests/host_rehearsal.sh <label> <YYYY-MM-DD> <HH:MM> <model> <job[@HH:MM]>...
#   e.g. bash tests/host_rehearsal.sh r01-105b 2030-01-07 08:00 sarvam-105b daily nightly@22:00
# What it does, as the live host would:
#   1. builds the sandbox at the moment (tests/agent_sandbox.py), in ~/reh/<label>;
#   2. the 08:00 cron: replays the day's held pull, then ledger fill and the scoreboard;
#   3. each job: a fresh Hermes run (no memory, one query) told the pretend time and the job file;
#   4. logs each run to ~/reh/<label>.<job>.log and the wall time to ~/reh/<label>.times.
# Instagram is never called: the pull is replayed. Messages only reach the sandbox's outbox.
set -u
REPO="$(cd "$(dirname "$0")/.." && pwd)"
LABEL=$1; DAY=$2; TIME=$3; MODEL=$4; shift 4
OUT="$HOME/reh"; SB="$OUT/$LABEL"
mkdir -p "$OUT"
rm -rf "${SB:?}" "${SB:?}.case" "${OUT:?}/$LABEL".*.log "${OUT:?}/$LABEL.times"
python3 -X utf8 -I "$REPO/tests/agent_sandbox.py" "$SB" "$DAY" --time "$TIME" || exit 1

if [ -d "$SB.case/pulls/$DAY" ] && [ ! -d "$SB/data/pulls/$DAY" ]; then
  ( cd "$SB" && python3 -X utf8 -I _tools/pull_instagram.py --root . --replay "$SB.case/pulls/$DAY" --now "$DAY 08:00" \
    && python3 -X utf8 -I _tools/ledger.py fill --today "$DAY" \
    && python3 -X utf8 -I _tools/build_scoreboard.py --today "$DAY" ) > "$OUT/$LABEL.cron.log" 2>&1
  echo "cron exit $?" >> "$OUT/$LABEL.cron.log"
fi

for spec in "$@"; do
  JOB=${spec%@*}; AT=$TIME; [ "$spec" != "$JOB" ] && AT=${spec#*@}
  P="$OUT/$LABEL.$JOB.prompt"
  cat > "$P" <<EOF
You are the hosted agent of the Patte Ki Baat Instagram system, running one scheduled job.
Your folder is the current directory ($SB). The pretend time now is $DAY $AT (India time). Wherever a script takes --today or --now, give that date and time; never use the real clock.
First read AGENTS.md and do its "start of every run". Then carry out agent/jobs/$JOB.md exactly, for this moment, step by step, running the scripts it names.
Rules: work only inside this folder. Never contact Instagram. Read the outside sources the job lists only if you can reach them; if not, say so. Never send a message yourself: every message goes through _tools/outbox.py as the job says. Never run git push. Never write outside the files the job lists under Writes.
The 08:00 scripts (pull, ledger fill, apply-events, scoreboard) have already run: do not run them again; read what they wrote. If something is missing or empty, say so in what you write and carry on; never stop before the job's Writes are written. Write the job's main file first, then improve it if steps remain. Every page you write starts with its title line and then a line 'Last updated: <date> · <what changed>'; each numbered part appears once. Before finishing, run python3 -X utf8 -I _tools/check_folder.py and fix anything it names in a file you wrote. Read nothing outside this folder. Every message you write for the founder (through _tools/outbox.py) follows reports/PLAIN.md: it stands alone, in plain words, names each reel by number and title, compares each number in words, and ends with what he must do.
When finished, reply with: the files you changed, the outbox rows you added, and anything that failed.
EOF
  START=$(date +%s)
  ( cd "$SB" && timeout 1500 hermes chat --oneshot --query-file "$P" -m "$MODEL" --provider custom:Sarvam --reasoning none --yolo --max-turns 150 ) > "$OUT/$LABEL.$JOB.log" 2>&1
  echo "$JOB exit=$? seconds=$(( $(date +%s) - START ))" >> "$OUT/$LABEL.times"
done
cat "$OUT/$LABEL.times"
