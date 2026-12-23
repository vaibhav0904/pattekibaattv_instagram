"""Unit cases that scripts alone settle: U-C2, U-E4, U-E5, U-G1, U-F5 (and U-A1 on the day of the run).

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


if __name__ == "__main__":
    os.makedirs(SB, exist_ok=True)
    ua1(); uc2(); ue4(); ue5(); ug1(); uf5(os.path.join(SB, "f5"))
    print(f"\n{sum(res)} of {len(res)} passed")
    sys.exit(0 if all(res) else 1)
