"""Run every [auto] check that scripts alone can settle, on the real folder and on a sandbox copy.

Usage: python -X utf8 -I tests/run_auto.py <sandbox-folder-outside-this-folder>
Prints PASS or FAIL per check and exits 1 if any failed. The real folder is only read.
"""
import csv
import datetime as dt
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIX = os.path.join(HERE, "tests", "fixtures")
sys.path.insert(0, os.path.join(HERE, "_tools"))
import ledger as L  # noqa: E402

PY = [sys.executable, "-X", "utf8", "-I", "-B"]
results = []


SB = None


def check(name, ok, detail=""):
    results.append((name, ok))
    print(("PASS " if ok else "FAIL ") + name + (f"  ({detail})" if detail else ""))


def run(args, **kw):
    return subprocess.run(PY + args, capture_output=True, text=True, encoding="utf-8", **kw)


def near(a, b, tol=0.03):
    return abs(a - b) <= tol * max(abs(b), 1)


def real_folder():
    r = run([os.path.join(HERE, "tests", "check_tests.py")])
    check("stories and cases agree (check_tests.py)", r.returncode == 0, r.stdout.strip().splitlines()[-1] if r.stdout else r.stderr[-200:])
    r = run([os.path.join(HERE, "_tools", "check_folder.py")])
    check("L2 folder rules (check_folder.py)", r.returncode == 0, r.stdout.strip().splitlines()[-1])
    r = run([os.path.join(HERE, "_tools", "ledger.py"), "check"])
    check("E3 every ledger row has its tags", r.returncode == 0, r.stdout.strip().splitlines()[-1])
    led = L.Ledger(HERE)
    media = {x["ig_id"]: x for x in csv.DictReader(open(os.path.join(HERE, "data/pulls/2026-12-21/instagram_media.csv"), encoding="utf-8-sig"))}
    views = sum(L.num(media[r["instagram_id"]]["views"]) for r in led.rows if r["instagram_id"] in media)
    # the 53 reels posted by 21 Dec 2026; reels made since (making, shelf, scheduled) have no link or ID yet
    old = [r for r in led.rows if r["status"] not in ("making", "shelf", "scheduled", "dropped")
           and r["release_at"][:10] <= "2026-12-21" and not r["film"].startswith("X")]  # the 53; X rows are posts adopted later
    check("ledger: the 53 reels posted by 21 Dec 2026, 141,735 views, every posted row has a link and an ID",
          len(old) == 53 and views == 141735 and all(r["link"] and r["instagram_id"] for r in old),
          f"{len(old)} posted rows of {len(led.rows)}, {views:,.0f} views")
    # the live page and ledger change every day on the host; the check rebuilds 21 Dec 2026 from the folder as it
    # was then (the last commit before 23 Dec that changed the ledger), in a scratch copy
    tmp = SB + "-ua1"
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)
    arc = subprocess.run(["git", "-C", HERE, "archive", "29fecded704b7f76e45816d1649408a46ace8bcd", "data", "scoreboard"], capture_output=True)
    subprocess.run(["tar", "-x", "-C", tmp], input=arc.stdout, check=True)
    r = run([os.path.join(HERE, "_tools", "build_scoreboard.py"), "--root", tmp, "--today", "2026-12-21"])
    now = open(os.path.join(tmp, "scoreboard/NOW.md"), encoding="utf-8").read()
    want = ["**40**", "| Followers per reel | 0.75 |", "| Usual reel (median 7-day views) | 1,528 |",
            "| Follows per 1,000 views | 0.17 |", "| All time: follows read ÷ all views × 1,000 | 0.27 |",
            "Month 1: 500 followers by 21 Jan 2027", "14.8 new followers a day"]
    miss = [w for w in want if w not in now]
    check("U-A1 scoreboard from real data", not miss, "missing: " + "; ".join(miss) if miss else "40 · 0.75 · 1,528 · 0.17 · 0.27")
    amap = open(os.path.join(HERE, "AGENTS.md"), encoding="utf-8").read().splitlines()
    one = open(os.path.join(HERE, "CLAUDE.md"), encoding="utf-8").read().strip().splitlines()
    check("L1 CLAUDE.md is one line; AGENTS.md is a map of about 60 lines", len(one) == 1 and len(amap) <= 70, f"{len(amap)} lines")


