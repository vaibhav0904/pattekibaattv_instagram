"""Merge test-run rows into tests/results.csv, one row per case (review 10, R10-05).

Run:  python -X utf8 -I tests/merge_results.py tests/runs/<date>-<what>-results.csv [more.csv ...]
Each file has the columns of results.csv (case,result,date,how,note,case_hash). For every case the newest row wins:
the later date, and on the same date the later one (results.csv first, then the files in the order given). The case
keeps its place in results.csv; a new case goes at the end. tests/check_tests.py fails if a case has two rows.
"""
import csv
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(ROOT, "results.csv")


def merge(paths):
    rows, fields = [], None
    for p in [PATH] + list(paths):
        with open(p, encoding="utf-8", newline="") as f:
            r = csv.DictReader(f)
            fields = fields or r.fieldnames
            rows += list(r)
    best, order = {}, []
    for i, r in enumerate(rows):
        k = r["case"]
        if k not in best:
            order.append(k)
        if k not in best or (r["date"], i) >= (best[k][1]["date"], best[k][0]):
            best[k] = (i, r)
    with open(PATH, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        for k in order:
            w.writerow(best[k][1])
    return len(rows), len(order)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    n, k = merge(sys.argv[1:])
    print(f"merged {n} rows into {k} cases, one row each")
