"""Which topic score lines predicted results this month (agent/jobs/monthly.md, "Score lines"; REQ-52, story I3).

Usage (from the folder root):
  python -X utf8 -I _tools/score_lines.py --month 2030-01 [--root <folder>]
The reels: ledger rows whose 7-day verdict (`verdict_on`) fell in the month. Each is matched to its topic's seven line
scores through its `topic_id`, in any table of topics/BANK.md with an ID column and the columns 1 to 7 (the ranked
topics, and made topics kept below them). A reel with no topic_id, or whose topic is not in the bank, is not matched.
For each line: the reels that scored 4 or 5 against those that scored 3 or less, each side's mean 7-day follows
(the ledger's `follows`) and its number of reels. The verdict:
  "not enough yet"       fewer than 5 matched reels on a side (no weight may change on it);
  "predicted results"    the high side's mean follows is at least 1.5 times the low side's and 0.5 follows more;
  "did not predict"      otherwise.
Prints one line per score line, then the number matched. Only reads; a change of weights is the monthly page's
proposal, never this script's.
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledger as L  # noqa: E402

NAMES = {1: "in his month", 2: "the fear is widely held", 3: "the gap surprises", 4: "a named person to send it to",
         5: "worth saving", 6: "why now", 7: "follow for more"}
MIN_SIDE = 5


def bank_lines(root):
    """{topic_id: [line 1..7]} from every table of topics/BANK.md that has them."""
    out, head = {}, None
    for line in open(os.path.join(root, "topics", "BANK.md"), encoding="utf-8").read().splitlines():
        if not line.startswith("|"):
            head = None
            continue
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if head is None:
            head = c if "ID" in c and all(str(n) in c for n in range(1, 8)) else []
            continue
        if not head or set(c[0]) <= set("-: ") or len(c) != len(head):
            continue
        try:
            out[c[head.index("ID")]] = [int(re.sub(r"\D", "", c[head.index(str(n))])) for n in range(1, 8)]
        except ValueError:
            continue
    return out


def lines_for(root, month):
    lines = bank_lines(root)
    reels = [r for r in L.Ledger(root).rows if (r.get("verdict_on") or "")[:7] == month]
    matched = [(r, lines[r["topic_id"]]) for r in reels if r.get("topic_id") in lines and r.get("follows") != ""]
    result = []
    for n in range(1, 8):
        hi = [L.num(r["follows"]) or 0 for r, s in matched if s[n - 1] >= 4]
        lo = [L.num(r["follows"]) or 0 for r, s in matched if s[n - 1] <= 3]
        mh = sum(hi) / len(hi) if hi else 0.0
        ml = sum(lo) / len(lo) if lo else 0.0
        if len(hi) < MIN_SIDE or len(lo) < MIN_SIDE:
            verdict = "not enough yet"
        elif mh >= 1.5 * ml and mh - ml >= 0.5:
            verdict = "predicted results"
        else:
            verdict = "did not predict"
        result.append({"line": n, "name": NAMES[n], "high_n": len(hi), "high_mean": round(mh, 2), "low_n": len(lo),
                       "low_mean": round(ml, 2), "verdict": verdict})
    return result, len(matched), len(reels)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--month", required=True)
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    a = ap.parse_args(argv)
    result, matched, total = lines_for(a.root, a.month)
    for x in result:
        print(f"line {x['line']} ({x['name']}): scored 4-5: {x['high_n']} reels, {x['high_mean']:.2f} follows; "
              f"scored 3 or less: {x['low_n']} reels, {x['low_mean']:.2f} follows: {x['verdict']}")
    print(f"matched: {matched} of {total} reels with a 7-day verdict in {a.month}")


if __name__ == "__main__":
    main()
