"""U-F2's graph line: an agent's reading of a watch graph picture against the true points behind it (ag2, 23 Dec 2026).

Usage: python -X utf8 -I tests/check_graph_reading.py <folder> <film> [<film> ...] [--truth <dir>]
       python -X utf8 -I tests/check_graph_reading.py --selftest

The agent's reading is <folder>/data/graphs/<film>.csv (second, share still watching); the truth is
tests/fixtures/graphs/<film>.csv. "Within 2 seconds and 3 percentage points" is read both ways:
  - every point the agent wrote lies within 3 points of the true curve somewhere within 2 seconds of its second;
  - every true second is matched the same way by some point the agent wrote (no part of the graph left out);
  - the agent's reading has a point within 2 seconds of the true last second (it covers the reel's length).
Prints PASS or FAIL per film with the worst miss; exit 1 if any fails. --selftest proves the check can fail: a reading
moved 3 seconds later, one 4 points high and one stopping 5 seconds short each fail; the truth itself passes.
"""
import csv
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEC, PTS = 2, 3.0


def load(p):
    out = {}
    for r in csv.DictReader(open(p, encoding="utf-8-sig")):
        keys = {k.strip().lower(): v for k, v in r.items() if k}
        s = keys.get("second", keys.get("s"))
        v = next((keys[k] for k in ("pct_watching", "watching_pct", "share_watching", "pct", "share") if k in keys), None)
        if s in (None, "") or v in (None, ""):
            continue
        out[float(s)] = float(str(v).rstrip("%"))
    return out


def near(curve, s, v):
    """The smallest |v - curve(t)| over the curve's points t within SEC seconds of s (None if there are none)."""
    ds = [abs(v - p) for t, p in curve.items() if abs(t - s) <= SEC]
    return min(ds) if ds else None


def compare(agent, truth):
    """(ok, worst text)."""
    if not agent:
        return False, "no points"
    worst = (0.0, "")
    for a, b, who in ((agent, truth, "agent"), (truth, agent, "true")):
        for s, v in sorted(a.items()):
            d = near(b, s, v)
            if d is None or d > worst[0]:
                worst = (float("inf") if d is None else d, f"{who} point {s:g} s, {v:g}%: " +
                         ("nothing within 2 s" if d is None else f"{d:.1f} points from the other curve within 2 s"))
    last_ok = abs(max(agent) - max(truth)) <= SEC
    ok = worst[0] <= PTS and last_ok
    text = worst[1] or "every point within 0 points"
    if not last_ok:
        text += f"; the reading stops at {max(agent):g} s, the reel at {max(truth):g} s"
    return ok, f"{len(agent)} points; worst: {text}"


def selftest():
    truth = load(os.path.join(HERE, "tests", "fixtures", "graphs", "T016.csv"))
    cases = {"the truth itself": (truth, True),
             "moved 3 seconds later": ({s + 3: v for s, v in truth.items()}, False),
             "4 points high": ({s: v + 4 for s, v in truth.items()}, False),
             "stopping 5 seconds short": ({s: v for s, v in truth.items() if s <= max(truth) - 5}, False),
             "within 1 s and 2 points": ({s + 1: v + 2 for s, v in truth.items()}, True)}
    bad = [k for k, (a, want) in cases.items() if compare(a, truth)[0] != want]
    print(("PASS" if not bad else "FAIL") + " check_graph_reading selftest" + (": wrong on " + ", ".join(bad) if bad else ""))
    return not bad


def main():
    a = sys.argv[1:]
    if a == ["--selftest"]:
        sys.exit(0 if selftest() else 1)
    tdir = os.path.join(HERE, "tests", "fixtures", "graphs")
    if "--truth" in a:
        i = a.index("--truth")
        tdir = a[i + 1]
        del a[i:i + 2]
    folder, films = a[0], a[1:]
    fails = 0
    for f in films:
        p = os.path.join(folder, "data", "graphs", f + ".csv")
        if not os.path.exists(p):
            print(f"FAIL U-F2 {f}: no data/graphs/{f}.csv")
            fails += 1
            continue
        ok, text = compare(load(p), load(os.path.join(tdir, f + ".csv")))
        head = open(p, encoding="utf-8-sig").readline().strip().replace(" ", "")
        if head != "second,pct_watching":  # the header data/READING_GUIDE.md names, which the host's graph job reads
            ok, text = False, text + f"; header is {head!r}, not 'second,pct_watching'"
        print(("PASS" if ok else "FAIL") + f" U-F2 {f} within 2 s and 3 points ({text})")
        fails += not ok
    print(f"{len(films) - fails} of {len(films)} graphs within 2 s and 3 points")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
