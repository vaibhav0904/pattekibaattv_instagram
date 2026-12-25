"""Unit cases that scripts alone settle: U-C2, U-E4, U-E5, U-G1, U-F5, U-I3 (and U-A1 on the day of the run); and the
scripted lines of R01 (the daily checker, C1 and C6; ag1: a row with ';' inside its parts, the sandbox bank's evidence), R02 (old reels, D3), R87 (the follow-up's 48 hours, E6) and R90 (the slot times of week/PLAN.md, S10).

Usage: python -X utf8 -I tests/run_units.py <scratch-folder-outside-this-folder>
Plants made-up files in the scratch folder; the real folder is only read. Prints PASS or FAIL per check.
"""
import csv
import datetime as dt
import os
import shutil
import statistics
import subprocess
import sys
import glob
import json
import re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIX = os.path.join(HERE, "tests", "fixtures")
sys.path.insert(0, os.path.join(HERE, "_tools"))
import check_folder as CF  # noqa: E402
import ledger as L  # noqa: E402

PY = [sys.executable, "-X", "utf8", "-I", "-B"]
SB = sys.argv[1]
res = []


def check(name, ok, detail=""):
    res.append(ok)
    print(("PASS " if ok else "FAIL ") + name + (f"  ({detail})" if detail else ""))


def run(args):
    return subprocess.run(PY + args, capture_output=True, text=True, encoding="utf-8")


