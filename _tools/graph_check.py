"""Is the agent's graph reading checked? Worked out by script (REQ-41; cases R70 and R77, batch 15).

Usage (from the folder root):
  python -I _tools/graph_check.py status [--on 2030-01-24]
  python -I _tools/graph_check.py add --film T030 --beat joke --agent 71 --hand 61 --on 2030-01-31

`data/graph_checks.csv` holds one row for each time the agent's reading of a graph was compared with a careful hand reading:
date, film, beat, agent_pct, hand_pct, difference, matched (yes when the two are within 3 points, the reading's error).
  status  prints "checked" only if at least 3 comparisons exist (on or before --on) and the last 3 all matched;
          otherwise "unchecked" and how many matching comparisons in a row it has. Unchecked graph readings are
          written into the ledger and the verdict, but add no belief and move none (`agent/jobs/graph.md`).
  add     records one comparison. A difference over 3 points prints "DIFFERENCE" with the film, the beat and the numbers:
          the job sends an alarm, and the reading is unchecked until three new comparisons match.
"""
import argparse
import csv
import datetime as dt
import os
import sys

TOLERANCE = 3
FIELDS = ["date", "film", "beat", "agent_pct", "hand_pct", "difference", "matched"]


def path(root):
    return os.path.join(root, "data", "graph_checks.csv")


def rows(root):
    p = path(root)
    if not os.path.exists(p):
        return []
    return sorted(csv.DictReader(open(p, encoding="utf-8")), key=lambda r: r["date"])


def state(root, on=None):
    rs = [r for r in rows(root) if on is None or r["date"] <= on]
    run = 0
    for r in reversed(rs):
        if r["matched"] != "yes":
            break
        run += 1
    return ("checked" if len(rs) >= 3 and run >= 3 else "unchecked"), run, rs


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("status")
    s.add_argument("--on")
    a_ = sub.add_parser("add")
    for k in ("film", "beat", "agent", "hand", "on"):
        a_.add_argument("--" + k, required=True)
    a = ap.parse_args(argv)
    if a.cmd == "status":
        st, run, rs = state(a.root, a.on)
        print(st if st == "checked" else f"unchecked: {run} matching comparisons in a row, 3 needed")
        return 0
    diff = abs(float(a.agent) - float(a.hand))
    ok = diff <= TOLERANCE
    p = path(a.root)
    new = not os.path.exists(p)
    with open(p, "a", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(FIELDS)
        w.writerow([dt.date.fromisoformat(a.on).isoformat(), a.film, a.beat, a.agent, a.hand, f"{diff:g}", "yes" if ok else "no"])
    if ok:
        print(f"{a.film} {a.beat}: agent {a.agent}%, hand {a.hand}%, {diff:g} points apart: matched")
    else:
        print(f"DIFFERENCE: {a.film} {a.beat}: agent {a.agent}%, hand {a.hand}%, {diff:g} points apart (tolerance {TOLERANCE}). "
              f"Graph readings are unchecked from now until three new comparisons match.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
