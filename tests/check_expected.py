"""Check an agent sandbox's results against tests/expected.json (second review, 22 Dec 2026: the [auto]
lines of R08, R09, R11, R12, R75 and R83 had no script behind them).

Usage: python -X utf8 -I tests/check_expected.py <sandbox> <YYYY-MM-DD> [--time HH:MM] [--host-down <date>]

Checks, at the moment given (default 23:59, after the day's jobs; round 4 review: compare times, not strings):
  beliefs : each belief's status in the sandbox's learning/PLAYBOOK.md equals the expected status: every move
            decided at or before the moment has happened
  bands   : each reel whose 7-day verdict (08:30) is at or before the moment has the expected band first in its
            ledger `verdict`; a reel missing from the ledger is a failure, not skipped
Prints one line per check and exits 1 on any mismatch. It reads the sandbox; it never writes to it.
"""
import csv
import json
import os
import re
import sys
import datetime as dt

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    args = sys.argv[1:]
    opt = {"--time": "23:59", "--host-down": ""}
    for flag in opt:
        if flag in args:
            i = args.index(flag)
            opt[flag] = args[i + 1]
            del args[i:i + 2]
    tm = opt["--time"]
    down = {dt.date.fromisoformat(opt["--host-down"])} if opt["--host-down"] else set()
    box, day = args[0], args[1]
    moment = dt.datetime.fromisoformat(f"{day} {tm}")
    exp = json.load(open(os.path.join(HERE, "expected.json"), encoding="utf-8"))
    bad = 0

    page = open(os.path.join(box, "learning", "PLAYBOOK.md"), encoding="utf-8").read()
    for b, v in exp["beliefs"].items():
        want = v["start_status"]
        for m in v["moves"]:
            if dt.datetime.fromisoformat(m["decided_on"]) < moment and dt.datetime.fromisoformat(m["decided_on"]).date() not in down:
                want = m["after"]
        # the status word, then an optional note in brackets (a case run of 22 Dec: "guess (was backed; ...)")
        m = re.search(rf"^\| {re.escape(b)} \|[^|]*\| \**([a-z]+)\**(?: \([^)|]*\))? \|", page, re.M)
        got = m.group(1) if m else "missing"
        ok = got == want
        bad += not ok
        print(("ok  " if ok else "FAIL"), f"belief {b}: expected {want}, sandbox has {got}")

    # The reels under each belief (round 5 review: a move that leaves the status alone was never checked, nor a reel
    # listed under a belief it did not test, R75): every move decided before the moment puts its reel in the "for" or
    # "against" cell; nothing else is added to the start lists; a reel listed-not-counted (under 500 views) is in neither.
    start = open(os.path.join(HERE, "fixtures", "start", "playbook.md"), encoding="utf-8").read()
    film = re.compile(r"\b[THFN]\d{2,3}R?\b")

    def cells(text, b):  # a row's cells, with the notes in brackets left out (round 6 review: "H009: no clear result")
        m = re.search(rf"^\| {re.escape(b)} \|.*$", text, re.M)
        return [re.sub(r"\([^)]*\)", "", c) for c in m.group(0).split(" | ")] if m else None
    for b, v in exp["beliefs"].items():
        c0, c1 = cells(start, b), cells(page, b)
        if not c1:
            continue
        for side, col, flag in (("for", 3, True), ("against", 4, False)):
            want = {x[0] for x in v["in_start_playbook"] if (x[1] == "for") == flag}
            want |= {m["reel"] for m in v["moves"] if m["for"] == flag and dt.datetime.fromisoformat(m["decided_on"]) < moment
                     and dt.datetime.fromisoformat(m["decided_on"]).date() not in down}
            got = set(film.findall(c1[col]))
            ok = got == want
            bad += not ok
            print(("ok  " if ok else "FAIL"), f"reels {side} {b}: expected {sorted(want) or 'none'}, sandbox has {sorted(got) or 'none'}")

    truth = {r["film"]: r for r in csv.DictReader(open(os.path.join(HERE, "fixtures", "reels_truth.csv"), encoding="utf-8"))}
    def verdict_day(t):  # the same rule as compute_expected.py, kept here so this check never rewrites expected.json
        x = dt.datetime.strptime(t["slot"], "%Y-%m-%d %H:%M") + dt.timedelta(hours=168)
        d = x.date() if x.time() <= dt.time(8) else x.date() + dt.timedelta(days=1)
        for _ in range(14):  # no pull that day (failed, or the host down): the verdict waits for the next pull
            if os.path.isdir(os.path.join(HERE, "fixtures", "pulls", d.isoformat())) and d not in down:
                return d
            d += dt.timedelta(days=1)
        return d
    led = {r["film"]: r for r in csv.DictReader(open(os.path.join(box, "data", "ledger.csv"), encoding="utf-8"))}
    for film, want in exp["verdict_bands"].items():
        t = truth.get(film)
        if not want or not t or dt.datetime.combine(verdict_day(t), dt.time(8, 30)) >= moment:
            continue
        r7, r28 = led.get(film, {}).get("views_7d"), led.get(film, {}).get("views_28d")
        if r7 and r28 and float(r28) >= 2 * float(r7):  # 28-day check: views doubled, so the verdict changed on purpose
            print("ok  ", f"band {film}: changed at 28 days (views doubled), not compared")
            continue
        got = (led[film].get("verdict") or "").split("/")[0].strip().split(" ")[0] or "empty" if film in led else "no row"
        ok = got == want
        bad += not ok
        print(("ok  " if ok else "FAIL"), f"band {film}: expected {want}, ledger has {got}")
    print("mismatches:", bad)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
