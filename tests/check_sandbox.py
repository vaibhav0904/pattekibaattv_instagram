"""Self-test of an agent sandbox: is it honest about its moment? (Third review, 22 Dec 2026.)

Usage: python -X utf8 -I tests/check_sandbox.py <sandbox> <YYYY-MM-DD> [--time HH:MM] [--variant <case>]

The moment is just before the jobs set for that time (agent_sandbox.py): a pull at 08:00 or a reading at 10:00 at the
moment itself is still to come.

Fails (exit 1) on any of:
  - an answer key left in (truth files, cases, expected.json, generators, variants, true graph points);
  - anything from after the moment: a pull, a reading, an event, an outside or chat page, a graph not yet read,
    a ledger row for a reel not yet posted that has no yes yet, a week page from a later review;
  - a ledger row whose Instagram ID is not that film's, or a film listed twice;
  - `ledger.py check` failing on the untouched sandbox (so a planted fault is the only thing a case can catch).
"""
import csv
import datetime as dt
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
T = dt.datetime.fromisoformat


def main():
    args = sys.argv[1:]
    opt = {"--time": "08:00", "--variant": ""}
    for flag in opt:
        if flag in args:
            i = args.index(flag)
            opt[flag] = args[i + 1]
            del args[i:i + 2]
    tm = opt["--time"]
    box, moment = args[0], T(f"{args[1]} {tm}")
    bad = []
    for p in ("tests/cases", "tests/runs", "tests/expected.json", "tests/compute_expected.py", "tests/STORIES.md",
              "tests/fixtures/reels_truth.csv", "tests/fixtures/shelf_truth.csv", "tests/fixtures/daily_truth.csv", "tests/fixtures/topic_lines.csv",
              "tests/fixtures/_build", "tests/fixtures/variants", "tests/TRACE.md", "tests/results.csv",
              "tests/fixtures/variant", "tests/harness", "tests/check_sandbox.py", "tests/agent_sandbox.py",
              "tests/run_auto.py", "tests/run_desk.py", "tests/check_expected.py", "tests/build_trace.py", "tests/fixtures/leak"):
        if os.path.exists(os.path.join(box, p)):
            bad.append(f"answer key left in: {p}")
    fx = os.path.join(box, "tests", "fixtures")
    for sub, hour in (("pulls", "08:00"), ("readings", "10:00"), ("outside", "08:30")):
        for x in os.listdir(os.path.join(fx, sub)) if os.path.isdir(os.path.join(fx, sub)) else []:
            if x[:4].isdigit() and T(f"{x[:10]} {hour}") >= moment:
                bad.append(f"from the future: tests/fixtures/{sub}/{x}")
    for sub, hour in (("readings", "10:00"), ("pulls", "08:00")):
        for x in os.listdir(os.path.join(box, "data", sub)):
            if x[:4].isdigit() and T(f"{x[:10]} {hour}") >= moment:
                bad.append(f"from the future: data/{sub}/{x}")
    ev = os.path.join(box, "data", "events")
    for x in os.listdir(ev) if os.path.isdir(ev) else []:
        if x[:4].isdigit() and T(f"{x[:10]} {x[11:13]}:{x[13:15]}") > moment:
            bad.append(f"event file from the future: data/events/{x}")
    chat = os.path.join(fx, "chat")
    for x in os.listdir(chat) if os.path.isdir(chat) else []:
        if x[:4].isdigit() and T(f"{x[:10]} 00:00") > moment:
            bad.append(f"chat from the future: {x}")
    g = os.path.join(fx, "graphs")
    for x in os.listdir(g) if os.path.isdir(g) else []:
        if x.endswith(".csv"):
            bad.append(f"answer key left in: graphs/{x}")
    for r in csv.DictReader(open(os.path.join(fx, "events.csv"), encoding="utf-8")):
        if T(r["when"]) > moment:
            bad.append(f"event from the future: {r['when']} {r['event']}")
        if r["who"] == "environment":
            bad.append(f"stage direction visible to the agent: {r['when']} {r['event']}")
    truth = {r["film"]: r for r in csv.DictReader(open(os.path.join(HERE, "fixtures", "reels_truth.csv"), encoding="utf-8"))}
    sp = os.path.join(HERE, "fixtures", "variants", opt["--variant"], "slots.csv")
    if opt["--variant"] and os.path.exists(sp):  # a variant that moves reels (R79): judge by its slots, once merged
        merged = [T(x.split(",")[0]) for x in open(os.path.join(HERE, "fixtures", "variants", opt["--variant"], "events.csv"),
                                                    encoding="utf-8").read().splitlines()[1:] if ",desk,YES PR" in x]
        if not merged or min(merged) < moment:
            for r in csv.DictReader(open(sp, encoding="utf-8")):
                truth[r["film"]].update({"slot": r["slot"], "ig_id": r.get("ig_id") or truth[r["film"]]["ig_id"]})
    hx = os.path.join(HERE, "fixtures", "variants", opt["--variant"] or "-", "history_extra.csv")
    if opt["--variant"] and os.path.exists(hx):  # a variant's old reels (R02): their own IDs and slots
        for r in csv.DictReader(open(hx, encoding="utf-8")):
            truth[r["film"]] = {"film": r["film"], "slot": r["slot"], "ig_id": r["ig_id"]}
    rows = list(csv.DictReader(open(os.path.join(box, "data", "ledger.csv"), encoding="utf-8")))
    seen = set()
    for r in rows:
        f = r["film"]
        if f in seen:
            bad.append(f"listed twice in the ledger: {f}")
        seen.add(f)
        if r["instagram_id"] and truth.get(f, {}).get("ig_id") != r["instagram_id"]:
            bad.append(f"wrong Instagram ID on {f}")
    # every reel that went out by the moment has a row (round 4 review: a reel posted earlier today was missing)
    for f, t in truth.items():
        if t["slot"] and T(t["slot"]) <= moment and f not in seen and (t["ig_id"] or t["removed"] == "yes"):
            bad.append(f"no ledger row for {f}, which went out at {t['slot']}")
    # desk events (round 6 review): a reel in the ledger with a date to go out, or gone out, has a `yes` from
    # desk.py whose fingerprints match a `made` event for it; a reel the shelf says has no yes has none.
    import json
    evs = []
    for x in os.listdir(ev) if os.path.isdir(ev) else []:
        if x.endswith(".json"):
            try:
                evs.append(json.load(open(os.path.join(ev, x), encoding="utf-8")))
            except ValueError:
                pass
    # round 7 review, S1: the yes must match the film's LATEST made event on all three fingerprints, and that made
    # event must match the reel's files as they stand (the real desk and posting compute them from the files)
    sys.path.insert(0, os.path.join(box, "_tools"))
    import events as E
    evs.sort(key=lambda e: (e.get("at", ""), e.get("id", "")))
    latest = {}
    for e in evs:
        if e.get("type") == "made":
            latest[e["film"]] = e
    yes = {e["film"]: e for e in evs if e.get("type") == "yes" and e.get("by") == "desk.py"}
    for r in rows:
        f = r["film"]
        if f.startswith("H"):
            continue
        if r["status"] == "dropped":
            if f in yes:
                bad.append(f"{f} was dropped but holds a desk yes")
            continue
        if r["status"] in ("shelf", "scheduled") and f not in latest:
            bad.append(f"{f} is on the shelf or scheduled but has no `made` event")
        if r["status"] in ("shelf", "scheduled") and f in latest:
            fps = E.reel_fps(box, f)
            if not E.same_cut(fps, latest[f]):
                bad.append(f"{f}'s files do not match its latest `made` event")
        if r["release_at"] and r["status"] == "scheduled" and f not in yes:
            bad.append(f"{f} has a slot but no desk yes in data/events/")
        if r["status"] == "scheduled" and f in yes and not any(e.get("type") == "scheduled" and e.get("film") == f for e in evs):
            bad.append(f"{f} is scheduled in the ledger but no `scheduled` event says it was booked (review 21)")
        if f in yes and not E.same_cut(yes[f], latest.get(f)):
            bad.append(f"{f}'s desk yes does not match its latest `made` event")
        if f in yes and "no yes" in (r.get("founder_note") or ""):
            bad.append(f"{f} has a desk yes but the ledger says it has none")
        if f in yes and T(yes[f]["at"]) >= moment:
            bad.append(f"{f}'s desk yes is from the future")
    for x in os.listdir(os.path.join(box, "week", "weeks")):
        y, w = int(x[:4]), int(x[6:8])
        monday = dt.date.fromisocalendar(y, w, 1)
        # a review writes its own week's page and next week's (agent/jobs/weekly.md step 5), so a page may exist from
        # the Monday 09:00 a week before its own Monday
        if dt.datetime.combine(monday - dt.timedelta(days=7), dt.time(9)) >= moment:
            bad.append(f"week page from a later review: {x}")
    r = subprocess.run([sys.executable, "-X", "utf8", "-I", os.path.join(box, "_tools", "ledger.py"), "--root", box,
                        "check"], capture_output=True, text=True)
    if r.returncode != 0:
        bad.append("ledger.py check fails on the untouched sandbox: " + r.stdout.strip().splitlines()[-1][:120])
    r = subprocess.run([sys.executable, "-X", "utf8", "-I", "-B", os.path.join(box, "_tools", "check_folder.py"), "--root", box],
                       capture_output=True, text=True)
    if r.returncode != 0:  # the push hooks run this check: a sandbox that fails it can neither commit nor push (round 5)
        bad.append("check_folder fails on the untouched sandbox: " + "; ".join(r.stdout.strip().splitlines()[:3])[:200])
    for b in bad:
        print("FAIL", b)
    print(f"sandbox at {moment:%Y-%m-%d %H:%M}: {len(bad)} problems")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
