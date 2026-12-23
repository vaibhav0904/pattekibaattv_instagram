"""The look test's verdict, worked out by script (learning/BUDGET.md "The minimum difference"; case R74, batch 15).

Usage (from the folder root):
  python -I _tools/look_test.py --look flat-2d [--root <folder>]

Takes every reel of the look test `look-pair:<look>` whose follows reading is 7 days or more after posting, pairs them
by the ledger's `pair` column (house half and challenger half), and prints each pair's follows, the two totals, the
percent difference, whether each side has at least 5 follows, the pairs each side won, and the result:
  winner <side>   only if its total is at least 30% higher, each side has at least 5 follows, and it won at least 2 of 3 pairs
  no clear difference   otherwise (with the first rule that failed)
A test with fewer than 3 finished pairs prints "not finished". It only reads.
"""
import argparse
import datetime as dt
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledger as L  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--look", required=True)
    a = ap.parse_args(argv)
    pairs = {}
    for r in L.Ledger(a.root).rows:
        if (r.get("test") or "") != f"look-pair:{a.look}":
            continue
        try:
            rel = dt.datetime.fromisoformat(r["release_at"])
            red = dt.date.fromisoformat((r.get("reading_on") or "")[:10])
        except ValueError:
            continue
        if red < (rel + dt.timedelta(days=7)).date() or (r.get("follows") or "") == "":
            continue
        side = "challenger" if r["look"] == a.look else "house"
        pairs.setdefault(r["pair"], {})[side] = (r["film"], int(float(r["follows"])))
    done = {p: v for p, v in sorted(pairs.items()) if len(v) == 2}
    th = tc = wh = wc = 0
    for p, v in done.items():
        (hf, h), (cf, c) = v["house"], v["challenger"]
        th += h
        tc += c
        wh += h > c
        wc += c > h
        print(f"{p}: house {hf} {h} follows, challenger {cf} {c} follows -> " + ("challenger" if c > h else "house" if h > c else "tie"))
    print(f"pairs finished: {len(done)}; follows: house {th}, challenger {tc}; pairs won: house {wh}, challenger {wc}")
    if len(done) < 3:
        print("result: not finished (three pairs needed)")
        return 0
    lead, lo = ("challenger", th) if tc >= th else ("house", tc)
    hi = max(th, tc)
    pct = (hi - lo) / lo * 100 if lo else float("inf")
    print(f"{lead} is ahead by {pct:.0f}% (needs 30%); smaller side has {min(th, tc)} follows (needs 5 each); "
          f"{lead} won {wc if lead == 'challenger' else wh} of 3 pairs (needs 2)")
    wins = wc if lead == "challenger" else wh
    if pct >= 30 and min(th, tc) >= 5 and wins >= 2:
        print(f"result: winner {lead}")
    else:
        why = "under 30%" if pct < 30 else "a side under 5 follows" if min(th, tc) < 5 else "fewer than 2 pairs won"
        print(f"result: no clear difference ({why})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
