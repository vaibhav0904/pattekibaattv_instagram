"""The source scorecard, worked out by script (REQ-105; case R76, batch 15).

Usage (from the folder root):
  python -I _tools/source_score.py [--root <folder>] [--write]

Reads `data/source_scorecard.csv` (source, topic, made_film, ...), looks each made film up in the ledger and divides its
7-day views by the usual reel on the day of its verdict (the same usual as the scoreboard). For each source it prints its
made topics and the result of each, in times usual, and the decision:
  propose dropping   the last 5 made topics (at least 5, with a 7-day verdict) were all under the usual reel (under 1.0 times)
  keep               otherwise
With --write the table goes into `topics/SOURCES.md` under "## Scorecard" (the monthly job does this). Only that section is written.
"""
import argparse
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledger as L  # noqa: E402
import slot_count as SC  # noqa: E402


def score(root):
    rows = L.Ledger(root).rows
    byfilm = {r["film"]: r for r in rows}
    p = os.path.join(root, "data", "source_scorecard.csv")
    sources = {}
    # no file yet (nothing writes it before the first made topic is scored): no source is judged, and the monthly job
    # still runs (ag2, 23 Dec 2026: the month-end job crashed on the main rehearsal world, which has none)
    for x in (csv.DictReader(open(p, encoding="utf-8")) if os.path.exists(p) else []):
        r = byfilm.get(x["made_film"])
        vo = SC.verdict_on(r) if r else None
        if not r or vo is None or not r.get("views_7d"):
            res = None  # no 7-day verdict yet
        else:
            res = float(r["views_7d"]) / (SC.usual_at(rows, vo) or 1)
        sources.setdefault(x["source"], []).append((x["topic"], x["made_film"], res, vo))
    out = []
    for s, items in sources.items():
        done = sorted((i for i in items if i[2] is not None), key=lambda i: i[3])
        last5 = done[-5:]
        drop = len(last5) >= 5 and all(i[2] < 1.0 for i in last5)
        out.append((s, items, drop))
    return out


def render(res):
    lines = ["| Source | Made topics and their 7-day views, in times the usual reel | Decision |", "|---|---|---|"]
    for s, items, drop in res:
        cells = ", ".join(f"{t} ({f}) " + (f"{r:.2f}" if r is not None else "no verdict yet") for t, f, r, _ in items)
        lines.append(f"| {s} | {cells} | " + ("**propose dropping** (its last 5 made topics were all under the usual reel)" if drop else "keep") + " |")
    return lines


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args(argv)
    res = score(a.root)
    lines = render(res)
    if not res:
        lines.append("")
        lines.append("No made topic has its source recorded yet (`data/source_scorecard.csv` does not exist): no source is judged this month.")
    print("\n".join(lines))
    if a.write:
        p = os.path.join(a.root, "topics", "SOURCES.md")
        t = open(p, encoding="utf-8", newline="").read()
        nl = "\r\n" if "\r\n" in t else "\n"
        head = t.split(nl + "## Scorecard")[0].rstrip()
        # keep any section after the scorecard
        rest = ""
        if nl + "## Scorecard" in t:
            tail = t.split(nl + "## Scorecard", 1)[1]
            if nl + "## " in tail:
                rest = nl + "## " + tail.split(nl + "## ", 1)[1]
        new = head + nl + nl + "## Scorecard (written by the monthly job, `_tools/source_score.py`)" + nl + nl + nl.join(lines) + nl + rest
        open(p, "w", encoding="utf-8", newline="").write(new)
    return 0


if __name__ == "__main__":
    sys.exit(main())
