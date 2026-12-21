"""Make a sandbox copy of this folder with the made-up rehearsal world, for tests. The real folder is never touched.

Usage:
  python -I _tools/sandbox.py make <target-folder>
      copies every page, tool and skill; empties data/, reports/, learning/verdicts|weekly|monthly, week/weeks;
      puts the rehearsal's starting playbook, bank and visuals state in place; writes the 28 history reels
      (H001 to H028) into the ledger from tests/fixtures/reels_truth.csv.
  python -I _tools/sandbox.py day <target-folder> <YYYY-MM-DD>
      plays one morning: replays that day's pull and reading (if they exist), fills the ledger,
      rebuilds the scoreboard. A missing pull is left missing, as in real life.
The target must be outside this folder (the scratchpad is a good place).
"""
import argparse
import csv
import datetime as dt
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIX = os.path.join(HERE, "tests", "fixtures")
sys.path.insert(0, os.path.join(HERE, "_tools"))
import ledger as L  # noqa: E402

EMPTY = ["data/pulls", "data/readings", "data/graphs", "reports/daily", "reports/weekly",
         "learning/verdicts", "learning/weekly", "learning/monthly", "week/weeks", "reels/scripts"]


def make(target):
    target = os.path.abspath(target)
    if target.startswith(HERE + os.sep) or target == HERE:
        sys.exit("sandbox: the target must be outside the real folder")
    if os.path.exists(target):
        shutil.rmtree(target)
    shutil.copytree(HERE, target, ignore=shutil.ignore_patterns("studio", ".git", "__pycache__", "ledger.csv",
                                                               "followers_history.csv"))
    for d in EMPTY:
        p = os.path.join(target, d)
        shutil.rmtree(p, ignore_errors=True)
        os.makedirs(p)
    os.makedirs(os.path.join(target, "studio", "making"))
    os.makedirs(os.path.join(target, "studio", "shelf"))
    st = os.path.join(FIX, "start")
    shutil.copy(os.path.join(st, "playbook.md"), os.path.join(target, "learning", "PLAYBOOK.md"))
    shutil.copy(os.path.join(st, "bank.csv"), os.path.join(target, "topics", "bank_start.csv"))
    shutil.copy(os.path.join(st, "visuals_and_tests.md"), os.path.join(target, "visuals", "TESTS_start.md"))
    # The real pages describe the real page's tests; in the made-up world the starting state is TESTS_start.md.
    for page in (os.path.join("learning", "BUDGET.md"), os.path.join("visuals", "TESTS.md"), os.path.join("topics", "BANK.md")):
        txt = open(os.path.join(target, page), encoding="utf-8").read()
        open(os.path.join(target, page), "w", encoding="utf-8").write(
            "> **Sandbox:** in this made-up world the tests and looks are in `visuals/TESTS_start.md` and the topic bank is `topics/bank_start.csv`; "
            "that page wins where this one differs. The rules below still hold.\n\n" + txt)
    shutil.copy(os.path.join(st, "world.json"), os.path.join(target, "world.json"))
    open(os.path.join(target, "data", "followers_history.csv"), "w", encoding="utf-8").write("date,followers\n")
    # The made-up world has its own start date and milestones; write them into the sandbox's GOAL.md.
    import json
    import re
    w = json.load(open(os.path.join(st, "world.json"), encoding="utf-8"))
    goal_path = os.path.join(target, "scoreboard", "GOAL.md")
    goal = open(goal_path, encoding="utf-8").read()
    fmt = lambda s: dt.date.fromisoformat(s).strftime("%d %b %Y").lstrip("0")  # noqa: E731
    rows = "".join(f"| {m['name']} | {fmt(m['due'])} | {m['followers']:,} | {m['usual_reel_views']:,} views | "
                   f"{m['follows_per_1000']} |\n" for m in w["milestones"])
    goal = re.sub(r"(\|---\|---\|---\|---\|---\|\n)(\| Month.*\n)+", lambda m: m.group(1) + rows, goal)
    goal = re.sub(r"Counted from the start date, [^.]+\.", f"Counted from the start date, {fmt(w['plan_start']['date'])}.", goal)
    open(goal_path, "w", encoding="utf-8").write(goal)
    led = L.Ledger(target)
    led.rows = []
    for t in csv.DictReader(open(os.path.join(FIX, "reels_truth.csv"), encoding="utf-8")):
        if not t["film"].startswith("H"):
            continue
        led.rows.append({**{c: "" for c in L.COLUMNS}, "film": t["film"], "title": f"[made-up] {t['film']}",
                         "status": "released", "kind": t["kind"], "viewer": t["viewer"], "profile_line": "none",
                         "test": t["test"] or "none", "pair": t["pair"] or "none", "story": t["story"],
                         "joke": t["joke"], "joke_style": t["joke_style"], "side_character": t["side_character"],
                         "opening": t["opening"], "look": t["look"], "motions": "unknown", "camera": "unknown",
                         "pace": "unknown", "why_now": t["why_now"], "length_s": t["length_s"],
                         "tags_source": "script", "topic_score": t["topic_score"],
                         "forecast_followers": t["forecast_followers"], "release_at": t["slot"],
                         "slot": "noon" if t["slot"].endswith("12:00") else "evening", "instagram_id": t["ig_id"]})
    led.save()
    print("sandbox made at", target, "with", len(led.rows), "history reels")


def day(target, date):
    d = dt.date.fromisoformat(date)
    src = os.path.join(FIX, "pulls", date)
    py = [sys.executable, "-I"]
    if os.path.isdir(src):
        subprocess.run(py + [os.path.join(target, "_tools", "pull_instagram.py"), "--root", target,
                             "--replay", src, "--now", f"{date} 08:00"], check=True)
    else:
        print("no pull for", date, "(missing on purpose, or not in the world)")
        open(os.path.join(target, "data", "pulls", f"FAILED-{date}.txt"), "w", encoding="utf-8").write(
            f"{date} 08:00 pull failed: replay has no pull for this day\n")
    # The making job keeps each reel's beat map in reels/scripts/<film>/; copy those of reels posted by today.
    led = L.Ledger(target)
    for r in led.rows:
        src_b = os.path.join(FIX, "beats", r["film"] + ".csv")
        if r["release_at"] and r["release_at"][:10] <= date and os.path.isfile(src_b):
            dst = os.path.join(target, "reels", "scripts", r["film"])
            os.makedirs(dst, exist_ok=True)
            shutil.copy(src_b, os.path.join(dst, "beats.csv"))
    rd = os.path.join(FIX, "readings", f"{date}.csv")
    if os.path.isfile(rd):
        shutil.copy(rd, os.path.join(target, "data", "readings", f"{date}.csv"))
    subprocess.run(py + [os.path.join(target, "_tools", "ledger.py"), "--root", target, "fill", "--today", date], check=True)
    subprocess.run(py + [os.path.join(target, "_tools", "build_scoreboard.py"), "--root", target, "--today", date],
                   check=True, stdout=subprocess.DEVNULL)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["make", "day"])
    ap.add_argument("target")
    ap.add_argument("date", nargs="?")
    a = ap.parse_args()
    make(a.target) if a.cmd == "make" else day(os.path.abspath(a.target), a.date)


if __name__ == "__main__":
    main()
