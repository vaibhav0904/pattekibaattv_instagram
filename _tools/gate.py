"""The gate in front of every hosted job: the pause switch and the monthly spending limit (REQ-101, REQ-109).

Usage: python -I _tools/gate.py <job> [--root <folder>] [--now "YYYY-MM-DD HH:MM"]
  <job> is morning, alarms, send, or the name of a job in agent/jobs/ (daily, verdict, weekly, nightly, ...).
Prints "run" and exits 0, or "skip: <why>" and exits 1. A skipped job also leaves one note on the `nightly` channel
of the outbox (once a day per job), so the nightly update tells the founder what did not run and why.

While a `PAUSE` file is in the folder, or this month's spend has reached the limit (COST_LIMIT_USD, set on the host;
reports/costs.csv), only the pull (`morning`), the alarm check, the chat link and the nightly update run.
"""
import argparse
import csv
import datetime as dt
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import outbox as O  # noqa: E402

ALLOWED = {"morning", "alarms", "send", "nightly"}
SAYS = {"daily": "the morning topic and trending job", "early-read": "the check 2 days after posting",
        "verdict": "the check 7 days after posting", "weekly": "the weekly review", "monthly": "the monthly review",
        "pings": "the list of what waits for your yes", "readings": "the reading of reel numbers", "graph": "the reading of the graphs",
        "scouting": "the Monday scouting", "questions": "answering a question", "change-notice": "a change notice"}


def limit():
    """The monthly limit in dollars the founder approved; 0 until he approves one (REQ-109)."""
    try:
        return float(os.environ.get("COST_LIMIT_USD", "0"))
    except ValueError:
        return 0.0


def month_spend(root, day):
    """What reports/costs.csv holds for the month of `day` (YYYY-MM-DD)."""
    cp = os.path.join(root, "reports", "costs.csv")
    if not os.path.exists(cp):
        return 0.0
    return round(sum(float(x["usd"]) for x in csv.DictReader(open(cp, encoding="utf-8")) if x["when"][:7] == day[:7]), 2)


def check(root, job, now):
    """(True, "") when the job may run, else (False, the reason in plain words)."""
    if job in ALLOWED:
        return True, ""
    if os.path.exists(os.path.join(root, "PAUSE")):
        return False, "the pause switch is on (a PAUSE file is in the folder)"
    lim, spent = limit(), month_spend(root, now.strftime("%Y-%m-%d"))
    if lim > 0 and spent >= lim:
        return False, f"this month's spending has reached the limit (${spent:.2f} of ${lim:.2f})"
    return True, ""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("job")
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--now")
    a = ap.parse_args()
    now = dt.datetime.strptime(a.now, "%Y-%m-%d %H:%M") if a.now else dt.datetime.now(
        dt.timezone(dt.timedelta(hours=5, minutes=30))).replace(tzinfo=None, second=0, microsecond=0)
    ok, why = check(a.root, a.job, now)
    if ok:
        print("run")
        return 0
    what = SAYS.get(a.job, a.job)
    head = f"Postponed: {what} did not run on {now:%a %d %b}"
    text = (f"{head}\n\nWhat happened: {what.capitalize()} was due on {now:%a %d %b} and did not run, because {why}. "
            f"It is not lost; it waits until the cause is gone.\n\n"
            f"Why it matters: While this lasts, only the morning numbers from Instagram, the nightly update and the alarm "
            f"checks run. No new topics, checks of reels or reviews are made, so nothing new is learned.\n\n"
            f"What it is based on: {why}.\n\n"
            + ("What you need to do: nothing if you switched the pause on yourself. To end it, ask Claude in the project chat to remove it."
               if "pause" in why else
               "What you need to do: nothing, or raise the monthly limit by telling Claude in the project chat."))
    if not any(r["text"] == text and r["when"][:10] == now.strftime("%Y-%m-%d") for r in O.rows(a.root)):
        O.add(a.root, now, "update", "nightly", text)
    print("skip: " + why)
    return 1


if __name__ == "__main__":
    sys.exit(main())
