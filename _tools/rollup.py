"""Fold old nightly updates into one file per month (REQ-70, case R62).

Usage: python -I _tools/rollup.py --today YYYY-MM-DD [--root <folder>] [--days 90] [--dry-run]

Every reports/daily/<date>.md older than 90 days is added, in date order, to reports/daily/<YYYY-MM>.md, and the daily
file is removed (its words are all in the month file). Only reports/daily/ is touched: the raw pulls
(data/pulls/), readings (data/readings/) and everything else are never rolled up or edited (REQ-36).
Running it twice changes nothing more.
"""
import argparse
import datetime as dt
import os
import re
import sys


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--today", required=True)
    ap.add_argument("--days", type=int, default=90)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    today = dt.date.fromisoformat(a.today)
    d = os.path.join(a.root, "reports", "daily")
    old = {}
    for fn in sorted(os.listdir(d)):
        m = re.fullmatch(r"(\d{4}-\d\d)-(\d\d)\.md", fn)
        if m and (today - dt.date.fromisoformat(fn[:-3])).days > a.days:
            old.setdefault(m.group(1), []).append(fn)
    for month, files in sorted(old.items()):
        target = os.path.join(d, month + ".md")
        body = []
        for fn in files:
            txt = open(os.path.join(d, fn), encoding="utf-8").read().strip()
            body.append(f"## {fn[:-3]}\n\n" + re.sub(r"^#+ .*\n+", "", txt, count=1).strip())
        print(f"{month}: {len(files)} day(s) -> reports/daily/{month}.md")
        if a.dry_run:
            continue
        existing = ""
        if os.path.exists(target):
            existing = open(target, encoding="utf-8").read().split("\n\n", 2)[-1].strip() + "\n\n"
        head = (f"# Nightly updates, {month} (rolled up)\n\nLast updated: {today:%d %b %Y} · days older than {a.days} days folded in by "
                f"`_tools/rollup.py`\n\n")
        with open(target, "w", encoding="utf-8", newline="\n") as f:
            f.write(head + existing + "\n\n".join(body) + "\n")
        for fn in files:
            os.remove(os.path.join(d, fn))
    if not old:
        print("nothing older than %d days" % a.days)


if __name__ == "__main__":
    sys.exit(main())
