"""Which reels are due today, for the 48-hour read, the 7-day verdict and the 28-day check, worked out by script so
the agent never picks them by hand (first live run, 23 Dec 2026: the early read flagged seven reels whose 48 hours
had passed weeks before, and the verdict job wrote a verdict for a test reel that was never posted).

Usage (from the folder root):
  python -I _tools/due.py --today 2026-12-23 [--root <folder>]

A reel is due at a mark (48 hours, 7 days, 28 days) on the day of the first pull taken at or after its post time
plus that mark (agent/jobs/early-read.md and verdict.md: "at the first pull ... after"). Only reels in the ledger
that were posted (status released or confirmed, with a release time) count; a test reel never posted is never due.
A failed pull leaves no pull folder, so the next pull that happens is the first after the mark and the reel is
due then, late (the job says so). Each reel is due once per mark, on one day only. A reel whose first pull after a
mark came later than the ledger accepts for that mark (96 hours after posting for 48 hours, 240 for 7 days, 840 for
28 days: `ledger.py` LATEST) is never due at it: the number is blank, and lifetime views are not a 48-hour read
(review 7, R7-06: reels posted weeks before the first pull). A reel with no 7-day number is never due for the
28-day check, which compares the two.
Prints one line per job: the films due, or "none". It only reads.

The last line, "follow-up (48 hours from the flag)", is for the early-read job and the nightly update (story E6;
week/SWAP.md): for each hit (`hit` = yes; flagged at its 48-hour pull), whether a follow-up was made in time (a
`made` event with `follow_up_of` naming the hit, by the flag plus 48 hours), is still waiting (with its deadline),
or was not made in time: then the request lapses and nothing is bumped. `--now "YYYY-MM-DD HH:MM"` (default: the end
of --today) is the moment it is judged at.
"""
import argparse
import datetime as dt
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledger as L  # noqa: E402
import events as E  # noqa: E402

MARKS = [("early-read (48 hours)", dt.timedelta(hours=48)),
         ("verdict (7 days)", dt.timedelta(days=7)),
         ("28-day check", dt.timedelta(days=28))]
KEY = {"early-read (48 hours)": "48h", "verdict (7 days)": "7d", "28-day check": "28d"}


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
            if p - L.parse_time(r["release_at"]) > dt.timedelta(hours=L.LATEST[KEY[name]]):
                # the first pull came too late to stand for this mark: the ledger leaves its number blank, and a
                # reel posted weeks before the first pull is never read as a 48-hour hit (review 7, R7-06)
                continue
            if KEY[name] == "28d" and not r.get("views_7d"):
                continue  # the 28-day check compares with the 7-day number; a reel with none has nothing to compare
            if p.date() == today:
                due_late = p - (L.parse_time(r["release_at"]) + mark) > dt.timedelta(hours=24)
                now_due.append(r["film"] + (" (late: a pull was missed)" if due_late else ""))
        out.append((name, now_due))
    return out


def followups(root, now):
    """[(hit, words)] for every hit flagged by `now` (story E6)."""
    made = {}
    for e in E.read_all(root)[0]:
        if e.get("type") == "made" and e.get("follow_up_of") and L.parse_time(e["at"]) <= now:
            made.setdefault(e["follow_up_of"], (L.parse_time(e["at"]), e["film"]))
    out = []
    for r in L.Ledger(root).rows:
        if r.get("hit") != "yes" or not r.get("pull_48h") or L.parse_time(r["pull_48h"]) > now:
            continue
        flag = L.parse_time(r["pull_48h"])
        until = flag + dt.timedelta(hours=48)
        m = made.get(r["film"])
        if m and m[0] <= until:
            out.append((r["film"], f"made in time ({m[1]} made {m[0]:%Y-%m-%d %H:%M}, by {until:%Y-%m-%d %H:%M})"))
        elif now < until:
            out.append((r["film"], f"waiting: to be made by {until:%Y-%m-%d %H:%M}, 48 hours from the flag ({flag:%Y-%m-%d %H:%M})"))
        else:
            out.append((r["film"], f"follow-up not made in time (flagged {flag:%Y-%m-%d %H:%M}, 48 hours passed "
                                   f"{until:%Y-%m-%d %H:%M}"
                                   + (f"; {m[1]} came at {m[0]:%Y-%m-%d %H:%M}, too late" if m else "")
                                   + "): the request lapses, nothing is bumped"))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--today", required=True)
    ap.add_argument("--now", help="the moment the follow-ups are judged at (default: the end of --today)")
    a = ap.parse_args(argv)
    today = dt.date.fromisoformat(a.today)
    for name, now_due in due(a.root, today):
        print(f"{name}: " + (", ".join(now_due) if now_due else "none"))
    now = L.parse_time(a.now) if a.now else dt.datetime.combine(today, dt.time(23, 59))
    fu = followups(a.root, now)
    print("follow-up (48 hours from the flag): " + ("; ".join(f"{h} {w}" for h, w in fu) if fu else "none"))


if __name__ == "__main__":
    main()
