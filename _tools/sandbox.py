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

# data/events: the live page's events (S193 to S195's made and yes, 23 Dec 2026) are not the made-up world's (ag1)
EMPTY = ["data/pulls", "data/readings", "data/graphs", "data/events", "reports/daily", "reports/weekly",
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
    # The live page's messages and alarm records are not the made-up world's (they exist since the host went live,
    # 23 Dec 2026): the sandbox starts with none, and with the change history's table empty.
    # The live page's old booked reels are not the made-up world's (ag2, 23 Dec 2026: the host's 08:00 run in a sandbox
    # added the 23 real 2026 bookings to the 2030 ledger): the sandbox starts with none; a variant lays its own (R84,
    # R85). The live event files (S193 to S195) stay: R93 counts them as shelf reels with a yes.
    for f in ("old_booked.csv", "old_booked_ratings.csv"):
        p = os.path.join(target, "data", f)
        if os.path.exists(p):
            os.remove(p)
    for f in ("outbox.csv", "sent.csv", "ALARMS.csv", "alarm_checks.log"):
        p = os.path.join(target, "reports", f)
        if os.path.exists(p):
            os.remove(p)
    cp = os.path.join(target, "reports", "CHANGES.md")
    if os.path.exists(cp):
        keep, seen = [], False
        for x in open(cp, encoding="utf-8").read().splitlines():
            if seen and x.startswith("| "):
                continue
            seen = seen or x.startswith("|---")
            keep.append(x)
        open(cp, "w", encoding="utf-8").write("\n".join(keep) + "\n")
    # The live test-group rows (S118, S191) are not the made-up world's: the sandbox starts with the tables empty and no
    # group verdict; agent_sandbox.py writes the rows the earlier weekly reviews would have (review 9, R9-03).
    gp = os.path.join(target, "viewer", "GROUP_REELS.md")
    if os.path.exists(gp):
        out, table = [], 0
        for x in open(gp, encoding="utf-8").read().splitlines():
            if x.startswith("| Group |"):
                table += 1
            elif x.startswith("| ") and table:
                continue
            out.append(x)
            if x.startswith("|---") and table == 2:
                out += ["| Manoj | none yet (fewer than three reels) | 2030-01-07 |", "| Sonu | none yet (fewer than three reels) | 2030-01-07 |"]
        open(gp, "w", encoding="utf-8").write("\n".join(out) + "\n")
    # The made-up world has watch graphs, so its graph switch is on: the graph cases still run while the real one is off
    # (founder, 24 Dec 2026).
    rg = os.path.join(target, "data", "READING_GUIDE.md")
    if os.path.exists(rg):
        txt = open(rg, encoding="utf-8").read().replace("**Graph reading: off** (founder, 24 Dec 2026)",
                                                        "**Graph reading: on** (sandbox only)")
        open(rg, "w", encoding="utf-8").write(txt)
    # The made-up world tests a warli look (start/visuals_and_tests.md); give it a skill folder so its tag is valid.
    wa = os.path.join(target, "visuals", "styles", "warli")
    os.makedirs(wa, exist_ok=True)
    open(os.path.join(wa, "SKILL.md"), "w", encoding="utf-8").write(
        "---\nname: warli\ndescription: made-up pilot look for the rehearsal\n---\n\n# Warli (made-up)\n\n"
        "Last updated: 22 Dec 2026 · sandbox only\n")
    open(os.path.join(wa, "RESULTS.md"), "w", encoding="utf-8").write(
        "# Warli: results (made-up)\n\nLast updated: 22 Dec 2026 · sandbox only\n\nStatus: pilot. No reels yet.\n")
    os.makedirs(os.path.join(target, "studio", "making"))
    os.makedirs(os.path.join(target, "studio", "shelf"))
    import re
    st = os.path.join(FIX, "start")
    shutil.copy(os.path.join(st, "playbook.md"), os.path.join(target, "learning", "PLAYBOOK.md"))
    shutil.copy(os.path.join(st, "bank.csv"), os.path.join(target, "topics", "bank_start.csv"))
    vt = open(os.path.join(st, "visuals_and_tests.md"), encoding="utf-8").read().split("\n", 1)
    open(os.path.join(target, "visuals", "TESTS_start.md"), "w", encoding="utf-8").write(
        vt[0] + "\n\nLast updated: 7 Jan 2030 · the made-up world's looks and tests at the start (sandbox only)\n" + vt[1])
    # The two start pages are listed in their folders' rules pages, so the folder check (and the push hooks) pass in a
    # sandbox as they do in the real folder (round 5 review).
    for folder, page, holds in (("topics", "bank_start.csv", "The made-up world's topic bank at the start (sandbox only)"),
                                ("visuals", "TESTS_start.md", "The made-up world's looks and tests at the start (sandbox only)")):
        cp = os.path.join(target, folder, "CONTEXT.md")
        txt = open(cp, encoding="utf-8").read()
        txt = re.sub(r"(\n\|---\|---\|(?:---\|)*\n(?:\|.*\n)*)", lambda m: m.group(1) + f"| `{page}` | {holds} | Sandbox |\n", txt, count=1)
        open(cp, "w", encoding="utf-8").write(txt)
    # The real pages describe the real page's tests; in the made-up world the starting state is TESTS_start.md.
    for page in (os.path.join("learning", "BUDGET.md"), os.path.join("visuals", "TESTS.md"), os.path.join("topics", "BANK.md")):
        txt = open(os.path.join(target, page), encoding="utf-8").read()
        open(os.path.join(target, page), "w", encoding="utf-8").write(
            "> **Sandbox:** in this made-up world the tests and looks at the start are in `visuals/TESTS_start.md`, "
            "which wins where this page differs; `topics/BANK.md` is the made-up world's own bank; the world's settings (slots, schedules, rules confirmed) are in "
            "`tests/fixtures/start/world.json`. The rules below still hold.\n\n" + txt)
    start_bank(target)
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


BANK_KEYS = ("in_his_month", "fear_widely_held", "gap_surprises", "named_person", "worth_saving", "why_now", "follow_for_more")


def start_bank(target):
    """topics/BANK.md as the made-up world holds it before its first daily run (7 Jan 2030): the start bank in the
    order it was written, not yet ranked, dated 6 Jan 2030 (review 7, R7-02). Ranking and dating it each day is the
    daily job's work (`_tools/bank.py rank`, agent/jobs/daily.md step 4), so a case can see whether the job did it."""
    p = os.path.join(target, "topics", "bank_start.csv")
    rows = list(csv.DictReader(open(p, encoding="utf-8")))
    lines = ["# The evergreen bank", "", "Last updated: 6 Jan 2030 · the made-up world's bank at the start, not yet "
             "ranked (sandbox only)", "",
             "Score lines (`RULES.md`): 1 in his month · 2 the fear is widely held · 3 the gap surprises · 4 a named person "
             "to send it to · 5 worth saving · 6 why now · 7 follow for more. **27 or more: made.**", "", "## Ranked", "",
             "| Rank | ID | Topic | Kind | Profile line | 1 | 2 | 3 | 4 | 5 | 6 | 7 | Total | Last scored | Evidence | Forecast |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for i, r in enumerate(rows, 1):
        lines.append(f"| {i} | {r['id']} | {r['topic']} | {r['kind']} | {r['profile_line']} | "
                     + " | ".join(r[k] for k in BANK_KEYS) + f" | **{r['total']}** | {r['last_scored']} | {r['evidence']} | "
                     f"{r['forecast_followers']}: {r['forecast_reason']} |")
    # The evidence section the real page carries (`_tools/check_making.py bank`): the made-up start bank has one
    # evidence note per topic, so it is cited for all seven lines (ag1, 23 Dec 2026: without it every daily run's
    # `check_making.py bank` flagged all twelve topics, and daily.md step 4 says a flagged topic stays unranked).
    lines += ["", "## The evidence behind each score", ""]
    lines += [f"- **{r['id']}.** 1, 2, 3, 4, 5, 6 and 7: {r['evidence']} (the made-up start bank gives one note for "
              "all seven lines)." for r in rows]
    lines += ["", "## Not in the bank", "", "| ID | Topic | Why |", "|---|---|---|", "| | | |"]
    open(os.path.join(target, "topics", "BANK.md"), "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")


def day(target, date, fix=None, no_reading=False):
    """fix: the fixtures folder to replay from (an agent sandbox passes its own copy, with any variant laid
    over it); no_reading: leave out the day's 10:00 reading (a sandbox shown at a moment before 10:00)."""
    fix = fix or FIX
    d = dt.date.fromisoformat(date)
    src = os.path.join(fix, "pulls", date)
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
        src_b = os.path.join(fix, "beats", r["film"] + ".csv")
        if r["release_at"] and r["release_at"][:10] <= date and os.path.isfile(src_b):
            dst = os.path.join(target, "reels", "scripts", r["film"])
            os.makedirs(dst, exist_ok=True)
            shutil.copy(src_b, os.path.join(dst, "beats.csv"))
    rd = os.path.join(fix, "readings", f"{date}.csv")
    if os.path.isfile(rd) and not no_reading:
        shutil.copy(rd, os.path.join(target, "data", "readings", f"{date}.csv"))
    subprocess.run(py + [os.path.join(target, "_tools", "ledger.py"), "--root", target, "fill", "--today", date], check=True)
    subprocess.run(py + [os.path.join(target, "_tools", "build_scoreboard.py"), "--root", target, "--today", date],
                   check=True, stdout=subprocess.DEVNULL)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["make", "day"])
    ap.add_argument("target")
    ap.add_argument("date", nargs="?")
    ap.add_argument("--fixtures", help="replay from this fixtures folder instead of tests/fixtures")
    ap.add_argument("--no-reading", action="store_true", help="leave out the day's 10:00 reading")
    a = ap.parse_args()
    make(a.target) if a.cmd == "make" else day(os.path.abspath(a.target), a.date, a.fixtures, a.no_reading)


if __name__ == "__main__":
    main()
