"""Which reels are due today, for the 48-hour read, the 7-day verdict and the 28-day check, worked out by script so
the agent never picks them by hand (first live run, 23 Dec 2026: the early read flagged seven reels whose 48 hours
had passed weeks before, and the verdict job wrote a verdict for a test reel that was never posted).

Usage (from the folder root):
  python -I _tools/due.py --today 2026-12-23 [--root <folder>]

A reel is due at a mark (48 hours, 7 days, 28 days) on the day of the first pull taken at or after its post time
plus that mark (agent/jobs/early-read.md and verdict.md: "at the first pull ... after"). Only reels in the ledger
that were posted (status released or confirmed, with a release time) count; a test reel never posted is never due.
A failed pull leaves no pull folder, so the next pull that happens is the first after the mark and the reel is
due then, late (the job says so). Each reel is due once per mark, on one day only.
Prints one line per job: the films due, or "none". It only reads.
"""
import argparse
import datetime as dt
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledger as L  # noqa: E402

MARKS = [("early-read (48 hours)", dt.timedelta(hours=48)),
         ("verdict (7 days)", dt.timedelta(days=7)),
         ("28-day check", dt.timedelta(days=28))]


def first_pull_after(pulls, t):
    for p in pulls:
        if p >= t:
            return p
    return None


def due(root, today):
    end = dt.datetime.combine(today, dt.time(23, 59))
    pulls = sorted(p for p, _, _ in L.load_pulls(root, today) if p <= end)
    rows = [r for r in L.Ledger(root).rows if r.get("status") in ("released", "confirmed") and r.get("release_at")
            and r.get("tags_source") != "judgement"]  # a post this system did not make is never judged (case R94)
    out = []
    for name, mark in MARKS:
        now_due = []
        for r in sorted(rows, key=lambda r: r["release_at"]):
            p = first_pull_after(pulls, L.parse_time(r["release_at"]) + mark)
            if p is None:
                continue
            if p.date() == today:
                due_late = p - (L.parse_time(r["release_at"]) + mark) > dt.timedelta(hours=24)
                now_due.append(r["film"] + (" (late: a pull was missed)" if due_late else ""))
        out.append((name, now_due))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--today", required=True)
    a = ap.parse_args(argv)
    for name, now_due in due(a.root, dt.date.fromisoformat(a.today)):
        print(f"{name}: " + (", ".join(now_due) if now_due else "none"))


if __name__ == "__main__":
    main()