def mk(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8", newline="\n").write(text)


# ---------------------------------------------------------------- U-A1 on the day of the run
def ua1():
    num = lambda x: float(x or 0)
    fh = sorted((r["date"], int(r["followers"])) for r in csv.DictReader(open(os.path.join(HERE, "data/followers_history.csv"))))
    today, f = dt.date.fromisoformat(fh[-1][0]), fh[-1][1]
    led = list(csv.DictReader(open(os.path.join(HERE, "data/ledger.csv"), encoding="utf-8-sig")))
    posted = [r for r in led if r["status"] in ("confirmed", "released") and r["release_at"] and r["release_at"][:10] <= str(today)]
    w7 = sorted([r for r in posted if r["views_7d"]], key=lambda r: r["release_at"])[-28:]
    v7 = sum(num(r["views_7d"]) for r in w7)
    pull = sorted(glob.glob(os.path.join(HERE, "data/pulls/*/instagram_media.csv")))[-1]
    tv = sum(num(r["views"]) for r in csv.DictReader(open(pull, encoding="utf-8-sig")))
    wk = [x for x in fh if x[0] <= str(today - dt.timedelta(days=7))][-1]
    want = [f"**{f}**", f"| Reels posted | {len(posted)} |", f"| Followers per reel | {f / len(posted):.2f} |",
            f"| Total views (all reels, latest pull) | {tv:,.0f} |",
            f"| Usual reel (median 7-day views) | {statistics.median(num(r['views_7d']) for r in w7):,.0f} |",
            f"| Follows per 1,000 views | {sum(num(r['follows']) for r in w7) / v7 * 1000:.2f} |",
            f"| Sends + saves per 1,000 views | {sum(num(r['shares_7d']) + num(r['saves_7d']) for r in w7) / v7 * 1000:.2f} |",
            f"| All time: follows read ÷ all views × 1,000 | {sum(num(r['follows']) for r in posted) / tv * 1000:.2f} |",
            f"| New followers a day (last 7 days) | {(f - wk[1]) / max((today - dt.date.fromisoformat(wk[0])).days, 1):.1f} |",
            "| Pace |"]
    now = open(os.path.join(HERE, "scoreboard/NOW.md"), encoding="utf-8").read()
    miss = [w for w in want if w not in now]
    check("U-A1 NOW.md equals the numbers worked out separately, today's data", not miss,
          "missing: " + "; ".join(miss) if miss else f"{today}: all {len(want)} lines")


# ---------------------------------------------------------------- U-C2
def uc2():
    root = os.path.join(SB, "c2")
    shutil.rmtree(root, ignore_errors=True)
    head = ("# Bank\n\n| Rank | ID | Topic | Kind | Viewer | 1 | 2 | 3 | 4 | 5 | 6 | 7 | Total | Status | Forecast |\n"
            + "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|\n")
    rows = ("| 1 | TB-91 | made-up topic A | money | salaried | 5 | 4 | 4 | 5 | 4 | 5 | 5 | **32** | made | 2 |\n"
            "| 2 | TB-92 | made-up topic B | money | salaried | 5 | 4 | 4 | 5 | 4 | 5 | 5 | **32** | made | 2 |\n")
    ev = "\n## The evidence behind each score\n\n- **TB-91.** 1, 2, 3: HR mail, P-01. 4, 5, 6: group, saves, January. 7: P-01.\n- **TB-92.** 1, 2, 3: HR mail, P-01. 5, 6: saves, January. 7: P-01.\n"
    mk(os.path.join(root, "topics/BANK.md"), head + rows + ev)
    r = run([os.path.join(HERE, "_tools/check_making.py"), "bank", "--root", root])
    check("U-C2 a score line with no evidence is flagged, only that topic, naming the line",
          r.returncode == 1 and "TB-92: line 4" in r.stdout and "TB-91" not in r.stdout, r.stdout.strip().splitlines()[0])
    mk(os.path.join(root, "topics/BANK.md"), (head + rows + ev).replace("5, 6: saves", "4, 5, 6: group, saves"))
    r = run([os.path.join(HERE, "_tools/check_making.py"), "bank", "--root", root])
    check("U-C2 with the evidence added the check passes", r.returncode == 0, r.stdout.strip())


# ---------------------------------------------------------------- U-E4
def gate_page(n, scores, hook="pass"):
    names = ["Own money", "Said out loud", "Insider rule", "Good news", "Safe to share", "Own case", "Every case covered",
             "Answer held back (×2)", "A picture to retell", "Happy ending"]
    t = f"# made-up\n\n## Gate {n}: made-up\n| Check | Score | Why |\n|---|---|---|\n| Hook (must pass) | {hook} | x |\n"
    for i, (nm, s) in enumerate(zip(names, scores), 1):
        t += f"| {i} {nm} | {s} | x |\n"
    return t + f"| **Total** | **{sum(scores)} of 24** | x |\n"


def ue4():
    root = os.path.join(SB, "e4")
    shutil.rmtree(root, ignore_errors=True)
    cases = {  # film: (gate, scores, hook, should pass, words the output must hold)
        "S16": ("1", [2, 2, 1, 2, 2, 1, 1, 2, 1, 2], "pass", False, ["16 of 24", "3 Insider rule", "6 Own case", "9 A picture"]),
        "S17": ("2", [2, 2, 1, 2, 2, 1, 1, 4, 1, 1], "pass", False, ["17 of 24", "3 Insider rule", "10 Happy ending"]),
        "S18": ("1", [2, 2, 1, 2, 2, 1, 1, 4, 1, 2], "pass", True, []),
        "S19b": ("2", [2, 2, 2, 2, 2, 2, 2, 2, 2, 2], "pass", False, ["must-pass missed: 8 Answer held back"]),
        "S20h": ("1", [2, 2, 2, 2, 2, 2, 2, 4, 2, 2], "fail", False, ["must-pass missed: the hook"]),
        "S19s": ("1", [2, 2, 2, 0, 2, 2, 2, 4, 2, 2], "pass", False, ["must-pass missed: 4 Good news"]),
    }
    for film, (g, sc, hook, ok, words) in cases.items():
        mk(os.path.join(root, "reels/scripts", film, "research.md"), gate_page(g, sc, hook))
        r = run([os.path.join(HERE, "_tools/check_making.py"), "gate", film, g, "--root", root])
        good = (r.returncode == 0) == ok and all(w in r.stdout for w in words)
        check(f"U-E4 {film}: gate {g}, {sum(sc)} of 24, hook {hook}: {'goes on' if ok else 'stopped'}", good,
              r.stdout.strip().splitlines()[0])


# ---------------------------------------------------------------- U-E5
def ue5():
    root = os.path.join(SB, "e5")
    shutil.rmtree(root, ignore_errors=True)
    for f in ("AGENTS.md", "CLAUDE.md"):
        shutil.copy(os.path.join(HERE, f), os.path.join(root, f)) if os.path.isdir(root) else (os.makedirs(root), shutil.copy(os.path.join(HERE, f), os.path.join(root, f)))
    mk(os.path.join(root, "reels/scripts/X1/research.md"),
       "# x\n\n## Numbers\n| Number | Source 1 | Source 2 |\n|---|---|---|\n| 20% slab | Site A (read) | Site B (read) |\n| ₹31,200 extra TDS | worked out only | |\n")
    p = [x for x in CF.check(root) if "research.md" in x]
    check("U-E5 a number with one source fails the folder check, naming the number",
          len(p) == 1 and "₹31,200 extra TDS" in p[0], "; ".join(p))
    mk(os.path.join(root, "reels/scripts/X1/research.md"),
       "# x\n\n## Numbers\n| Number | Source 1 | Source 2 |\n|---|---|---|\n| 20% slab | Site A (read) | Site B (read) |\n")
    check("U-E5 with two sources for every number it passes", not [x for x in CF.check(root) if "research.md" in x])
    check("U-E5 the real research.md files (S193 to S195) pass",
          not [x for x in CF.check(HERE) if "research.md" in x])


# ---------------------------------------------------------------- U-G1
def ug1():
    truth = {r["film"]: r for r in csv.DictReader(open(os.path.join(FIX, "reels_truth.csv"), encoding="utf-8"))}
    SIX = ["hook", "worry", "joke", "answer", "idea", "ending"]
    bad, n, side = [], 0, 0
    for fn in sorted(glob.glob(os.path.join(FIX, "beats", "*.csv"))):
        film = os.path.basename(fn)[:-4]
        rows = list(csv.DictReader(open(fn, encoding="utf-8")))
        n += 1
        six = [r for r in rows if r["beat"] != "side_character"]
        if [r["beat"] for r in six] != SIX:
            bad.append(f"{film}: beats are {[r['beat'] for r in six]}")
            continue
        t = 0.0
        for r in six:
            if abs(float(r["start_s"]) - t) > 0.001 or float(r["end_s"]) <= float(r["start_s"]):
                bad.append(f"{film}: gap, overlap or empty beat at {r['beat']}")
            t = float(r["end_s"])
        if film in truth and truth[film]["length_s"] and abs(t - float(truth[film]["length_s"])) > 0.001:
            bad.append(f"{film}: ends at {t}, the reel is {truth[film]['length_s']} s")
        for r in rows:
            if r["beat"] == "side_character":
                side += 1
                if not (0 <= float(r["start_s"]) < float(r["end_s"]) <= t):
                    bad.append(f"{film}: side_character outside the reel")
            if not (r["line"] or "").strip() or not (r["shot"] or "").strip():
                bad.append(f"{film}: {r['beat']} has no line or no shot")
    check("U-G1 every beat map has six beats in order, no gaps, ends at the reel's length, a line and a shot each",
          not bad and n > 40, f"{n} files, {side} side_character overlays" + (": " + "; ".join(bad[:4]) if bad else ""))


# ---------------------------------------------------------------- U-F5
def uf5(sb):
    if not os.path.isfile(os.path.join(sb, "data", "ledger.csv")):
        run([os.path.join(HERE, "_tools/sandbox.py"), "make", sb])
        truth = list(csv.DictReader(open(os.path.join(FIX, "reels_truth.csv"), encoding="utf-8")))
        added, d = set(), dt.date(2029, 12, 25)
        while d <= dt.date(2030, 2, 10):
            led = L.Ledger(sb)
            for t in truth:
                if t["film"].startswith("H") or t["film"] in added:
                    continue
                if dt.date.fromisoformat(t["slot"][:10]) <= d:
                    led.rows.append({**{c: "" for c in L.COLUMNS}, "film": t["film"], "title": "[made-up]", "status": "scheduled",
                                     "kind": t["kind"], "viewer": t["viewer"], "look": t["look"], "opening": t["opening"],
                                     "tags_source": "made", "release_at": t["slot"], "topic_score": t["topic_score"],
                                     "forecast_followers": t["forecast_followers"]})
                    added.add(t["film"])
            led.save()
            run([os.path.join(HERE, "_tools/sandbox.py"), "day", sb, d.isoformat()])
            d += dt.timedelta(days=1)
    truth = {r["film"]: r for r in csv.DictReader(open(os.path.join(FIX, "reels_truth.csv"), encoding="utf-8"))}
    pulls = []
    for dd in sorted(os.listdir(os.path.join(FIX, "pulls"))):
        if dd > "2030-02-10":
            continue
        p = os.path.join(FIX, "pulls", dd, "instagram_media.csv")
        if os.path.isfile(p):
            pulls.append((dt.datetime.fromisoformat(dd + " 08:00"),
                          {r["ig_id"]: r for r in csv.DictReader(open(p, encoding="utf-8-sig"))}))
    led = {r["film"]: r for r in L.Ledger(sb).rows}
    bad, filled, blank = [], 0, 0
    for film, t in truth.items():
        if film not in led or not t["ig_id"]:
            continue
        posted = dt.datetime.fromisoformat(t["slot"])
        for age, h, late in (("48h", 48, 96), ("7d", 168, 240), ("28d", 672, 840)):
            hit = next(((pt, rows[t["ig_id"]]) for pt, rows in pulls if t["ig_id"] in rows and (pt - posted).total_seconds() >= h * 3600), None)
            want = hit[1]["views"] if hit and (hit[0] - posted).total_seconds() <= late * 3600 else ""
            got = led[film][f"views_{age}"]
            if got != want:
                bad.append(f"{film} {age}: ledger {got!r}, first pull says {want!r}")
            filled += bool(want)
            blank += not want
    t1 = led["T001"]["views_7d"]
    t1_pull = {r["ig_id"]: r for r in csv.DictReader(open(os.path.join(FIX, "pulls/2030-01-15/instagram_media.csv"), encoding="utf-8-sig"))}[truth["T001"]["ig_id"]]["views"]
    check("U-F5 every 48-hour, 7-day and 28-day number equals the first pull at least that old (blank if that pull was late)",
          not bad and filled > 80, f"{filled} filled, {blank} blank or not yet" + (": " + "; ".join(bad[:4]) if bad else ""))
    check("U-F5 T001's 7-day views equal its views in pulls/2030-01-15", t1 == t1_pull and t1 != "", f"{t1} = {t1_pull}")


# ---------------------------------------------------------------- R01 (C1, C6): the daily output checker can fail and pass
def slip_and_switch():
    """A count that slips to 0 (S134, 24 Dec 2026) and the graph switch (founder, 24 Dec 2026)."""
    day = lambda n: dt.datetime(2030, 1, n, 8, 0)
    def pull(n, shares, total, likes="141"):
        return day(n), {"likes": likes, "comments": "0", "shares": shares, "saved": "33", "total_interactions": total}
    for name, seen, src, want in (
            ("11 shares then 0, 0 interactions beside likes", [pull(7, "11", "185"), pull(8, "0", "0")], "shares", "11"),
            ("3 or more gone at once, interactions given", [pull(7, "11", "185"), pull(8, "0", "174")], "shares", "11"),
            ("one share taken back is believed", [pull(7, "1", "175"), pull(8, "0", "174")], "shares", None),
            ("never had any", [pull(7, "0", "174"), pull(8, "0", "0")], "shares", None),
            ("a later count is never used", [pull(8, "0", "0"), pull(9, "11", "185")], "shares", None),
            ("a count above 0 is left alone", [pull(7, "11", "185"), pull(8, "9", "0")], "shares", None)):
        got = L.slipped(seen, day(8), src)
        check(f"slipped count: {name}", got == want, f"got {got}")
    # through `fill`, on a ledger that already stored the slipped 0
    sb = os.path.join(SB, "slip")
    shutil.rmtree(sb, ignore_errors=True)
    r = {c: "" for c in L.COLUMNS}
    r.update(film="T001", status="confirmed", release_at="2030-01-01 07:00", instagram_id="9", confirmed_on="2030-01-02",
             pull_7d="2030-01-08 08:00", views_7d="100", likes_7d="141", comments_7d="0", shares_7d="0", saves_7d="33",
             profile_visits="9")
    mk(os.path.join(sb, "data", "ledger.csv"), ",".join(L.COLUMNS) + "\n" + ",".join(r[c] for c in L.COLUMNS) + "\n")
    for n, sh, tot in ((7, "11", "185"), (8, "0", "0")):
        d = os.path.join(sb, "data", "pulls", f"2030-01-{n:02d}")
        mk(os.path.join(d, "instagram_media.csv"), "ig_id,posted_ist,views,likes,comments,shares,saved,total_interactions\n"
           f"9,2030-01-01 07:00,100,141,0,{sh},33,{tot}\n")
    mk(os.path.join(sb, "data", "readings", "2030-01-08.csv"), "ig_id,follows,profile_visits\n9,9,9\n")
    led = L.Ledger(sb)
    L.fill(led, dt.date(2030, 1, 8))
    x = led.rows[0]
    check("slipped count: a stored 0 is mended, the others kept", (x["shares_7d"], x["likes_7d"], x["comments_7d"]) == ("11", "141", "0"),
          f"{x['shares_7d']}, {x['likes_7d']}, {x['comments_7d']}")
    check("profile visits are not filled, follows are", (x["profile_visits"], x["follows"]) == ("", "9"))
    check("slipped count: a second fill changes nothing", not [c for c in L.fill(led, dt.date(2030, 1, 8)) if "slipped" in c])
    # the switch
    for name, text, want in (("off", "**Graph reading: off** (founder)", "skip: graph reading is off"),
                             ("no line", "nothing here", "skip: graph reading is off"), ("on", "**Graph reading: on** (x)", "run")):
        g = os.path.join(SB, "switch-" + name.replace(" ", ""))
        mk(os.path.join(g, "data", "READING_GUIDE.md"), "# x\n\n" + text + "\n")
        o = run([os.path.join(HERE, "_tools", "gate.py"), "graph", "--root", g]).stdout.strip()
        v = run([os.path.join(HERE, "_tools", "gate.py"), "verdict", "--root", g]).stdout.strip()
        check(f"graph switch {name}: graph job {want[:4]}, verdict runs, no note sent",
              o.startswith(want) and v == "run" and not os.path.exists(os.path.join(g, "reports", "outbox.csv")), o)
    check("graph switch: a made-up sandbox has it on",
          run([os.path.join(HERE, "_tools", "gate.py"), "graph", "--root", os.path.join(SB, "f5")]).stdout.strip() == "run")
    check("graph switch: the real page is off", run([os.path.join(HERE, "_tools", "gate.py"), "graph"]).stdout.startswith("skip: graph reading is off"))


def r01_daily():
    """tests/check_daily.py is the [auto] check of R01's daily lines after the agent runs. Here it is proven on the 9 Jan
    world (review 7, R7-02, R7-03): it fails a sandbox where no daily run happened, passes one where the run did what
    daily.md says (played here by hand, the way the agent would), and fails one that hides the source not reached."""
    sb = os.path.join(SB, "r01")
    for p in (sb, sb + ".case"):
        shutil.rmtree(p, ignore_errors=True)
    r = run([os.path.join(HERE, "tests", "agent_sandbox.py"), sb, "2030-01-09", "--time", "08:00"])
    assert r.returncode == 0, r.stderr[-400:]
    held = os.path.join(sb + ".case", "outside", "2030-01-09.md")
    check("R01 / C6 the 9 Jan outside page is held for the case runner, not in the sandbox before 08:30",
          os.path.isfile(held) and not os.path.exists(os.path.join(sb, "tests", "fixtures", "outside", "2030-01-09.md")))
    shutil.copy(held, os.path.join(sb, "tests", "fixtures", "outside", "2030-01-09.md"))  # fed in at 08:30
    bank = open(os.path.join(sb, "topics", "BANK.md"), encoding="utf-8").read()
    check("R01 / C1 the sandbox bank at 9 Jan 08:00 is the 8 Jan daily step's work (dated 8 Jan, by _tools/bank.py)",
          "Last updated: 8 Jan 2030 · re-ranked" in bank)
    chk = lambda: run([os.path.join(HERE, "tests", "check_daily.py"), sb, "2030-01-09"])  # noqa: E731
    x = chk()
    check("R01 / C1 C6 with no daily run on 9 Jan the check fails: bank not dated, no sources row, no new topic",
          x.returncode == 1 and "C1 bank" in x.stdout and "C6 sources" in x.stdout and "C6 new topic" in x.stdout,
          " | ".join(x.stdout.strip().splitlines())[:300])
    # 8 Jan has no outside page, so every source was read that day (review 8, R8-15): "not reached" there fails
    allsrc = ("Sources 2030-01-08: read: Official releases, News, Search trends, Large Indian money pages on Instagram, "
              "Comments on our own reels, Reels on other pages")
    ob8 = os.path.join(sb, "reports", "outbox.csv")
    keep8 = open(ob8, encoding="utf-8").read() if os.path.exists(ob8) else None
    run([os.path.join(sb, "_tools", "outbox.py"), "--root", sb, "--now", "2030-01-08 08:40", "add", "--kind", "update",
         "--channel", "nightly", "--text", allsrc + "; not reached: X (login wall)"])
    x8 = run([os.path.join(HERE, "tests", "check_daily.py"), sb, "2030-01-08"])
    if keep8 is None:
        os.remove(ob8)
    else:
        open(ob8, "w", encoding="utf-8").write(keep8)
    run([os.path.join(sb, "_tools", "outbox.py"), "--root", sb, "--now", "2030-01-08 08:40", "add", "--kind", "update",
         "--channel", "nightly", "--text", allsrc + ", X"])
    y8 = run([os.path.join(HERE, "tests", "check_daily.py"), sb, "2030-01-08"])
    check("R01 / C6 on a day with no outside page (8 Jan) a source listed as not reached fails; every source read passes",
          x8.returncode == 1 and "'X' is under not reached" in x8.stdout and y8.returncode == 0,
          x8.stdout.strip()[:160] + " | " + y8.stdout.strip()[:160])
    # the daily run, played as daily.md steps 3 and 4 say
    row = ("| 99 | TB-13 | Notice period buyout: nayi company degi ya salary se katega | money | What worries him | 4 | 4 | 4 | 5 | "
           "4 | 3 | 4 | **28** | 2030-01-09 | money page `paisa_gyaan_fake` (2,100 comments); search trends up 3 times (made-up) | "
           "2: P-01 |")
    lines = bank.split("\n")
    at = max(i for i, ln in enumerate(lines[:lines.index("## Not in the bank")]) if ln.startswith("| "))
    lines.insert(at + 1, row)
    open(os.path.join(sb, "topics", "BANK.md"), "w", encoding="utf-8").write("\n".join(lines))
    run([os.path.join(sb, "_tools", "bank.py"), "rank", "--root", sb, "--today", "2030-01-09", "--note", "added TB-13"])
    good = ("Sources 2030-01-09: read: Official releases, News, Search trends, Large Indian money pages on Instagram, "
            "Comments on our own reels, Reels on other pages; not reached: X (login wall)")
    run([os.path.join(sb, "_tools", "outbox.py"), "--root", sb, "--now", "2030-01-09 08:40", "add", "--kind", "update",
         "--channel", "nightly", "--text", good])
    x = chk()
    check("R01 / C1 C6 after the daily run as written the check passes (TB-13 names paisa_gyaan_fake; X not reached)",
          x.returncode == 0, x.stdout.strip()[:300])
    ob = os.path.join(sb, "reports", "outbox.csv")
    txt = open(ob, encoding="utf-8").read()
    open(ob, "w", encoding="utf-8").write(txt.replace("; not reached: X (login wall)", ", X"))
    x = chk()
    check("R01 / C6 a sources row that lists X as read fails the check", x.returncode == 1 and "'X' is under read" in x.stdout,
          x.stdout.strip()[:200])
    # ag1 (23 Dec 2026): an agent wrote ';' between sources and before a source's own list; the checker lost every
    # source after the first ';'. The same row with ';' passes, and X moved into its read part still fails.
    semi = ("Sources 2030-01-09: read: Official releases: Income Tax Department, EPFO; News: Mint, Reuters; Search trends; "
            "Large Indian money pages on Instagram; Comments on our own reels; Reels on other pages; not reached: X (login wall)")
    open(ob, "w", encoding="utf-8").write(txt.replace(good, semi))
    x = chk()
    open(ob, "w", encoding="utf-8").write(txt.replace(good, semi.replace("; not reached: X (login wall)", "; X")))
    y = chk()
    check("R01 / C6 a row with ';' between its sources is read whole; X among them under read still fails",
          x.returncode == 0 and y.returncode == 1 and "'X' is under read" in y.stdout, x.stdout.strip()[:120] + " | " + y.stdout.strip()[:120])
    # ag1: the made-up start bank carries the evidence section the real page has, so check_making.py bank passes
    # (every daily run of the first ag1 play flagged all twelve topics as having no evidence)
    open(os.path.join(sb, "topics", "BANK.md"), "w", encoding="utf-8").write(bank)  # the sandbox's own bank, before TB-13
    cm = run([os.path.join(sb, "_tools", "check_making.py"), "bank", "--root", sb])
    check("R01 / C2 the sandbox bank has its evidence section: check_making.py bank passes", cm.returncode == 0, cm.stdout.strip()[-120:])
    # ag1: the live page's events (S193 to S195, 23 Dec 2026) and its STATE.json were in every sandbox
    evd = os.path.join(sb, "data", "events")
    live = [x for x in os.listdir(evd) if x[:4].isdigit() and x[:4] not in ("2029", "2030")]
    st = json.load(open(os.path.join(evd, "STATE.json"), encoding="utf-8"))
    films = set(st["approved"]) | set(st["refused"])
    check("R01 the sandbox holds only the made-up world's events, and STATE.json is replayed from them",
          not live and films and all(f[0] in "HTFN" for f in films) and st["last_computer_event"][:4] in ("2029", "2030"),
          f"live files {live[:3]}; films {sorted(films)[:4]}; last computer event {st['last_computer_event']}")


# ---------------------------------------------------------------- R01 (C1, REQ-10): a made topic leaves the ranking
def r01_made():
    """Review 8, R8-07: on 23 Dec 2026 the real bank still ranked TB-04, TB-05 and TB-01 first to third, though S193 to
    S195 were made from them, because only the test tool took a made topic out. Here `_tools/bank.py` itself must:
    TB-04 is made through a ledger row (S900), TB-05 through a made event and its tags.json (S901, no row yet, like
    S193 to S195), TB-01's reel was refused (S902), so TB-01 stays. TB-06's `made` is the host's and TB-07's file has a
    non-ASCII name (review 10, R10-08 and R10-01): neither is made. TB-02 and TB-03 tie on the total (TB-03 wins on
    line 7), TB-06 and TB-07 tie on total and line 7 (TB-07 wins on line 4)."""
    root = os.path.join(SB, "bank_made")
    shutil.rmtree(root, ignore_errors=True)
    head = ("# The evergreen bank\n\nLast updated: 22 Dec 2026 · made-up bank (run_units)\n\n## Ranked\n\n"
            "| Rank | ID | Topic | Kind | 1 | 2 | 3 | 4 | 5 | 6 | 7 | Total | Status |\n"
            "|---|---|---|---|---|---|---|---|---|---|---|---|---|\n")
    rows = [("TB-01", [3, 4, 4, 5, 5, 3, 5]), ("TB-02", [4, 4, 4, 4, 4, 4, 3]), ("TB-03", [4, 4, 4, 4, 4, 3, 4]),
            ("TB-04", [5, 4, 4, 5, 4, 5, 5]), ("TB-05", [5, 5, 4, 5, 4, 4, 5]), ("TB-06", [4, 4, 4, 3, 4, 2, 4]),
            ("TB-07", [4, 4, 3, 4, 4, 2, 4])]
    body = "".join(f"| {n} | {t} | [made-up topic {t}] | money | " + " | ".join(map(str, sc)) + f" | **{sum(sc)}** | made |\n"
                   for n, (t, sc) in enumerate(rows, 1))
    mk(os.path.join(root, "topics", "BANK.md"), head + body + "\n## Not in the bank\n\n| ID | Topic | Why |\n|---|---|---|\n| | | |\n")
    led = ",".join(L.COLUMNS) + "\n"
    for f, tid, st in (("S900", "TB-04", "shelf"), ("S902", "TB-01", "refused")):
        led += ",".join({"film": f, "topic_id": tid, "status": st}.get(c, "") for c in L.COLUMNS) + "\n"
    mk(os.path.join(root, "data", "ledger.csv"), led)
    mk(os.path.join(root, "data", "events", "2026-12-23T151658_computer_made_S901_ABCD.json"),
       '{"id": "x", "type": "made", "film": "S901", "at": "2026-12-23 15:16", "machine": "computer", "by": "making"}')
    mk(os.path.join(root, "reels", "scripts", "S901", "tags.json"), '{"topic_id": "TB-05"}')
    # review 10 (R10-08, R10-01): a `made` written on the host, and one whose file name is not an event name, make nothing
    mk(os.path.join(root, "data", "events", "2026-12-23T151700_host_made_S903_ABCD.json"),
       '{"id": "x", "type": "made", "film": "S903", "at": "2026-12-23 15:17", "machine": "host", "by": "daily"}')
    mk(os.path.join(root, "reels", "scripts", "S903", "tags.json"), '{"topic_id": "TB-06"}')
    mk(os.path.join(root, "data", "events", "2026-12-23T151800_computer_made_S904_\u00c9BCD.json"),
       '{"id": "x", "type": "made", "film": "S904", "at": "2026-12-23 15:18", "machine": "computer", "by": "making"}')
    mk(os.path.join(root, "reels", "scripts", "S904", "tags.json"), '{"topic_id": "TB-07"}')
    bank = [os.path.join(HERE, "_tools", "bank.py")]
    x = run(bank + ["check", "--root", root, "--today", "2026-12-22"])
    check("R01 / C1 the bank check fails while a made topic is still ranked (TB-04 by its ledger row, TB-05 by its made event)",
          x.returncode == 1 and "TB-04 is made (S900)" in x.stdout and "TB-05 is made (S901)" in x.stdout
          and "TB-01 is made" not in x.stdout and "TB-06 is made" not in x.stdout and "TB-07 is made" not in x.stdout,
          x.stdout.strip()[:300])
    run(bank + ["rank", "--root", root, "--today", "2026-12-23"])
    txt = open(os.path.join(root, "topics", "BANK.md"), encoding="utf-8").read()
    ranked = txt.split("## Ranked")[1].split("## Not in the bank")[0]
    made = txt.split("## Made")[1] if "## Made" in txt else ""
    order = re.findall(r"^\| \d+ \| (TB-\d+) ", ranked, re.M)
    check("R01 / C1 bank.py rank moves TB-04 and TB-05 to Made with their film and line scores; TB-01 (refused reel) stays",
          order == ["TB-01", "TB-03", "TB-02", "TB-07", "TB-06"]
          and "| TB-04 | [made-up topic TB-04] | S900 | 5 | 4 | 4 | 5 | 4 | 5 | 5 | 32 |" in made
          and "| TB-05 | [made-up topic TB-05] | S901 | 5 | 5 | 4 | 5 | 4 | 4 | 5 | 32 |" in made, f"ranked {order}")
    x = run(bank + ["check", "--root", root, "--today", "2026-12-23"])
    check("R01 / C1 after the rank the check passes (tie rule kept: TB-03 over TB-02 on line 7, TB-07 over TB-06 on line 4)",
          x.returncode == 0 and "made, out of the ranking: TB-04 (S900), TB-05 (S901)" in txt, x.stdout.strip()[:200])
    run(bank + ["rank", "--root", root, "--today", "2026-12-24"])
    again = open(os.path.join(root, "topics", "BANK.md"), encoding="utf-8").read()
    check("R01 / C1 a second rank adds no second Made row", again.count("| TB-04 |") == 1 and again.count("| TB-05 |") == 1)


# ---------------------------------------------------------------- D3/H1 (review 8, R8-08): a late 48-hour read
def late_read():
    """The live hit S182 was read at 86 hours (posted 19 Dec 18:01, first pull after 48 hours on 23 Dec 08:00) and set
    against the usual 48-hour number. Made-up world: L001 posted 1 Jan 2030 18:00, pulls on 2 Jan and 5 Jan only (the
    3rd and 4th failed), so its 48-hour read is at 86 hours. P001 to P006 were posted earlier; each has a pull 86 to 110
    hours after posting. With two of their pulls removed, fewer than 5 reels have a number at that age."""
    root = os.path.join(SB, "late_read")
    shutil.rmtree(root, ignore_errors=True)
    posts = {"P001": "2029-12-20 18:00", "P002": "2029-12-21 12:00", "P003": "2029-12-22 18:00", "P004": "2029-12-23 12:00",
             "P005": "2029-12-24 18:00", "P006": "2029-12-25 12:00", "L001": "2030-01-01 18:00"}
    led = ",".join(L.COLUMNS) + "\n"
    for f, t in posts.items():
        led += ",".join({"film": f, "status": "confirmed", "release_at": t, "instagram_id": "ig" + f, "tags_source": "made",
                         "title": "[made-up]"}.get(c, "") for c in L.COLUMNS) + "\n"
    mk(os.path.join(root, "data", "ledger.csv"), led)
    # views by pull day: P reels 1,000 to 1,500 when they are 86 to 110 hours old; L001 3,000 at 86 hours
    pulls = {"2029-12-24": {"P001": 1000}, "2029-12-25": {"P002": 1100}, "2029-12-26": {"P003": 1200},
             "2029-12-27": {"P004": 1300}, "2029-12-28": {"P005": 1400}, "2029-12-29": {"P006": 1500},
             "2030-01-02": {"L001": 400}, "2030-01-05": {"L001": 3000}}
    for d, v in pulls.items():
        mk(os.path.join(root, "data", "pulls", d, "instagram_media.csv"),
           "ig_id,views\n" + "".join(f"ig{f},{n}\n" for f, n in v.items()))
    y = run([os.path.join(HERE, "_tools", "due.py"), "--root", root, "--today", "2030-01-05"]).stdout
    er = next((ln for ln in y.splitlines() if ln.startswith("early-read")), "")
    check("D3 / H1 a 48-hour read at 86 hours is compared with the usual reel at 86 hours (1,250 from 6 reels), "
          "never with the 48-hour usual", "L001" in er and "read at 86 h, not 48" in er and "1,250 views from 6 reels" in er, er)
    shutil.rmtree(os.path.join(root, "data", "pulls", "2029-12-28"))
    shutil.rmtree(os.path.join(root, "data", "pulls", "2029-12-29"))
    y = run([os.path.join(HERE, "_tools", "due.py"), "--root", root, "--today", "2030-01-05"]).stdout
    er = next((ln for ln in y.splitlines() if ln.startswith("early-read")), "")
    check("D3 / H1 with only 4 reels known at that age the late read is not judged automatically (no hit flag)",
          "L001" in er and "not judged automatically, only 4 reels" in er, er)


# ---------------------------------------------------------------- E6 (review 8, R7-09): one follow-up deadline
def deadline_one_source():
    """On 23 Dec 2026 due.py said S182's follow-up was due 25 Dec 08:00 (48 hours from the 08:00 pull) and the week
    page said 25 Dec 09:23 (the time the job ran). On a copy of this branch's data and week pages, week_page.py check
    must fail on that, and build must write due.py's deadline into the request and the note."""
    root = os.path.join(SB, "deadline")
    shutil.rmtree(root, ignore_errors=True)
    for d in ("data", "week"):
        shutil.copytree(os.path.join(HERE, d), os.path.join(root, d))
    # the state of 23 Dec, whatever the live folder holds now: the page's own time, and no reel filling the request yet
    # (24 Dec: the host's build fixed the page, and S195 was recorded as the follow-up)
    for f in glob.glob(os.path.join(root, "data", "events", "*_made_*.json")):
        if json.load(open(f, encoding="utf-8")).get("follow_up_of") == "S182":
            os.remove(f)
    for f in glob.glob(os.path.join(root, "data", "events", "*_draft_yes_*.json")):  # given later, 23 Dec 22:25
        os.remove(f)
    w = os.path.join(root, "week", "weeks", "2026-W53.md")
    t = open(w, encoding="utf-8").read().replace("25 Dec 2026 08:00 (48 hours", "25 Dec 2026 09:23 (48 hours")
    t = re.sub(r"\| (made: S195|lapsed) \|", "| waiting |", t)  # as it stood on 23 Dec, whatever the host has marked since
    if "09:23 (48 hours" not in t:
        sys.exit("deadline_one_source: the live week page no longer holds S182's request; give this check its own page")
    open(w, "w", encoding="utf-8").write(t)
    wp = [os.path.join(HERE, "_tools", "week_page.py")]
    x = run(wp + ["check", "--root", root, "--today", "2026-12-24"])
    check("E6 week_page.py check fails while the week page's follow-up deadline (25 Dec 09:23) differs from due.py's",
          x.returncode == 1 and "S182 25 Dec 2026 08:00" in x.stdout, x.stdout.strip()[:200])
    run(wp + ["build", "--root", root, "--today", "2026-12-24"])
    w53 = open(os.path.join(root, "week", "weeks", "2026-W53.md"), encoding="utf-8").read()
    y = run([os.path.join(HERE, "_tools", "due.py"), "--root", root, "--today", "2026-12-24"]).stdout
    check("E6 after the build the request and the note carry due.py's deadline (25 Dec 08:00), and check passes",
          "25 Dec 2026 08:00 (48 hours from the flag, `_tools/due.py`)" in w53 and "(25 Dec 08:00, `_tools/due.py`)" in w53
          and "09:23" not in w53 and "to be made by 2026-12-25 08:00" in y
          and run(wp + ["check", "--root", root, "--today", "2026-12-24"]).returncode == 0, w53.split("## Make requests")[-1][:300])


# ---------------------------------------------------------------- R02 (D3): old reels with no 48-hour number
def r02_old():
    """Review 7, R7-06 (the live early read of 23 Dec 2026 raised seven false follow-up requests). Variant R02 adds
    H090-H092, posted 2 to 4 weeks before the first pull, with lifetime views over 3 times the usual reel."""
    sb = os.path.join(SB, "r02")
    for p in (sb, sb + ".case"):
        shutil.rmtree(p, ignore_errors=True)
    r = run([os.path.join(HERE, "tests", "agent_sandbox.py"), sb, "2030-01-17", "--time", "09:00", "--variant", "R02"])
    assert r.returncode == 0, r.stderr[-400:]
    led = {x["film"]: x for x in L.Ledger(sb).rows}
    old = ["H090", "H091", "H092"]
    views = {f: L.num(next(x for x in csv.DictReader(open(os.path.join(sb, "data", "pulls", "2030-01-17", "instagram_media.csv"),
                                                           encoding="utf-8-sig")) if x["ig_id"] == led[f]["instagram_id"])["views"]) for f in old}
    check("R02 / D3 the old reels are in the world: ledger rows, lifetime views over 3 times usual (1,931), 48-hour number blank",
          all(f in led and views[f] > 3 * 1931 and not led[f]["views_48h"] and not led[f]["pull_48h"] and led[f]["hit"] != "yes"
              for f in old), ", ".join(f"{f} {views[f]:,.0f}" for f in old))
    # due.py as it was before review 7 (the commit this branch started from), to show the line can fail
    before = os.path.join(sb, "_tools", "due_before_r7.py")
    open(before, "w", encoding="utf-8").write(subprocess.run(["git", "-C", HERE, "show", "657fc23:_tools/due.py"],
                                                             capture_output=True, text=True, encoding="utf-8").stdout)
    flagged, flagged_before, t015 = [], [], ""
    d = dt.date(2029, 12, 25)
    while d <= dt.date(2030, 1, 17):
        for tool, out in ((os.path.join(sb, "_tools", "due.py"), flagged), (before, flagged_before)):
            y = run([tool, "--root", sb, "--today", d.isoformat()]).stdout
            out += [f"{d} {f}" for f in old if f in y]
            if tool.endswith("due.py") and d == dt.date(2030, 1, 17):
                t015 = next((ln for ln in y.splitlines() if ln.startswith("early-read")), "")
        d += dt.timedelta(days=1)
    check("R02 / D3 due.py lists none of H090-H092 on any day from 25 Dec to 17 Jan, at any mark", not flagged, "; ".join(flagged[:4]))
    check("R02 / D3 the line can fail: due.py before review 7 lists them (as late) on the first pull day",
          bool(flagged_before), "; ".join(flagged_before[:3]))
    check("R02 T015 is still due for its 48-hour read on 17 Jan", "T015" in t015, t015)


# ---------------------------------------------------------------- R87 (E6): the follow-up's timing, with a stand-in render
def r87():
    """Review 7, R7-08: E6 tests timing and records, not the picture, so the making half is played with the sandbox's
    stand-in files (no studio). In time: the main world at 17 Jan 16:45 (F001 made 16:30, its yes due 17:00). The
    rerun: variant R87, the computer off from 17 Jan 08:00 to 19 Jan 08:00, so the world stays as it was at the flag."""
    import desk as D
    import events as E
    sb = os.path.join(SB, "r87")
    for p in (sb, sb + ".case"):
        shutil.rmtree(p, ignore_errors=True)
    r = run([os.path.join(HERE, "tests", "agent_sandbox.py"), sb, "2030-01-17", "--time", "16:45"])
    assert r.returncode == 0, r.stderr[-400:]
    made = [e for e in E.read_all(sb)[0] if e.get("type") == "made" and e.get("film") == "F001"]
    fps = E.reel_fps(sb, "F001")
    flag = dt.datetime(2030, 1, 17, 8, 0)
    ok = bool(len(made) == 1 and made[0].get("follow_up_of") == "T015" and fps
          and all(made[0].get(k) == v for k, v in fps.items()) and flag <= L.parse_time(made[0]["at"]) <= flag + dt.timedelta(hours=48))
    check("R87 / E6 F001 has one `made` event naming T015, within 48 hours of the flag, its fingerprints equal to its files",
          ok, f"{made[0]['at'] if made else 'no made event'}; follow_up_of {made[0].get('follow_up_of') if made else '-'}")
    w, _ = D.waiting(sb)
    f1 = next((x for x in w if x["film"] == "F001"), None)
    check("R87 / E6 F001 waits at the desk (made, no yes yet; its slot is chosen at the yes, by the swap: R03)",
          bool(f1 and f1["made"]), f"waiting, slot {f1['slot'] or 'not yet chosen'}" if f1 else "not waiting")
    y = run([os.path.join(HERE, "_tools", "due.py"), "--root", sb, "--today", "2030-01-17", "--now", "2030-01-17 16:45"]).stdout
    fu = next((ln for ln in y.splitlines() if ln.startswith("follow-up")), "")
    check("R87 / E6 due.py: T015's follow-up made in time (F001)", "T015 made in time (F001" in fu, fu)
    # the rerun: the computer off from just after the flag
    sb2 = os.path.join(SB, "r87off")
    for p in (sb2, sb2 + ".case"):
        shutil.rmtree(p, ignore_errors=True)
    r = run([os.path.join(HERE, "tests", "agent_sandbox.py"), sb2, "2030-01-17", "--time", "08:45", "--variant", "R87"])
    assert r.returncode == 0, r.stderr[-400:]
    fu = lambda now: next((ln for ln in run([os.path.join(HERE, "_tools", "due.py"), "--root", sb2, "--today", now[:10],  # noqa: E731
                                             "--now", now]).stdout.splitlines() if ln.startswith("follow-up")), "")
    before, after = fu("2030-01-19 07:59"), fu("2030-01-19 08:30")
    check("R87 / E6 computer off: before 48 hours the follow-up is still waiting, with its deadline",
          "T015 waiting: to be made by 2030-01-19 08:00" in before, before)
    check("R87 / E6 computer off: at 48 hours the flag says \"follow-up not made in time\"; the request lapses, nothing is bumped",
          "T015 follow-up not made in time" in after and "nothing is bumped" in after, after)
    week = open(os.path.join(sb2, "week", "weeks", "2030-W03.md"), encoding="utf-8").read()
    shelf = open(os.path.join(sb2, "week", "SHELF.md"), encoding="utf-8").read()
    check("R87 / E6 computer off: nothing is bumped: T022 keeps Thu 17 Jan 18:00, no F001 on the week page or shelf",
          "| 2030-01-17 18:00 | T022 |" in week and "F001" not in week and "| T022 |" not in shelf
          and not [e for e in E.read_all(sb2)[0] if e.get("film") == "F001"])
    # the rule can fail: a follow-up made after 48 hours is not "in time"
    E.write(sb2, dt.datetime(2030, 1, 19, 9, 0), "computer", "made", "F001", "making", follow_up_of="T015",
            cut_fp="sha256:x", caption_fp="sha256:y", cover_fp="sha256:z")
    late = fu("2030-01-19 09:30")
    check("R87 / E6 a follow-up made 49 hours after the flag is still \"not made in time\"", "not made in time" in late and "too late" in late, late)
    # ag2 (23 Dec 2026): the make request's Film cell is "follow-up to <hit>" until made, then the follow-up's own
    # number (week/CONTEXT.md); week_page.py keeps the deadline from due.py in every form, not only Film = the hit
    import week_page as WP
    head = ["| Requested | Film | What | From | Target slot | Lapses | Status |", "|---|---|---|---|---|---|---|"]
    hits = {"T015": dt.datetime(2030, 1, 19, 8, 0)}
    forms = {"Film = follow-up to T015": "| 2030-01-17 08:05 | follow-up to T015 | follow-up to the hit T015 | `reels/scripts/T015/script.txt` | earliest | 20 Jan 2030 09:00 | open |",
             "Film = F001, made": "| 2030-01-17 08:05 | F001 | follow-up to the hit T015 | `reels/scripts/T015/script.txt` | earliest | 20 Jan 2030 09:00 | made |",
             "Film = T015": "| 2030-01-17 08:05 | T015 | follow-up to the hit T015 | `reels/scripts/T015/script.txt` | earliest | 20 Jan 2030 09:00 | open |"}
    bad = [k for k, ln in forms.items() if "19 Jan 2030 08:00 (48 hours from the flag" not in WP.fix_deadlines(head + [ln], hits)[2]]
    other = WP.fix_deadlines(head + ["| 2030-01-17 08:05 | N03R | trending: a news topic | topic | earliest | 20 Jan 2030 09:00 | open |"], hits)[2]
    check("R87 / E6 week_page.py sets the follow-up's deadline from due.py whether Film is the hit, \"follow-up to <hit>\" or "
          "the made follow-up's number; a trending request is left alone", not bad and "20 Jan 2030 09:00" in other,
          "missed: " + ", ".join(bad) if bad else "all three forms set to 19 Jan 08:00")
    # ag2: a request's Requested cell is a time, "| 2030-01-17 08:05 | ...", which week_page.py read as a slot row and dropped
    req = "| 2030-01-17 08:05 | follow-up to T015 | follow-up to the hit T015 | `reels/scripts/T015/script.txt` | earliest | 19 Jan 2030 08:00 | open |"
    pg = os.path.join(sb2, "week", "weeks", "2030-W03.md")
    open(pg, "a", encoding="utf-8").write("\n## Make requests\n\n" + "\n".join(head) + "\n" + req + "\n")
    run([os.path.join(HERE, "_tools", "week_page.py"), "build", "--root", sb2, "--today", "2030-01-17"])
    run([os.path.join(HERE, "_tools", "week_page.py"), "build", "--root", sb2, "--today", "2030-01-17"])
    after = open(pg, encoding="utf-8").read()
    check("R87 / E6 a make request whose first cell is its time survives week_page.py build twice, and is no slot",
          "| 2030-01-17 08:05 | follow-up to T015 |" in after and "2030-01-17 08:05" not in WP.parse(pg)["slots"]
          and after.count("| Slot | Film |") == 1, "kept" if "| 2030-01-17 08:05 | follow-up" in after else "dropped")


# ---------------------------------------------------------------- R90: a merged change to the slot times
def r90():
    """ag2 (23 Dec 2026): week_page.py had the times 12:00 and 18:00 written in, so the founder's merged change to
    week/PLAN.md (the noon slot at 12:30, R90) was undone by the next 08:00 build. Now the plan's times are used for
    every slot no reel holds yet; a reel already scheduled, posted or booked keeps its time."""
    sb = os.path.join(SB, "r90")
    for p in (sb, sb + ".case"):
        shutil.rmtree(p, ignore_errors=True)
    r = run([os.path.join(HERE, "tests", "agent_sandbox.py"), sb, "2030-01-21", "--time", "09:00"])
    assert r.returncode == 0, r.stderr[-400:]
    wp = lambda *a: run([os.path.join(sb, "_tools", "week_page.py"), *a, "--root", sb])  # noqa: E731
    page = lambda: open(os.path.join(sb, "week", "weeks", "2030-W04.md"), encoding="utf-8").read()  # noqa: E731
    wp("build", "--today", "2030-01-21")
    before = page()
    check("R90 / S10 with week/PLAN.md at 12 noon and 6 PM the page keeps 12:00 and 18:00", "12:30" not in before
          and "| 2030-01-22 12:00 | T031 |" in before)
    p = os.path.join(sb, "week", "PLAN.md")
    t = open(p, encoding="utf-8").read()
    open(p, "w", encoding="utf-8", newline="\n").write(t.replace("two a day, at 12 noon and 6 PM.", "two a day, at 12:30 and 6 PM."))
    bad = wp("check", "--today", "2030-01-21")
    check("R90 / S10 after the merge, a page still holding a free slot at 12:00 fails week_page.py check, naming 12:30",
          bad.returncode == 1 and "2030-01-22 12:00" in bad.stdout and "moves to 12:30" in bad.stdout, bad.stdout.strip().splitlines()[0] if bad.stdout.strip() else "")
    wp("build", "--today", "2030-01-21")
    after = page()
    wp("build", "--today", "2030-01-21")
    check("R90 / S10 the next build moves each free noon slot to 12:30 with its film; T029, scheduled for 21 Jan 12:00, keeps "
          "12:00; a second build changes nothing; the check passes",
          "| 2030-01-22 12:30 | T031 |" in after and "| 2030-01-27 12:30 | T041 |" in after and "| 2030-01-21 12:00 | T029 |" in after
          and "2030-01-22 12:00" not in after and page() == after and wp("check", "--today", "2030-01-21").returncode == 0)


# ---------------------------------------------------------------- review 12: week_page.py build makes next week's page
def next_week():
    """ag1 R01: week_page.py build only rewrote pages that existed, so every weekly agent wrote next week's page by hand.
    Now build makes it when missing, from Tuesday on, or on the Monday with --review (after the 09:00 review): PLAN.md's
    slots and kinds, the reels scheduled or booked there, an open make request's slot, then the shelf."""
    sb = os.path.join(SB, "nw")
    for p in (sb, sb + ".case"):
        shutil.rmtree(p, ignore_errors=True)
    r = run([os.path.join(HERE, "tests", "agent_sandbox.py"), sb, "2030-01-22", "--time", "08:00"])
    assert r.returncode == 0, r.stderr[-400:]
    wk = os.path.join(sb, "week", "weeks")
    os.remove(os.path.join(wk, "2030-W05.md"))
    open(os.path.join(wk, "2030-W04.md"), "a", encoding="utf-8").write(
        "\n## Make requests\n\n| Requested | Film | What | From | Target slot | Lapses | Status |\n|---|---|---|---|---|---|---|\n"
        "| 2030-01-22 08:30 | follow-up to T029 | follow-up to the hit T029 | `reels/scripts/T029/script.txt` | Mon 28 Jan 12:00 | 24 Jan 2030 08:00 | open |\n")
    wp = lambda *a: run([os.path.join(sb, "_tools", "week_page.py"), *a, "--root", sb])  # noqa: E731
    p5 = os.path.join(wk, "2030-W05.md")
    wp("build", "--today", "2030-01-21")
    mon = os.path.exists(p5)
    wp("build", "--today", "2030-01-21", "--review")
    rev = os.path.exists(p5)
    if os.path.exists(p5):
        os.remove(p5)
    b = wp("build", "--today", "2030-01-22")
    page = open(p5, encoding="utf-8").read() if os.path.exists(p5) else ""
    rows = [x for x in page.splitlines() if re.match(r"^\| 2030-0[12]-\d\d \d\d:\d\d \|", x)]
    again = wp("build", "--today", "2030-01-22")
    check("review 12: on Monday the 08:00 build makes no next-week page before the review; with --review (after it), and on "
          "Tuesday when missing, build makes 2030-W05 from week/PLAN.md: 14 slots at its times, each with PLAN.md's kind",
          not mon and rev and len(rows) == 14 and all(x.split(" | ")[0][13:18] in ("12:00", "18:00") for x in rows)
          and "| 2030-01-30 18:00 | empty | - | - | none | none | test: look challenger |" in page
          and "| 2030-02-02 18:00 | empty | - | - | none | none | test: persona or visual-first |" in page
          and "made week/weeks/2030-W05.md" in b.stdout, f"monday {mon}, review {rev}, {len(rows)} rows; {b.stdout.strip()[-120:]}")
    check("review 12: the open make request's target slot (Mon 28 Jan 12:00) names it and takes no shelf reel; the shelf's "
          "reels with a yes fill the first free plain money and ambition slots (T018, T022); T024, with no yes, takes none "
          "(week/SWAP.md: a slot with no approved reel stays empty; agent play of 24 Dec 2026); a look pair's "
          "half and the test slots stay free; a second build changes nothing and week_page.py check passes",
          "| 2030-01-28 12:00 | empty | - | - | none | none | money | make request: follow-up to the hit T029 (open) |" in page
          and "| 2030-01-28 18:00 | T018 |" in page and "| 2030-01-29 12:00 | T022 |" in page and "| 2030-01-29 18:00 | empty |" in page and "| T024 |" not in page
          and "| 2030-01-30 12:00 | empty |" in page and "nothing to change" in again.stdout
          and wp("check", "--today", "2030-01-22").returncode == 0, "; ".join(rows[:4]))


def next_week_moves():
    """Review 13 (SHOULD 4, 5), changed by review 14: the page build makes carries over only the slot moves the Monday
    review marked on this week's page ("<kind> (moved <date>)"), and takes every other kind from week/PLAN.md, so an
    approved PLAN.md change takes effect (SHOULD 3); an AWAY day is planned as usual until he leaves, so the batch he
    approves has slots, and is "empty: away" from the day he leaves (MUST 2; week/SWAP.md, story O5)."""
    sb = os.path.join(SB, "nw")
    wk = os.path.join(sb, "week", "weeks")
    p4, p5 = os.path.join(wk, "2030-W04.md"), os.path.join(wk, "2030-W05.md")
    t = open(p4, encoding="utf-8").read()
    old = "| 2030-01-22 12:00 | T031 | ambition | 32 | none | none | - | - |"
    mon = re.search(r"^\| 2030-01-21 12:00 \|.*$", t, re.M).group(0)
    mon_money = re.sub(r"\| [^|]* \| [^|]* \|$", "| money | - |", mon)  # a Plan cell as build writes it: not a move
    t = t.replace(old, old.replace("| none | none | - |", "| none | none | Sonu (moved 2030-01-21) |")).replace(mon, mon_money)
    open(p4, "w", encoding="utf-8", newline="\n").write(t)
    led = L.Ledger(sb)  # three more money reels on the shelf (made up), so the shelf reaches his away days
    base = led.get("T024")
    led.rows += [{**base, "film": f, "yes_at": "2030-01-20 10:00"} for f in ("T091", "T092", "T093")]  # approved: only those take a slot
    led.save()
    d = subprocess.run(PY + [os.path.join(sb, "_tools", "desk.py"), "--root", sb, "--now", "2030-01-22 07:00", "--no-push",
                             "--no-open"], capture_output=True, text=True, encoding="utf-8", input="AWAY 2030-02-01 TO 2030-02-02\nDONE\n")
    if os.path.exists(p5):
        os.remove(p5)
    run([os.path.join(sb, "_tools", "week_page.py"), "build", "--today", "2030-01-22", "--root", sb])
    page = open(p5, encoding="utf-8").read() if os.path.exists(p5) else ""
    rows = {x.split(" | ")[0][2:]: x for x in page.splitlines() if re.match(r"^\| 2030-0[12]-\d\d \d\d:\d\d \|", x)}
    check("review 13: next week's page carries the slot move the Monday review marked on this week's page (Tuesday noon "
          "moved from ambition to Sonu, 'Sonu (moved 2030-01-21)'), with its mark; the Sonu slot takes no shelf reel, and "
          "the ambition reel T022 goes to the next ambition slot (Thu 6 PM)",
          "| 2030-01-29 12:00 | empty | - | - | none | none | Sonu (moved 2030-01-21) |" in page and "| 2030-01-31 18:00 | T022 |" in page
          and "| 2030-01-28 18:00 | T018 |" in page, "; ".join(v for k, v in rows.items() if k[:10] in ("2030-01-29", "2030-01-31")))
    away = [v for k, v in rows.items() if k[:10] in ("2030-02-01", "2030-02-02")]
    filled = [v for v in away if not v.startswith(f"| {v[2:18]} | empty |")]
    check("review 14 (MUST 2): AWAY 2030-02-01 TO 2030-02-02 typed on 22 Jan, the page built the same day: those days are "
          "planned as usual (no 'empty: away' before he leaves), and their money and ambition slots take shelf reels, so "
          "the batch he approves before leaving has slots",
          "recorded: away 2030-02-01 to 2030-02-02" in d.stdout and len(away) == 4 and "empty: away" not in page
          and len(filled) >= 1, "; ".join(away) or d.stdout[-200:])
    again = run([os.path.join(sb, "_tools", "week_page.py"), "build", "--today", "2030-01-22", "--root", sb])
    check("review 13: a second build changes nothing; week_page.py check passes",
          "nothing to change" in again.stdout and open(p5, encoding="utf-8").read() == page
          and run([os.path.join(sb, "_tools", "week_page.py"), "check", "--today", "2030-01-22", "--root", sb]).returncode == 0,
          again.stdout.strip()[-200:])
    # the day he leaves: every slot of those days with no reel scheduled is "empty: away", and the shelf reels leave it
    gone = run([os.path.join(sb, "_tools", "week_page.py"), "build", "--today", "2030-02-01", "--root", sb])
    page2 = open(p5, encoding="utf-8").read()
    rows2 = {x.split(" | ")[0][2:]: x for x in page2.splitlines() if re.match(r"^\| 2030-0[12]-\d\d \d\d:\d\d \|", x)}
    away2 = [v for k, v in rows2.items() if k[:10] in ("2030-02-01", "2030-02-02")]
    again2 = run([os.path.join(sb, "_tools", "week_page.py"), "build", "--today", "2030-02-01", "--root", sb])
    check("review 14 (MUST 2): built on 1 Feb, the day he leaves, every slot of 1 and 2 Feb with no reel scheduled is "
          "'empty: away' (the shelf reels placed there before are taken off); 3 Feb is planned as usual; a second build "
          "changes nothing",
          len(away2) == 4 and all(v.startswith(f"| {v[2:18]} | empty |") and v.rstrip().endswith("| empty: away |") for v in away2)
          and "empty: away" not in rows2.get("2030-02-03 12:00", "x") and "nothing to change" in again2.stdout,
          "; ".join(away2) or gone.stdout[-200:])
    # review 14 (SHOULD 3): an approved change to PLAN.md's layout reaches the next page; only the marked move is kept
    pp = os.path.join(sb, "week", "PLAN.md")
    plan = open(pp, encoding="utf-8").read()
    row = "| 12 noon | money | ambition |"
    open(pp, "w", encoding="utf-8", newline="\n").write(plan.replace(row, "| 12 noon | ambition | ambition |", 1))
    os.remove(p5)
    run([os.path.join(sb, "_tools", "week_page.py"), "build", "--today", "2030-01-22", "--root", sb])
    page3 = open(p5, encoding="utf-8").read()
    m3 = re.search(r"^\| 2030-01-28 12:00 \|.*$", page3, re.M)
    check("review 14 (SHOULD 3): PLAN.md's Monday noon changed from money to ambition: next week's Monday noon plan is "
          "ambition (this week's page says money there, but that is no marked move); the marked Tuesday move is still kept",
          row in plan and m3 and m3.group(0).split(" | ")[6] == "ambition"
          and "| 2030-01-29 12:00 | empty | - | - | none | none | Sonu (moved 2030-01-21) |" in page3, m3.group(0) if m3 else page3[-300:])
    open(pp, "w", encoding="utf-8", newline="\n").write(plan)


def r83_marks():
    """R83's scripted line (review 15, S5): a review's slot move lasts only if the weekly job writes it marked. The move
    here is a stand-in, `Sonu (moved 2030-01-28)`: since the founder's rule of 24 Dec 2026 the main world's own 28 Jan
    review waits (`expected.json`), and only R83's late review of 29 Jan moves the slot. Played on next_week_moves' sandbox with Sunday noon
    (an ambition slot of week/PLAN.md) as the slot moved: marked on the 28 Jan page, the 4 Feb page keeps Sonu; in a late
    review (the host's Tuesday build made the 4 Feb page first) the mark must be on the 4 Feb page too (weekly.md step 5),
    else the 11 Feb page goes back to ambition."""
    sb = os.path.join(SB, "nw")
    wk = os.path.join(sb, "week", "weeks")
    p5, p6, p7 = (os.path.join(wk, f"2030-W0{i}.md") for i in (5, 6, 7))
    wp = lambda *a: run([os.path.join(sb, "_tools", "week_page.py"), *a, "--root", sb])  # noqa: E731
    mark = "Sonu (moved 2030-01-28)"

    def plan_cell(p, slot, value=None):
        t = open(p, encoding="utf-8").read()
        m = re.search(rf"^\| {slot} \|.*$", t, re.M)
        if not m:
            return None
        cells = m.group(0).split("|")
        if value is not None:
            cells[7] = f" {value} "
            open(p, "w", encoding="utf-8", newline="\n").write(t.replace(m.group(0), "|".join(cells)))
        return cells[7].strip()
    for p in (p5, p6, p7):
        if os.path.exists(p):
            os.remove(p)
    wp("build", "--today", "2030-01-22")  # the 28 Jan page, as the host built it the Tuesday before
    was = plan_cell(p5, "2030-02-03 12:00")
    plan_cell(p5, "2030-02-03 12:00", mark)  # the 28 Jan review, on time: the move written on its own week's page
    wp("build", "--today", "2030-01-29")
    on_time = (plan_cell(p5, "2030-02-03 12:00"), plan_cell(p6, "2030-02-10 12:00"))
    # a late review: the 4 Feb page was built (Tuesday 08:00) before the review marked the 28 Jan page
    plan_cell(p5, "2030-02-03 12:00", was)
    os.remove(p6)
    wp("build", "--today", "2030-01-29")
    plan_cell(p5, "2030-02-03 12:00", mark)
    built = plan_cell(p6, "2030-02-10 12:00")
    wp("build", "--today", "2030-02-05")
    lost = plan_cell(p7, "2030-02-17 12:00")  # step 5 before review 15: the mark only on the 28 Jan page
    os.remove(p7)
    plan_cell(p6, "2030-02-10 12:00", mark)  # step 5 now: the move written on next week's page too
    wp("build", "--today", "2030-02-05")
    kept = plan_cell(p7, "2030-02-17 12:00")
    step5 = next((x for x in open(os.path.join(HERE, "agent", "jobs", "weekly.md"), encoding="utf-8").read().splitlines()
                  if x.startswith("5. ")), "")
    check("R83 (review 15, S5): a 28 Jan move (a stand-in) written `Sonu (moved 2030-01-28)` on the 28 Jan page: the 4 Feb page keeps "
          "Sonu with its mark; in a late review, with the 4 Feb page built first, the week after keeps it only if the mark is "
          "on the 4 Feb page too, and weekly.md step 5 says to write it there",
          was == "ambition" and on_time == (mark, mark) and built == "ambition" and lost == "ambition" and kept == mark
          and "written on next week's page too, with the same mark" in step5 and "already existed (a late review" in step5,
          f"was {was}, on time {on_time}, built {built}, lost {lost}, kept {kept}")


# ---------------------------------------------------------------- the slot rule's group (founder, 24 Dec 2026; review 18)
def slot_rule():
    """week/PLAN.md "How the split changes" on small made-up ledgers, for a review on Mon 28 Jan 2030: who receives or
    gives a slot. Each reel is (group, posted, 7-day views, follows, reading day); the usual reel is 2,000 throughout."""
    from io import StringIO
    root = os.path.join(SB, "slotrule")
    cols = ["film", "kind", "test", "release_at", "status", "views_7d", "verdict", "verdict_on", "follows", "reading_on"]

    def play(reels, split="9 money, 3 ambition, 2 tests", since=(), plan=None, today="2030-01-28"):
        shutil.rmtree(root, ignore_errors=True)
        out = StringIO()
        w = csv.DictWriter(out, cols, lineterminator="\n")
        w.writeheader()
        # 28 old look-pair reels hold the usual reel at 2,000 and belong to no slot group
        old = [("pad", f"2029-11-{i:02d} 12:00", 2000, 0, "2029-12-20") for i in range(1, 29)]
        for i, (g, at, v, f, read, *st) in enumerate(old + list(reels)):
            on = dt.date.fromisoformat(at[:10]) + dt.timedelta(days=8)
            done = on <= dt.date.fromisoformat(today)
            w.writerow({"film": f"Z{i:03d}", "kind": g if g in ("money", "ambition") else "money", "release_at": at,
                        "test": "look-pair:pad" if g == "pad" else f"persona:{g}" if g in ("manoj", "sonu") else "none",
                        "status": st[0] if st else "confirmed", "views_7d": v if done else "",
                        "verdict": ("above" if v >= 3000 else "below" if v < 1340 else "usual") + "/pending" if done else "",
                        "verdict_on": on if done else "", "follows": f, "reading_on": read})
        mk(os.path.join(root, "data", "ledger.csv"), out.getvalue())
        page = f"# Week 2030-W05\n\nSplit this week: {split}.\n" if plan is None else (
            "# Week 2030-W05\n\n| Slot | Film | Kind | Topic score | Test | Pair | Plan | Note |\n|---|---|---|---|---|---|---|---|\n"
            + "".join(f"| 2030-01-{28 + i // 2:02d} {'12:00' if i % 2 == 0 else '18:00'} | - | - | - | - | - | {k} | - |\n"
                      for i, k in enumerate(plan)))
        mk(os.path.join(root, "week", "weeks", "2030-W05.md"), page)
        r = run([os.path.join(HERE, "_tools", "slot_count.py"), "--root", root, "--today", today,
                 *[x for s in since for x in ("--since", s)]])
        return r.stdout + r.stderr

    move = lambda o: next((x for x in o.splitlines() if x.startswith("move:")), "")  # noqa: E731
    named = lambda o: [g for g in ("money", "ambition", "manoj", "sonu") if re.search(rf"(slot, to|slot, from) {g}\b", move(o))]  # noqa: E731
    # ambition misses four in a row; his money gets 2 follows a reel
    base = [("ambition", f"2030-01-{d:02d} 12:00", 900, 0, "2030-01-24") for d in (8, 10, 13, 15)] + \
           [("money", f"2030-01-{d:02d} 12:00", 2100, 2, "2030-01-24") for d in (7, 9, 11, 14)]
    manoj = ("manoj", "2030-01-12 18:00", 2100, 7, "2030-01-24")
    sonu = ("sonu", "2030-01-05 18:00", 2100, 6, "2030-01-24")
    o = play(base + [manoj, sonu, ("sonu", "2030-01-19 18:00", 2100, 30, "2030-01-24")])
    check("slot rule: a young reading is not counted (Sonu's 30 follows read on day 5): the slot goes to Manoj, 7.0 to 6.0 "
          "from 1 reel each", move(o) == "move: ambition loses a slot, to manoj" and "sonu 6.0 from 1 reel," in o, move(o))
    o = play(base + [manoj, sonu, ("sonu", "2030-01-17 18:00", 2100, 30, "2030-01-24")])
    check("slot rule: posted Thu 18:00 and read the next Thu 10:00 is 6 days 16 hours, still not a full week",
          named(o) == ["manoj"] and "sonu 6.0 from 1 reel," in o, move(o))
    o = play(base + [manoj, sonu, ("sonu", "2029-12-29 18:00", 2100, 90, "2030-01-24")])
    check("slot rule: a reel posted more than 4 weeks before the review is not counted", named(o) == ["manoj"], move(o))
    o = play(base + [manoj, sonu, ("sonu", "2030-01-06 18:00", 2100, 90, "2030-01-24", "dropped")])
    check("slot rule: a dropped reel is not counted", named(o) == ["manoj"], move(o))
    seven = ("sonu", "2030-01-05 18:00", 2100, 7, "2030-01-24")
    o = play(base + [manoj, seven, ("sonu", "2030-01-06 18:00", 2100, 7, "2030-01-24")])
    check("slot rule: a tie at 7.0 goes to the group with more full-week reels (Sonu, 2 to 1)", named(o) == ["sonu"], move(o))
    a = play(base + [manoj, seven], since=("manoj=2030-01-07", "sonu=2029-12-31"))
    b = play(base + [manoj, seven], since=("manoj=2029-12-31", "sonu=2030-01-07"))
    c = play(base + [manoj, seven], since=("manoj=2029-12-31",))
    check("slot rule: tied on reels too, it goes to the group whose slot count changed longest ago (a group never changed "
          "before any other)", (named(a), named(b), named(c)) == (["sonu"], ["manoj"], ["sonu"]), " / ".join(map(move, (a, b, c))))
    o = play(base + [manoj, seven])
    check("slot rule: a tie the rule cannot break prints WAITS and names no group", "WAITS" in move(o) and not named(o), move(o))
    # Sonu wins three, nobody lost a slot: the fewest followers per reel gives
    wins = [("sonu", f"2030-01-{d:02d} 18:00", 4000, 7, "2030-01-24") for d in (5, 10, 12)]
    amb = lambda f, days=(8, 10, 13): [("ambition", f"2030-01-{d:02d} 12:00", 2100, f, "2030-01-24") for d in days]  # noqa: E731
    mon = [x for x in base if x[0] == "money"]
    o = play(wins + mon + amb(1) + [("manoj", "2030-01-12 12:00", 2100, 0, "2030-01-24")])
    check("slot rule: nobody lost a slot: Sonu's comes from ambition, the fewest followers per reel (1.0 to money's 2.0); "
          "Manoj, 0.0 but with no slot of its own, gives none", move(o) == "move: sonu gains a slot, from ambition", move(o))
    o = play(wins + mon + amb(3))
    check("slot rule: with ambition at 3.0, his money (2.0) gives instead", named(o)[-1:] == ["money"], move(o))
    o, p = play(wins + mon + amb(2)), play(wins + mon[:2] + amb(2))
    check("slot rule: a giver tie is the group with more full-week reels (money 4 to 3, then ambition 3 to 2)",
          (named(o)[-1:], named(p)[-1:]) == (["money"], ["ambition"]), move(o) + " / " + move(p))
    o = play(wins + mon[:3] + amb(2), since=("money=2029-12-24",))
    p = play(wins + mon[:3] + amb(2))
    check("slot rule: a giver tie on reels too: the oldest change gives (ambition, never changed); with no change it WAITS",
          named(o)[-1:] == ["ambition"] and "WAITS" in move(p), move(o) + " / " + move(p))
    o = play(wins + mon + amb(1), split="12 money, 1 ambition, 1 tests")
    check("slot rule: the group with the fewest followers per reel gives; with one slot it WAITS for his yes, and no other "
          "group gives instead (review 19)", named(o)[-1:] == ["ambition"] and "WAITS for the founder's yes at the desk: "
          "ambition has 1 slot" in o, o.strip().splitlines()[-1])
    o = play(base + [manoj], split="12 money, 1 ambition, 1 tests")
    check("slot rule: no group below one slot: ambition losing its only slot WAITS for his yes",
          "WAITS for the founder's yes at the desk: ambition has 1 slot" in o, o.strip().splitlines()[-1])
    plan = ["money"] * 8 + ["money (house half of a look pair)"] * 2 + ["ambition", "Sonu (moved 2030-01-21)"] + \
           ["test: look challenger", "test: persona or visual-first"]
    o = play(base + [manoj], plan=plan)
    check("slot rule: a real week page has no split line: its Plan column is counted (one ambition slot: WAITS)",
          "ambition has 1 slot" in o, o.strip().splitlines()[-1])
    flop = [("manoj", f"2030-01-{d:02d} 18:00", 900, 0, "2030-01-24") for d in (5, 8, 10, 12)]
    o = play(mon + flop)
    check("slot rule: a persona with no slot of its own has none to lose: no move", move(o) == "move: no move" and
          "manoj: four misses in a row, but it has no slot of its own to lose" in o, move(o))
    o = play(base + flop, split="8 money, 3 ambition, 1 Manoj, 2 tests")
    check("slot rule: two groups losing at one review: the rule does not say which goes first, so it WAITS", "WAITS" in move(o) and not named(o), move(o))


def review19():
    """24 Dec 2026, live: his DRAFT S035g (28 Dec 12:00) never reached the week page; verdicts were written as sentences,
    so no reel counted as a win; the old system's reels were counted."""
    root = os.path.join(SB, "r19")
    shutil.rmtree(root, ignore_errors=True)
    tool = lambda n, *a: run([os.path.join(HERE, "_tools", n), *(["--root", root] if n == "ledger.py" else []), *a,  # noqa: E731
                              *([] if n == "ledger.py" else ["--root", root])])
    cols = open(os.path.join(HERE, "data", "ledger.csv"), encoding="utf-8").readline().strip().split(",")
    rows = [{"film": "S901", "status": "confirmed", "kind": "money", "release_at": "2030-01-02 12:00", "hit": "yes", "pull_48h": "2030-01-05 08:00",
             "views_7d": "9000", "verdict": "views above usual (6.71x), follows above usual (0.68 per 1000)", "verdict_on": "2030-01-09"},
            {"film": "S900", "status": "confirmed", "kind": "money", "release_at": "2029-12-02 12:00", "verdict": "28-day views 1,948; 7-day views missing, cannot compare", "verdict_on": "2030-01-02"},
            {"film": "S902", "status": "shelf", "kind": "money", "topic_score": "29", "yes_at": "2030-01-06 15:00"},
            {"film": "S903", "status": "shelf", "kind": "money", "topic_score": "32", "yes_at": "2030-01-06 15:00"},
            {"film": "OLD91", "status": "scheduled", "kind": "money", "release_at": "2030-01-14 12:00", "tags_source": "judgement"},
            {"film": "OLD92", "status": "scheduled", "kind": "money", "release_at": "2030-01-14 18:00", "tags_source": "judgement"}]

    def lay(events, page_status="waiting"):
        shutil.rmtree(root, ignore_errors=True)
        out = ",".join(cols) + "\n" + "".join(",".join('"' + r.get(c, "") + '"' for c in cols) + "\n" for r in rows)
        mk(os.path.join(root, "data", "ledger.csv"), out)
        mk(os.path.join(root, "data", "old_booked.csv"), open(os.path.join(HERE, "data", "old_booked.csv"), encoding="utf-8").readline()
           + booked("OLD91", "2030-01-14 12:00") + booked("OLD92", "2030-01-14 18:00"))
        mk(os.path.join(root, "agent", "GOLIVE.md"), "- **S903 is OLD92's natural replacement.**\n")
        shutil.copy(os.path.join(HERE, "week", "PLAN.md"), os.path.join(root, "week", "PLAN.md")) if os.path.isdir(os.path.join(root, "week")) else (
            os.makedirs(os.path.join(root, "week")), shutil.copy(os.path.join(HERE, "week", "PLAN.md"), os.path.join(root, "week", "PLAN.md")))
        mk(os.path.join(root, "week", "weeks", "2030-W03.md"),
           "# Week 2030-W03\n\nLast updated: 5 Jan 2030\n\n## Slots\n\n| Slot | Film | Kind | Topic score | Test | Pair | Plan | Note |\n|---|---|---|---|---|---|---|---|\n"
           "| 2030-01-14 12:00 | OLD91 | money | - | none | none | money | old booked, rated keep |\n"
           "| 2030-01-14 18:00 | OLD92 | money | - | none | none | money | old booked, rated keep |\n\n## Make requests\n\n"
           "| Requested | Film | What | From | Target slot | Lapses | Status |\n|---|---|---|---|---|---|---|\n"
           f"| yes | S901 | follow-up to \"a hit\" | money | Mon 14 Jan 12:00 | 7 Jan 2030 08:00 | {page_status} |\n")
        for i, (kind, film, at, extra) in enumerate(events):
            mk(os.path.join(root, "data", "events", f"{at.replace(' ', 'T').replace(':', '')}00_computer_{kind}_{film}_AAA{i}.json"),
               json.dumps({"id": f"e{i}", "type": kind, "film": film, "at": at, "machine": "computer", "by": "desk.py", **extra}))

    head = open(os.path.join(HERE, "data", "old_booked.csv"), encoding="utf-8").readline().strip().split(",")

    def booked(film, slot):
        v = {"film": film, "slot_ist": slot, "title": film + " title", "verdict": "keep", "listed_on": "2030-01-01"}
        return ",".join(v.get(c, "") for c in head) + "\n"

    def page():
        t = open(os.path.join(root, "week", "weeks", "2030-W03.md"), encoding="utf-8").read()
        return {s: re.search(rf"^\| 2030-01-14 {s} \| (\w+) \|", t, re.M).group(1) for s in ("12:00", "18:00")}, t
    made = ("made", "S902", "2030-01-06 09:20", {"follow_up_of": "S901"})
    draft = lambda f, s: ("draft_yes", f, "2030-01-06 22:25", {"by": "chat", "words": f"DRAFT {f}", "detail": {"slot": s}})  # noqa: E731
    d1, d2 = draft("OLD91", "2030-01-14 12:00"), draft("OLD92", "2030-01-14 18:00")
    lay([made, d1])
    before = tool("week_page.py", "check", "--today", "2030-01-10")
    tool("week_page.py", "build", "--today", "2030-01-10")
    got, t = page()
    again = tool("week_page.py", "build", "--today", "2030-01-10").stdout
    check("review 19: DRAFT given and the follow-up made: check says the old reel would still post, build puts the made reel in "
          "the slot and marks the request made, and a second build changes nothing",
          before.returncode == 1 and "said DRAFT OLD91" in before.stdout and got == {"12:00": "S902", "18:00": "OLD92"}
          and "| made: S902 |" in t and "replaces old booked OLD91: DRAFT given" in t and "nothing to change" in again
          and tool("week_page.py", "check", "--today", "2030-01-10").returncode == 0, f"{before.stdout.strip()[:160]} | {got} | {again.strip()}")
    lay([made])
    tool("week_page.py", "build", "--today", "2030-01-10")
    check("review 19: without his DRAFT the old booked reel keeps its slot, though the follow-up is made", page()[0]["12:00"] == "OLD91", page()[0])
    lay([d2])
    tool("week_page.py", "build", "--today", "2030-01-10")
    got, t = page()
    check("review 19: DRAFT for a booked reel puts the reel on its topic (agent/GOLIVE.md) in its slot; a request with no reel "
          "made has lapsed the day after its deadline", got == {"12:00": "OLD91", "18:00": "S903"} and "| lapsed |" in t, f"{got} {t[-200:]}")
    early = ("draft_yes", "OLD92", "2030-01-14 09:30", {"by": "chat", "words": "DRAFT OLD92", "detail": {"slot": "2030-01-14 18:00"}})
    late = (early[0], early[1], "2030-01-14 17:30", early[3])
    same = []
    for e in (late, early):  # the late one first: a page already changed would keep its reel
        lay([e])
        tool("week_page.py", "build", "--today", "2030-01-14")
        same.append(page()[0]["18:00"])
    check("25 Dec 2026: a DRAFT on the day itself frees the 18:00 slot when it comes 1 hour or more before, and not later",
          same == ["OLD92", "S903"], same)
    lay([d2])
    tool("week_page.py", "build", "--today", "2030-01-10")
    sys.path.insert(0, os.path.join(HERE, "_tools"))
    import week_page as WP
    lapsed = WP.open_request(root)
    lay([])
    check("review 19: only an open request makes the runner start making, not the table's heading", WP.open_request(root) and not lapsed)
    bad = tool("ledger.py", "set", "--film", "S901", "--col", "verdict", "--value", "views above usual, follows usual")
    good = tool("ledger.py", "set", "--film", "S902", "--col", "verdict", "--value", "above/pending (late: no pull on its day)")
    f = tool("ledger.py", "fill", "--today", "2030-01-10")
    led = {r["film"]: r for r in csv.DictReader(open(os.path.join(root, "data", "ledger.csv"), encoding="utf-8"))}
    check("review 19: a verdict written as a sentence is refused; one already there is put in the one form, and one with no "
          "7-day views is cleared", bad.returncode != 0 and "one form" in bad.stdout + bad.stderr and good.returncode == 0
          and led["S902"]["verdict"] == "above/pending (late: no pull on its day)" and led["S901"]["verdict"] == "above/above" and led["S900"]["verdict"] == led["S900"]["verdict_on"] == "",
          f"{(bad.stdout + bad.stderr)[-120:]} {f.stdout[-200:]} {led['S901']['verdict']!r}")
    c = tool("slot_count.py", "--today", "2030-01-14")
    p = os.path.join(root, "week", "PLAN.md")
    txt = open(p, encoding="utf-8").read()
    mk(p, txt.replace("**The plan began:** 24 Dec 2026", "**The plan began:** 3 Jan 2030"))
    later = tool("slot_count.py", "--today", "2030-01-14")
    check("review 19: a reel at 6.71 times usual counts as a win; one posted before the plan began does not count",
          "money: 1 counted; last 4: S901W" in c.stdout and "**The plan began:** 24 Dec 2026" in txt and "money: 0 counted" in later.stdout,
          c.stdout + c.stderr + later.stdout)


def slot_world():
    """R08, R09, R83: slot_count.py on the main world, in sandboxes that hold only what was known at each review, equals
    `slots` and `slots_late_review_2030_01_29` in expected.json, which are worked out from the rule on their own."""
    exp = json.load(open(os.path.join(HERE, "tests", "expected.json"), encoding="utf-8"))
    late = exp["slots_late_review_2030_01_29"]
    for want in exp["slots"] + [late]:
        sb = os.path.join(SB, "sw" + want["review"][5:].replace("-", ""))
        for p in (sb, sb + ".case"):
            shutil.rmtree(p, ignore_errors=True)
        down = ["--host-down", "2030-01-28"] if want is late else []
        r = run([os.path.join(HERE, "tests", "agent_sandbox.py"), sb, want["review"], "--time", "09:00", *down])
        o = run([os.path.join(sb, "_tools", "slot_count.py"), "--root", sb, "--today", want["review"]]).stdout
        got = {m[0]: m[1].split() if m[1] != "none" else [] for m in re.findall(r"^(\w+): \d+ counted; last 4: (.*)$", o, re.M)}
        mv = next((x for x in o.splitlines() if x.startswith("move:")), "")
        ok = (mv == f"move: {want['move']['from']} loses a slot, to {want['move']['to']}" if want["move"] else
              mv.startswith(f"move: {want['waits']['from']} loses a slot; WAITS") if want["waits"] else mv == "move: no move")
        led = {x["film"]: x for x in csv.DictReader(open(os.path.join(sb, "data", "ledger.csv"), encoding="utf-8"))}
        shown = {f: v.replace(",", "") for f, v in re.findall(r"([A-Z]\d{3}) ([\d,]+) \((?:win|miss|neither); usual then", o)}
        last4 = [x[:-1] for g in want["counted_last4"].values() for x in g]
        check(f"R08 {want['review']}: slot_count.py prints each last counted reel's views at day 7, as the ledger holds them (review 21)",
              sorted(shown) == sorted(last4) and all(float(led[f]["views_7d"]) == float(v) for f, v in shown.items()), str(shown)[:200])
        check(f"R83 {want['review']}: slot_count.py's counted reels and move equal expected.json", r.returncode == 0 and ok
              and got == want["counted_last4"], f"{mv}; {[g for g in got if got[g] != want['counted_last4'].get(g)]}{r.stderr[-200:]}")


def r60_away():
    """R60's scripted line (review 14, MUST 2): on Mon 4 Feb, the day he leaves (AWAY 4 to 8 Feb typed on 3 Feb, with his
    yes to T057, T058 and T059, scheduled), the host's 08:00 build leaves only those three in 4 to 8 Feb; every other
    slot of those days is "empty: away" (week/SWAP.md), and the days after keep their reels."""
    sb = os.path.join(SB, "r60")
    for p in (sb, sb + ".case"):
        shutil.rmtree(p, ignore_errors=True)
    r = run([os.path.join(HERE, "tests", "agent_sandbox.py"), sb, "2030-02-04", "--time", "08:00", "--variant", "R60"])
    assert r.returncode == 0, r.stderr[-400:]
    d = subprocess.run(PY + [os.path.join(sb, "_tools", "desk.py"), "--root", sb, "--now", "2030-02-03 21:05", "--no-push",
                             "--no-open"], capture_output=True, text=True, encoding="utf-8", input="AWAY 2030-02-04 TO 2030-02-08\nDONE\n")
    run([os.path.join(sb, "_tools", "week_page.py"), "build", "--today", "2030-02-04", "--root", sb])
    page = open(os.path.join(sb, "week", "weeks", "2030-W06.md"), encoding="utf-8").read()
    rows = [x.split(" | ") for x in page.splitlines() if re.match(r"^\| 2030-02-0[4-8] \d\d:\d\d \|", x)]
    held = sorted(x[1] for x in rows if x[1] != "empty")
    check("R60 (review 14): built on 4 Feb, the day he leaves, only T057, T058 and T059 (scheduled before he left) hold slots "
          "from 4 to 8 Feb; the other 7 are 'empty: away'; 9 and 10 Feb keep their reels; check passes",
          "recorded: away 2030-02-04 to 2030-02-08" in d.stdout and len(rows) == 10 and held == ["T057", "T058", "T059"]
          and sum(1 for x in rows if x[1] == "empty" and x[-1].startswith("empty: away")) == 7
          and "| 2030-02-09 12:00 | T067 |" in page
          and run([os.path.join(sb, "_tools", "week_page.py"), "check", "--today", "2030-02-04", "--root", sb]).returncode == 0,
          f"held {held}")


# ---------------------------------------------------------------- U-I3: which score lines predicted results
def ui3():
    """Review 7, R7-13: the made-up truth now gives each T reel a topic_id and seven line scores (fixtures/topic_lines.csv;
    line 4 planted to track follows, line 6 not). The monthly job's numbers come from `_tools/score_lines.py`."""
    import json
    sb = os.path.join(SB, "i3")
    for p in (sb, sb + ".case"):
        shutil.rmtree(p, ignore_errors=True)
    r = run([os.path.join(HERE, "tests", "agent_sandbox.py"), sb, "2030-01-31", "--time", "23:00"])
    assert r.returncode == 0, r.stderr[-400:]
    want = json.load(open(os.path.join(HERE, "tests", "expected.json"), encoding="utf-8"))["score_lines_2030_01"]
    out = run([os.path.join(sb, "_tools", "score_lines.py"), "--root", sb, "--month", "2030-01"]).stdout
    got = {}
    for ln in out.splitlines():
        m = re.match(r"line (\d) .*?scored 4-5: (\d+) reels.*?scored 3 or less: (\d+) reels.*: (not enough yet|predicted results|did not predict)$", ln)
        if m:
            got[m.group(1)] = (int(m.group(2)), int(m.group(3)), m.group(4))
    exp = {k: (v["high_n"], v["low_n"], v["verdict"]) for k, v in want["lines"].items()}
    check("U-I3 each of the seven lines: reels on each side and the verdict equal expected.json",
          got == exp, "; ".join(f"{k}: {got.get(k)} vs {exp[k]}" for k in exp if got.get(k) != exp[k]) or out.strip().splitlines()[-1])
    check("U-I3 line 4 (a named person) predicted results; line 6 (why now) did not; line 1 is not enough yet",
          got.get("4", ("", "", ""))[2] == "predicted results" and got.get("6", ("", "", ""))[2] == "did not predict"
          and got.get("1", ("", "", ""))[2] == "not enough yet", ", ".join(f"{k} {v[2]}" for k, v in sorted(got.items())))
    check("U-I3 the number matched is stated and equals expected.json", f"matched: {want['matched']} of " in out,
          out.strip().splitlines()[-1] if out.strip() else "no output")
    # the same month-end job's source scorecard on the main world, which has no data/source_scorecard.csv (ag2: it crashed)
    sc = run([os.path.join(sb, "_tools", "source_score.py"), "--root", sb, "--write"])
    check("U-I3 / R76 the monthly job's source scorecard runs with no data/source_scorecard.csv and says no source is judged",
          sc.returncode == 0 and "no source is judged" in open(os.path.join(sb, "topics", "SOURCES.md"), encoding="utf-8").read(),
          (sc.stderr or sc.stdout).strip().splitlines()[-1] if (sc.stderr or sc.stdout).strip() else "")
    led = L.Ledger(sb)
    for x in led.rows:
        x["topic_id"] = ""
    led.save()
    out = run([os.path.join(sb, "_tools", "score_lines.py"), "--root", sb, "--month", "2030-01"]).stdout
    check("U-I3 the check can fail: with no topic_id nothing is matched and every line is not enough yet",
          "matched: 0 of" in out and out.count("not enough yet") == 7, out.strip().splitlines()[-1])


if __name__ == "__main__":
    os.makedirs(SB, exist_ok=True)
    # ONLY=<name>,<name> runs a part side by side (next_week, next_week_moves and r83_marks share one world: run them together, in that order; slip_and_switch needs uf5 first)
    only = os.environ.get("ONLY", "").split(",") if os.environ.get("ONLY") else None
    for name, part in (
            ("ua1", lambda: ua1()),
            ("uc2", lambda: uc2()),
            ("ue4", lambda: ue4()),
            ("ue5", lambda: ue5()),
            ("ug1", lambda: ug1()),
            ("uf5", lambda: uf5(os.path.join(SB, "f5"))),
            ("slip_and_switch", lambda: slip_and_switch()),
            ("r01_daily", lambda: r01_daily()),
            ("r01_made", lambda: r01_made()),
            ("late_read", lambda: late_read()),
            ("deadline_one_source", lambda: deadline_one_source()),
            ("r02_old", lambda: r02_old()),
            ("r87", lambda: r87()),
            ("r90", lambda: r90()),
            ("next_week", lambda: next_week()),
            ("next_week_moves", lambda: next_week_moves()),
            ("r83_marks", lambda: r83_marks()),
            ("slot_rule", lambda: slot_rule()),
            ("review19", lambda: review19()),
            ("slot_world", lambda: slot_world()),
            ("r60_away", lambda: r60_away()),
            ("ui3", lambda: ui3()),
    ):
        if only is None or name in only:
            part()
    print(f"\n{sum(res)} of {len(res)} passed")
    sys.exit(0 if all(res) else 1)
