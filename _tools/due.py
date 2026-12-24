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

**A late 48-hour read is compared like with like** (review 8, R8-08: the live hit S182 was read at 86 hours, and its
views were set against the usual reel's 48-hour number). A reel whose 48-hour pull came more than 72 hours after
posting (inside LATEST, so the ledger keeps it) is printed with its age and the usual reel at that age: the median
views of the last 28 posted reels, each in its first pull at or after that age and at most 24 hours later. Fewer than
5 such reels: "not judged automatically", and the early read flags nothing for it (agent/jobs/early-read.md).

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
LATE_READ_H = 72   # a 48-hour read later than this is compared with the usual reel at its own age (R8-08)
MIN_USUAL = 5      # reels needed for a usual number at an age


def deadline(row):
    """The follow-up's deadline for a hit: 48 hours from the flag, the 48-hour pull (`pull_48h`). The one source for
    the early read, the nightly update and the week page (`_tools/week_page.py build` copies it; review 8, R7-09)."""
    return L.parse_time(row["pull_48h"]) + dt.timedelta(hours=48)


def usual_at(rows, pulls, hours, before):
    """(median views, reels used) of the last 28 posted reels at an age: each reel's first pull at or after `hours`
    after posting, and at most 24 hours later; only reels posted before `before`."""
    vals = []
    for r in sorted((r for r in rows if r.get("instagram_id") and L.parse_time(r["release_at"]) < before),
                    key=lambda r: r["release_at"])[::-1]:
        t0 = L.parse_time(r["release_at"])
        at = next(((t, x) for t, x, _ in pulls if t >= t0 + dt.timedelta(hours=hours)), None)
        if at and at[0] - t0 <= dt.timedelta(hours=hours + 24) and r["instagram_id"] in at[1]:
            vals.append(L.num(at[1][r["instagram_id"]].get("views")))
        if len(vals) == 28:
            break
    if not vals:
        return None, 0
    vals.sort()
    k = len(vals)
    return (vals[k // 2] if k % 2 else (vals[k // 2 - 1] + vals[k // 2]) / 2), k


def first_pull_after(pulls, t):
    for p in pulls:
        if p >= t:
            return p
    return None


def due(root, today):
    end = dt.datetime.combine(today, dt.time(23, 59))
    full = [x for x in L.load_pulls(root, today) if x[0] <= end]
    pulls = sorted(p for p, _, _ in full)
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
                words = r["film"] + (" (late: a pull was missed)" if due_late else "")
                age = (p - L.parse_time(r["release_at"])).total_seconds() / 3600
                if KEY[name] == "48h" and age > LATE_READ_H:
                    u, n = usual_at(rows, full, age, L.parse_time(r["release_at"]))
                    words += (f" (read at {age:.0f} h, not 48: compare with the usual reel at {age:.0f} h, "
                              f"{u:,.0f} views from {n} reels, never with the 48-hour usual)" if n >= MIN_USUAL else
                              f" (read at {age:.0f} h, not 48: not judged automatically, only {n} reels have a number at "
                              f"that age; no hit flag, the nightly says so)")
                now_due.append(words)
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
        until = deadline(r)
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