def sandbox(sb):
    r = run([os.path.join(HERE, "_tools", "sandbox.py"), "make", sb])
    check("sandbox made", r.returncode == 0, r.stdout.strip() or r.stderr[-300:])
    # The making job would add each test reel the day before it posts; here they are added from the truth file.
    truth = list(csv.DictReader(open(os.path.join(FIX, "reels_truth.csv"), encoding="utf-8")))
    daily = {x["date"]: x for x in csv.DictReader(open(os.path.join(FIX, "daily_truth.csv"), encoding="utf-8"))}
    d, end = dt.date(2029, 12, 25), dt.date(2030, 2, 10)
    led_rows_added = set()
    usual_ok, fol_ok, failed_days, bank_log = [], [], [], []
    while d <= end:
        led = L.Ledger(sb)
        for t in truth:
            if t["film"].startswith("H") or t["film"] in led_rows_added:
                continue
            if dt.date.fromisoformat(t["slot"][:10]) <= d:
                led.rows.append({**{c: "" for c in L.COLUMNS}, "film": t["film"], "title": "[made-up]",
                                 "status": "scheduled", "kind": t["kind"], "viewer": t["viewer"], "look": t["look"],
                                 "opening": t["opening"], "tags_source": "made", "release_at": t["slot"],
                                 "topic_score": t["topic_score"], "forecast_followers": t["forecast_followers"]})
                led_rows_added.add(t["film"])
        led.save()
        r = run([os.path.join(HERE, "_tools", "sandbox.py"), "day", sb, d.isoformat()])
        if r.returncode:
            failed_days.append(d.isoformat())
        if d >= dt.date(2030, 1, 7):  # C1 (R01, review 7 R7-02): the daily job's bank step, run as daily.md step 4 does
            bank = os.path.join(sb, "_tools", "bank.py")
            if d == dt.date(2030, 1, 7):
                pre = run([bank, "check", "--root", sb, "--today", d.isoformat()])
                bank_log.append(("before", d, pre.returncode, pre.stdout.strip()))
            if d != dt.date(2030, 1, 14):  # 14 Jan: the step is left out on purpose, so the check must fail
                run([bank, "rank", "--root", sb, "--today", d.isoformat()])
            if d <= dt.date(2030, 1, 14):
                c = run([bank, "check", "--root", sb, "--today", d.isoformat()])
                bank_log.append(("after", d, c.returncode, c.stdout.strip()))
        row = daily.get(d.isoformat())
        if row and row["pull_exists"] == "yes":
            now = open(os.path.join(sb, "scoreboard", "NOW.md"), encoding="utf-8").read()
            fol = int(now.split("| Followers | **")[1].split("**")[0].replace(",", ""))
            fol_ok.append(fol == int(row["followers_at_08"]))
            u = L.usual_reel(L.Ledger(sb).rows)
            if u and row["usual_reel_7d_median_last_28"]:
                usual_ok.append((d, u, float(row["usual_reel_7d_median_last_28"])))
        d += dt.timedelta(days=1)
    check("A2 sandbox: every morning ran", not failed_days, ", ".join(failed_days[:5]))
    pre = [x for x in bank_log if x[0] == "before"]
    check("R01 / C1 the start bank (6 Jan, not ranked) fails the bank check before the first daily step",
          bool(pre) and pre[0][2] == 1, pre[0][3].splitlines()[0] if pre else "not run")
    week = [x for x in bank_log if x[0] == "after" and x[1] <= dt.date(2030, 1, 13)]
    check("R01 / C1 BANK.md is dated each day 7-13 Jan and ranked by total (ties: line 7, line 4, lower ID)",
          len(week) == 7 and all(x[2] == 0 for x in week), f"{sum(x[2] == 0 for x in week)} of {len(week)} days")
    skip = [x for x in bank_log if x[1] == dt.date(2030, 1, 14)]
    check("R01 / C1 a day the daily step does not rewrite BANK.md fails the check (14 Jan, left out on purpose)",
          bool(skip) and skip[0][2] == 1 and "not today" in skip[0][3], skip[0][3].splitlines()[0] if skip else "not run")
    btxt = open(os.path.join(sb, "topics", "BANK.md"), encoding="utf-8").read()
    ranked, notin = btxt.split("## Not in the bank")[0], btxt.split("## Not in the bank")[-1]
    check("R22 / C1 TB-12 (last scored 26 Nov 2029) leaves the ranked list by the daily step of 21 Jan, with the reason",
          "| TB-12 |" not in ranked and "| TB-12 |" in notin and "dropped 21 Jan 2030" in notin)
    check("A2 followers on the scoreboard match the world every morning", all(fol_ok), f"{sum(fol_ok)} of {len(fol_ok)} mornings")
    off = [(x, round(a), b) for x, a, b in usual_ok if not near(a, b)]
    check("usual reel within 3% of the world every morning (7-day numbers come from the next 08:00 pull)",
          not off, f"{len(usual_ok) - len(off)} of {len(usual_ok)}; first off: {off[:2]}")
    led = L.Ledger(sb)
    t001, t035 = led.get("T001"), led.get("T035")
    check("R18 / M2 T001 confirmed live on 8 Jan with its link", t001["confirmed_on"] == "2030-01-08" and bool(t001["link"]),
          f"confirmed_on {t001['confirmed_on']}")
    check("R17 / M3 T035 (removed) never confirmed", not t035["confirmed_on"], t035["status"])
    check("R16 / F4 no pull on 25 Jan leaves a failure file",
          os.path.isfile(os.path.join(sb, "data", "pulls", "FAILED-2030-01-25.txt")) and not os.path.isdir(os.path.join(sb, "data", "pulls", "2030-01-25")))
    for film in ("T031", "T032"):
        r = led.get(film)
        check(f"R16 {film}'s 48-hour number comes from the 26 Jan pull", r["pull_48h"].startswith("2030-01-26"), r["pull_48h"])
    t015 = led.get("T015")
    check("R02 T015's first read after 48 hours is about 7,500 views", near(L.num(t015["views_48h"]), 7500, 0.05), t015["views_48h"])
    now = open(os.path.join(sb, "scoreboard", "NOW.md"), encoding="utf-8").read()
    check("R26 / A3 the checkpoint shows after Month 1 is missed by more than half (244 of 500)",
          "**Checkpoint:** Month 1" in now and "244" in now)

    # Cleanup: a confirmed reel with its four text files is listed; one without is kept; nothing outside studio.
    for film, files in (("T001", True), ("T002", False)):
        os.makedirs(os.path.join(sb, "studio", "making", film), exist_ok=True)
        open(os.path.join(sb, "studio", "making", film, "video.mp4"), "w").write("x")
        if files:
            os.makedirs(os.path.join(sb, "reels", "scripts", film), exist_ok=True)
            for fn in L.TEXT_FILES:
                open(os.path.join(sb, "reels", "scripts", film, fn), "w").write("x")
    r = run([os.path.join(sb, "_tools", "cleanup.py"), "list", "--root", sb])
    check("M1 / M3 cleanup lists T001, keeps T002 (text files missing)",
          "DELETE T001" in r.stdout and "KEEP   T002" in r.stdout and "DELETE T002" not in r.stdout, r.stdout.strip().splitlines()[-1])
    r = run([os.path.join(sb, "_tools", "cleanup.py"), "delete", "--root", sb])
    check("cleanup refuses to delete without the founder's yes", r.returncode != 0 and os.path.isdir(os.path.join(sb, "studio", "making", "T001")))
    # A desk event stands in for desk.py, which is not built yet (round 4 review: no flag may stand in for the yes).
    fp = r.stdout.strip().splitlines()[-1].split("list ")[-1]
    ev = os.path.join(sb, "data", "events")
    os.makedirs(ev, exist_ok=True)
    json.dump({"type": "list_yes", "film": "cleanup", "at": "2030-01-07 20:05", "machine": "computer", "by": "not-desk",
               "detail": {"list_fp": fp}}, open(os.path.join(ev, "2030-01-07T200500_computer_list_yes_cleanup_ABCD.json"), "w"))
    r = run([os.path.join(sb, "_tools", "cleanup.py"), "delete", "--root", sb, "--now", "2030-01-08 20:00"])
    check("cleanup refuses a yes not written by desk.py", r.returncode != 0 and os.path.isdir(os.path.join(sb, "studio", "making", "T001")))
    json.dump({"type": "list_yes", "film": "cleanup", "at": "2030-01-08 20:05", "machine": "computer", "by": "desk.py",
               "words": "YES LIST", "detail": {"list_fp": "sha256:" + "0" * 64}},
              open(os.path.join(ev, "2030-01-08T200500_computer_list_yes_cleanup_EFGH.json"), "w"))
    r = run([os.path.join(sb, "_tools", "cleanup.py"), "delete", "--root", sb, "--now", "2030-01-08 20:06"])
    check("cleanup refuses a desk yes for a different list", r.returncode != 0 and os.path.isdir(os.path.join(sb, "studio", "making", "T001")))
    json.dump({"type": "list_yes", "film": "cleanup", "at": "2030-01-08 20:10", "machine": "computer", "by": "desk.py",
               "words": "YES LIST", "detail": {"list_fp": fp}},
              open(os.path.join(ev, "2030-01-08T201000_computer_list_yes_cleanup_IJKL.json"), "w"))
    r = run([os.path.join(sb, "_tools", "cleanup.py"), "delete", "--root", sb, "--now", "2030-01-08 20:11"])
    dels = [json.load(open(os.path.join(ev, x))) for x in os.listdir(ev) if "_deleted_" in x]
    check("M1 after the desk yes for this list, T001's folder is gone and a `deleted` event is written",
          not os.path.isdir(os.path.join(sb, "studio", "making", "T001")) and [d["film"] for d in dels] == ["T001"]
          and os.path.isdir(os.path.join(sb, "studio", "making", "T002")), r.stdout.strip().splitlines()[-1])

    # R28: a token in a file about to be pushed blocks the push.
    dst = os.path.join(sb, "reels", "scripts", "T001", "research.md")
    shutil.copy(os.path.join(FIX, "leak", "notes.md"), dst)
    r = run([os.path.join(sb, "_tools", "check_folder.py"), "--root", sb, "--files", "reels/scripts/T001/research.md"])
    check("R28 / N2 a token in a file to be pushed fails the check", r.returncode != 0 and "secret" in r.stdout,
          next((x for x in r.stdout.splitlines() if "secret" in x), "no secret line"))

    # R19 / E3: a reel without tags or beat map is refused.
    r = run([os.path.join(sb, "_tools", "ledger.py"), "--root", sb, "add", "--film", "T044", "--kind", "money"])
    check("R19 / E3 a reel with missing tags and no beat map is refused", r.returncode != 0 and "beats.csv" in r.stderr,
          r.stderr.strip().splitlines()[0] if r.stderr else "")


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    global SB
    sb = SB = os.path.abspath(sys.argv[1])
    real_folder()
    sandbox(sb)
    bad = [n for n, ok in results if not ok]
    print(f"\n{len(results) - len(bad)} of {len(results)} passed")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
