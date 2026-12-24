"""The monthly learning-health numbers, worked out by script (REQ-104; case R72, batch 15). The agent never adds them up.

Usage (from the folder root):
  python -I _tools/learning_health.py --month 2030-01 [--root <folder>]

Prints, for the month (reels whose 7-day verdict, `verdict_on`, fell in it, old reels included):
  1. forecast error: the mean of |forecast_followers - follows| and the number of reels;
  2. each hit flag (`hit` = yes): its band at 7 days on views and on follows per 1,000 views, and "still above" or not;
  3. each trending reel (kind `now`): its band and its views as times the usual reel on its verdict day;
  4. each proven belief in learning/PLAYBOOK.md: the reels of the month that listed it (`tests_beliefs`), or
     "not tested this month".
It only reads.
"""
import argparse
import re
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledger as L  # noqa: E402
import slot_count as SC  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--month", required=True)
    a = ap.parse_args(argv)
    rows = L.Ledger(a.root).rows
    inm = [r for r in rows if (r.get("verdict_on") or "").startswith(a.month) and r.get("views_7d")]
    errs = [abs(float(r["forecast_followers"]) - float(r["follows"])) for r in inm if r.get("forecast_followers") not in ("", None) and r.get("follows") not in ("", None)]
    print(f"1. forecast error: {sum(errs) / len(errs):.2f} follows, over {len(errs)} reels" if errs else "1. forecast error: no reels")
    print("2. hit flags:")
    hits = [r for r in inm if r.get("hit") == "yes"]
    for r in hits:
        v, f = ((L.verdict_form(r["verdict"]) or r["verdict"]).split("/") + [""])[:2]
        print(f"   {r['film']}: views {v}, follows per 1,000 {f}; " + ("still above on views" if v == "above" else "not above on views")
              + ("; still above on follows" if f == "above" else "; not above on follows"))
    if not hits:
        print("   none")
    print("3. trending reels:")
    tr = [r for r in inm if r.get("kind") == "now"]
    for r in tr:
        u = SC.usual_at(rows, SC.verdict_on(r)) or 1
        print(f"   {r['film']}: {(L.verdict_form(r['verdict']) or r['verdict']).split('/')[0]} on views, {float(r['views_7d']) / u:.2f} times usual ({r['views_7d']} against {u:,.0f})")
    if not tr:
        print("   none")
    print("4. proven beliefs:")
    play = open(os.path.join(a.root, "learning", "PLAYBOOK.md"), encoding="utf-8").read()
    proven = [m.group(1) for m in re.finditer(r"^\| ([A-Z]-\d+) \|[^|]*\| \**proven\**", play, re.M)]
    for b in proven:
        used = [r["film"] for r in inm if b in (r.get("tests_beliefs") or "")]
        print(f"   {b}: " + (f"tested by {', '.join(used)}" if used else "not tested this month"))
    if not proven:
        print("   none proven")
    return 0


if __name__ == "__main__":
    sys.exit(main())
