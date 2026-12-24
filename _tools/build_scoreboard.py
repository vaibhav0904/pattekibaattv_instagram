"""Rebuild scoreboard/NOW.md from data/ledger.csv, data/followers_history.csv and the latest pull.

Usage: python -I _tools/build_scoreboard.py [--today 2026-12-21] [--root <folder>]
Definitions: scoreboard/GOAL.md ("Definitions used on the scoreboard"). Milestones are read from that page.
"""
import argparse
import csv
import datetime as dt
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledger as L  # noqa: E402

MONTHS = {m: i + 1 for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}


def milestones(root):
    text = open(os.path.join(root, "scoreboard", "GOAL.md"), encoding="utf-8").read()
    out = []
    for name, d, mon, y, target in re.findall(r"^\| (Month \d+) \| (\d+) (\w{3}) (\d{4}) \| ([\d,]+) \|", text, re.M):
        out.append((name, dt.date(int(y), MONTHS[mon], int(d)), int(target.replace(",", ""))))
    start = re.search(r"Counted from the start date, (\d+) (\w{3}) \w* ?(\d{4})", text)
    start = dt.date(int(start.group(3)), MONTHS[start.group(2)], int(start.group(1))) if start else None
    return start, out


def followers(root, today):
    path = os.path.join(root, "data", "followers_history.csv")
    rows = [(dt.date.fromisoformat(r["date"]), int(r["followers"]))
            for r in csv.DictReader(open(path, encoding="utf-8"))]
    rows = sorted(x for x in rows if x[0] <= today)
    return rows


def build(root, today):
    led = L.Ledger(root)
    posted = [r for r in led.rows if r["status"] in ("confirmed", "released") and r["release_at"]
              and dt.date.fromisoformat(r["release_at"][:10]) <= today]
    hist = followers(root, today)
    if not hist:
        raise SystemExit("build_scoreboard: no follower numbers up to " + today.isoformat())
    f_date, f_now = hist[-1]
    week_ago = [x for x in hist if x[0] <= today - dt.timedelta(days=7)]
    per_day = (f_now - week_ago[-1][1]) / max((f_date - week_ago[-1][0]).days, 1) if week_ago else None

    with7 = sorted([r for r in posted if r["views_7d"]], key=lambda r: r["release_at"])[-28:]
    usual = L.usual_reel(posted)
    v7 = sum(L.num(r["views_7d"]) for r in with7)
    fol28 = sum(L.num(r["follows"]) for r in with7)
    ss28 = sum(L.num(r["shares_7d"]) + L.num(r["saves_7d"]) for r in with7)
    fol_all = sum(L.num(r["follows"]) for r in posted)
    pulls = L.load_pulls(root, today)
    views_all = sum(L.num(x.get("views")) for x in pulls[-1][1].values()) if pulls else 0
    last_pull = pulls[-1][0] if pulls else None

    start, ms = milestones(root)
    nxt = next(((n, d, t) for n, d, t in ms if d >= today), None)
    lines = []
    if nxt:
        n, d, t = nxt
        days_left = (d - today).days
        need = (t - f_now) / max(days_left, 1)
        lines.append(f"| Next milestone | {n}: {t:,} followers by {d:%d %b %Y} ({days_left} days) |")
        lines.append(f"| Needed per day | {need:,.1f} new followers a day, from today |")
        if per_day is not None:
            pace = "on pace" if per_day >= need else f"behind: {per_day:.1f} a day against {need:,.1f} needed"
            lines.append(f"| Pace | {pace} |")
    missed = [(n, d, t) for n, d, t in ms if d < today]
    check = ""
    for n, d, t in missed:
        at = [x for x in hist if x[0] <= d]
        if at and at[-1][1] < t / 2:
            check = (f"\n**Checkpoint:** {n} was missed by more than half ({at[-1][1]:,} against {t:,}). "
                     "Stop and rethink the lane before going on (`GOAL.md`). The decision is the founder's.\n")

    stale = ""
    if last_pull and (today - last_pull.date()).days >= 1 and last_pull.date() != today:
        stale = f"\n**Note:** no pull today. The newest pull is from {last_pull:%d %b %Y %H:%M}.\n"

    text = f"""# Where we stand

Last updated: {today:%d %b %Y} · rebuilt by `_tools/build_scoreboard.py`; do not edit by hand

Followers from `data/followers_history.csv` ({f_date:%d %b %Y}); reels from `data/ledger.csv`; views from the pull of {last_pull:%d %b %Y %H:%M}. Definitions: `GOAL.md`.
{stale}{check}
## The page

| | |
|---|---|
| Followers | **{f_now:,}** |
| New followers a day (last 7 days) | {"not enough history" if per_day is None else f"{per_day:.1f}"} |
| Reels posted | {len(posted)} |
| Followers per reel | {f_now / max(len(posted), 1):.2f} |
| Total views (all reels, latest pull) | {views_all:,.0f} |
{chr(10).join(lines)}

## The usual reel (last {len(with7)} reels with 7-day numbers)

| | |
|---|---|
| Usual reel (median 7-day views) | {"none yet" if usual is None else f"{usual:,.0f}"} |
| Follows per 1,000 views | {fol28 / v7 * 1000 if v7 else 0:.2f} |
| Sends + saves per 1,000 views | {ss28 / v7 * 1000 if v7 else 0:.2f} |
| All time: follows read ÷ all views × 1,000 | {fol_all / views_all * 1000 if views_all else 0:.2f} |

## Goal

100,000 followers by December 2027 (`GOAL.md`). About 137 new followers per reel are needed; today it is {f_now / max(len(posted), 1):.2f}.
"""
    path = os.path.join(root, "scoreboard", "NOW.md")
    open(path, "w", encoding="utf-8", newline="\n").write(text)
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--today", default=dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30))).date().isoformat())
    a = ap.parse_args()
    print(build(a.root, dt.date.fromisoformat(a.today)))


if __name__ == "__main__":
    main()
