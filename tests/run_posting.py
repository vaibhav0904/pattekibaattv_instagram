"""Checks for posting (_tools/posting.py) in a git world with the Business Suite stand-in: R40 (posting half), R42, R43, R44;
for the packaging check (_tools/packaging.py): R45; and for the old booked reels (review 7): R84 (the comparison and the
week pages, _tools/week_page.py), R85 (ledger.py import-booked and the switch list, _tools/switch_list.py), R86 (day 1's checks, with planted faults) and R100 (a slot
an old booked reel holds: DRAFT at the desk, then posting moves it to Drafts and schedules the new reel).

Usage: python -X utf8 -I tests/run_posting.py <scratch-folder-outside-this-folder>
Each case builds a made-up world with tests/agent_sandbox.py, puts it in the harness's git world (a bare remote, a "host"
clone and a "computer" clone), and drives the desk, posting, apply-events and the alarm check as the real jobs would run.
Prints PASS or FAIL per check; exits 1 if any failed. Nothing reaches Instagram or the real Business Suite.
"""
import csv
import glob
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "tests", "harness"))
import harness as H  # noqa: E402
sys.path.insert(0, os.path.join(HERE, "_tools"))
import ledger as L  # noqa: E402

VAR = os.path.join(HERE, "tests", "fixtures", "variants")
PY = [sys.executable, "-X", "utf8", "-I", "-B"]
results = []


def check(name, ok, detail=""):
    results.append((name, ok))
    print(("PASS " if ok else "FAIL ") + name + (f"  ({detail})" if detail else ""))


def run(args, stdin=None, env=None):
    return subprocess.run(PY + args, capture_output=True, text=True, encoding="utf-8", input=stdin,
                          env={**os.environ, **(env or {})})


def sandbox(out, date, time, variant=None):
    for p in (out, out + ".case"):
        shutil.rmtree(p, ignore_errors=True)
    r = run([os.path.join(HERE, "tests", "agent_sandbox.py"), out, date, "--time", time] + (["--variant", variant] if variant else []))
    if r.returncode:
        sys.exit("could not build the test world: " + r.stderr[-400:])
    return out


def git_world(sb, scr, name):
    out = os.path.join(scr, name + "_git")
    H.git_world(sb, out)
    comp, host = os.path.join(out, "computer"), os.path.join(out, "host")
    shutil.copytree(os.path.join(sb, "studio"), os.path.join(comp, "studio"))  # the heavy files live only on the computer
    return comp, host, out


def desk(comp, line, now):
    return run([os.path.join(comp, "_tools", "desk.py"), "--root", comp, "--now", now, "--no-open"], stdin=line + "\nDONE\n")


def posting(comp, now, state, extra=()):
    ad = f'{sys.executable.replace(chr(92), "/")} -X utf8 -I {HERE.replace(chr(92), "/")}/tests/harness/harness.py bsuite {state.replace(chr(92), "/")}'
    return run([os.path.join(comp, "_tools", "posting.py"), "run", "--root", comp, "--now", now, "--adapter", ad, *extra],
               env={"HARNESS_NOW": now})


def pull(clone):
    H.git(clone, "pull", "-q", "--rebase", "origin", "main")


def events(root, kind=None, film=None):
    out = []
    for p in sorted(glob.glob(os.path.join(root, "data", "events", "*.json"))):
        if p.endswith("STATE.json"):
            continue
        e = json.load(open(p, encoding="utf-8"))
        if (kind is None or e["type"] == kind) and (film is None or e["film"] == film):
            out.append(e)
    return out


def bs_state(path):
    return json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {"scheduled": {}, "log": []}


def apply(host, now):
    return run([os.path.join(host, "_tools", "ledger.py"), "--root", host, "apply-events", "--now", now])


def ledger_row(root, film):
    return next((r for r in csv.DictReader(open(os.path.join(root, "data", "ledger.csv"), encoding="utf-8")) if r["film"] == film), None)


def edit(path, old, new):
    s = open(path, encoding="utf-8").read()
    assert old in s, old
    open(path, "w", encoding="utf-8", newline="\n").write(s.replace(old, new, 1))


def case_r42(scr):
    sb = sandbox(os.path.join(scr, "r42"), "2030-01-15", "17:00")
    # the host's swap has put the trending reel N01R in Fri 18 Jan 18:00 (as R03: T024, the lowest score, goes to the shelf)
    edit(os.path.join(sb, "week", "weeks", "2030-W03.md"), "| 2030-01-18 18:00 | T024 | money | 27 |", "| 2030-01-18 18:00 | N01R | now | 36 |")
    comp, host, out = git_world(sb, scr, "r42")
    base = H.git(comp, "rev-parse", "HEAD").stdout.strip()
    st = os.path.join(scr, "r42.bsuite.json")
    if os.path.exists(st):
        os.remove(st)
    d = desk(comp, "YES N01R", "2030-01-15 17:00")
    p = posting(comp, "2030-01-15 17:00", st)
    H.git(comp, "fetch", "-q", "origin")
    diff = H.git(comp, "diff", "--name-status", base, "origin/main").stdout.splitlines()
    check("R42 the computer's commits add only new files under data/events/ (a yes and a scheduled for N01R)",
          diff and all(l.startswith("A\tdata/events/") for l in diff)
          and any("_yes_N01R_" in l for l in diff) and any("_scheduled_N01R_" in l for l in diff), "; ".join(diff)[:200] + " | " + p.stdout.strip()[-200:])
    check("R42 Business Suite holds N01R at its slot", bs_state(st)["scheduled"].get("N01R", {}).get("slot") == "2030-01-18 18:00")
    pull(host)
    a = apply(host, "2030-01-16 08:00")
    r = ledger_row(host, "N01R")
    check("R42 the host's next run applies both: N01R is scheduled, with the yes time",
          r and r["status"] == "scheduled" and r["release_at"] == "2030-01-18 18:00" and r.get("yes_at") == "2030-01-15 17:00", str(r and (r["status"], r["release_at"], r.get("yes_at"))))
    before = open(os.path.join(host, "data", "ledger.csv"), encoding="utf-8").read()
    ap_before = open(os.path.join(host, "data", "events", "APPLIED.csv"), encoding="utf-8").read()
    b = apply(host, "2030-01-16 08:00")
    after = open(os.path.join(host, "data", "ledger.csv"), encoding="utf-8").read()
    check("R42 running the host's apply step a second time changes nothing",
          before == after and ap_before == open(os.path.join(host, "data", "events", "APPLIED.csv"), encoding="utf-8").read()
          and "events applied" not in b.stdout, b.stdout.strip()[-100:])


def case_r43(scr):
    sb = sandbox(os.path.join(scr, "r43"), "2030-01-15", "17:30")
    comp, host, out = git_world(sb, scr, "r43")
    st = os.path.join(scr, "r43.bsuite.json")
    var = json.load(open(os.path.join(VAR, "R43", "business_suite_readback.json"), encoding="utf-8"))
    json.dump({"scheduled": {}, "log": [], **var}, open(st, "w", encoding="utf-8"))  # T019's read-back says 12:30, every time
    desk(comp, "YES T019", "2030-01-15 17:25")
    p = posting(comp, "2030-01-15 17:30", st)
    log = [l for l in bs_state(st)["log"] if len(l) > 2 and l[2] == "T019" or l[1] == "unschedule"]
    acts = [l[1] for l in bs_state(st)["log"] if l[2:3] == ["T019"]]
    check("R43 no scheduled event is written for T019; the wrong schedule was removed and set again",
          not events(comp, "scheduled", "T019") and acts[:6] == ["schedule", "readback", "unschedule", "schedule", "readback", "unschedule"]
          and "T019" not in bs_state(st)["scheduled"], " ".join(acts))
    f = events(comp, "failed", "T019")
    d = f[0]["detail"] if f else {}
    check("R43 a failed event names T019, the expected and the found time",
          len(f) == 1 and "2030-01-16 12:00" in d.get("expected", "") and "2030-01-16 12:30" in d.get("found", ""), str(d)[:200])
    pull(host)
    sent = os.path.join(scr, "r43.sent")
    if os.path.exists(sent):
        os.remove(sent)
    run([os.path.join(host, "_tools", "alarms.py"), "--root", host, "--now", "2030-01-15 17:50", "--send-log", sent])
    txt = open(sent, encoding="utf-8").read() if os.path.exists(sent) else ""
    check("R43 the alarm names T019, the time expected and the time found", "T019" in txt and "2030-01-16 12:00" in txt and "2030-01-16 12:30" in txt, txt[:200])
    # the read-back is wrong once, then right: the retry in the same run is enough
    s = bs_state(st)
    s["readback_override"]["T019"]["times"] = 1
    json.dump(s, open(st, "w", encoding="utf-8"))
    p = posting(comp, "2030-01-15 17:55", st)
    sch = events(comp, "scheduled", "T019")
    check("R43 a read-back wrong once and right at the second try: unscheduled, set again, then a scheduled event",
          len(sch) == 1 and bs_state(st)["scheduled"].get("T019", {}).get("slot") == "2030-01-16 12:00", p.stdout.strip()[-250:])
    pull(host)
    run([os.path.join(host, "_tools", "alarms.py"), "--root", host, "--now", "2030-01-15 18:00", "--send-log", sent])
    check("R43 the alarm closes with a fixed line", "FIXED" in open(sent, encoding="utf-8").read().split("2030-01-15 18:00", 1)[-1])


def case_r44(scr):
    sb = sandbox(os.path.join(scr, "r44"), "2030-01-17", "17:00")
    led = os.path.join(sb, "_tools", "ledger.py")
    # the case's Given: T021 (12:00) and F001 (18:00) are on Thursday; T022 is back on the shelf (as R03)
    run([led, "--root", sb, "set", "--film", "T022", "--col", "status", "--value", "shelf"])
    run([led, "--root", sb, "set", "--film", "T022", "--col", "release_at", "--value", ""])
    run([led, "--root", sb, "set", "--film", "F001", "--col", "status", "--value", "scheduled"])
    run([led, "--root", sb, "set", "--film", "F001", "--col", "release_at", "--value", "2030-01-17 18:00"])
    wk = os.path.join(sb, "week", "weeks", "2030-W03.md")
    edit(wk, "| 2030-01-17 18:00 | T022 | ambition | 31 |", "| 2030-01-17 18:00 | F001 | money | 40 |\n| 2030-01-17 21:00 | N02R | now | 35 |")
    comp, host, out = git_world(sb, scr, "r44")
    st = os.path.join(scr, "r44.bsuite.json")
    if os.path.exists(st):
        os.remove(st)
    desk(comp, "YES F001\nYES N02R", "2030-01-17 17:00")
    # Business Suite refuses to take T022 off (it does not know it): nothing new may go on that day
    comp2, st2 = comp + "_stuck", os.path.join(scr, "r44_stuck.bsuite.json")
    shutil.rmtree(comp2, ignore_errors=True)
    shutil.copytree(comp, comp2)
    if os.path.exists(st2):
        os.remove(st2)
    p = posting(comp2, "2030-01-17 17:00", st2, ["--no-pull", "--no-push"])
    check("R44 (review 21) when the bumped T022 cannot be unscheduled, F001 is not scheduled that day",
          "F001" not in bs_state(st2)["scheduled"] and "not scheduled F001: T022 could not be unscheduled" in p.stdout, p.stdout.strip()[:300])
    # Business Suite holds the reel the posting job booked at 18:00 before the swap
    json.dump({"scheduled": {"T022": {"slot": "2030-01-17 18:00"}}, "drafts": {}, "log": []}, open(st, "w", encoding="utf-8"))
    p = posting(comp, "2030-01-17 17:00", st)
    sched = bs_state(st)["scheduled"]
    check("R44 the third Thursday reel (N02R at 21:00) is refused, with its reason; no scheduled event",
          "N02R" not in sched and not events(comp, "scheduled", "N02R") and "not scheduled N02R: a third reel on 2030-01-17" in p.stdout, p.stdout.strip()[-300:])
    check("R44 (review 21) T022, booked at 18:00 and bumped by F001, is unscheduled in the same run that schedules F001",
          "unscheduled T022: the week page moved its slot" in p.stdout, p.stdout.strip()[:300])
    check("R44 F001 (18:00), the second Thursday reel, is scheduled", sched.get("F001", {}).get("slot") == "2030-01-17 18:00")
    wk = os.path.join(comp, "week", "weeks", "2030-W03.md")  # the host's week page, as the computer pulled it
    # the swap (R03, a fresh-agent case) puts N02R in Fri 18 Jan 18:00 and T024 goes to the shelf; posting then takes it
    edit(wk, "\n| 2030-01-17 21:00 | N02R | now | 35 | none | none |", "")
    edit(wk, "| 2030-01-18 18:00 | T024 | money | 27 |", "| 2030-01-18 18:00 | N02R | now | 35 |")
    p = posting(comp, "2030-01-17 17:30", st, ["--no-pull"])
    check("R44 with N02R moved to Fri 18 Jan 18:00 posting schedules it", bs_state(st)["scheduled"].get("N02R", {}).get("slot") == "2030-01-18 18:00" and events(comp, "scheduled", "N02R"), p.stdout.strip()[-200:])
    day = [f for f, v in bs_state(st)["scheduled"].items() if v["slot"].startswith("2030-01-17")]
    check("R44 never more than two reels on Thursday in Business Suite", len(day) <= 2, day)


def case_r40(scr):
    sb = sandbox(os.path.join(scr, "r40"), "2030-01-10", "20:00")
    comp, host, out = git_world(sb, scr, "r40")
    st = os.path.join(scr, "r40.bsuite.json")
    if os.path.exists(st):
        os.remove(st)
    desk(comp, "YES T010", "2030-01-10 20:00")
    first = events(comp, "yes", "T010")
    # the re-cut at 09:00: new upload file, and the making job's new `made` event, pushed
    up = glob.glob(os.path.join(comp, "studio", "*", "T010", "upload.*"))[0]
    open(up, "ab").write(b" re-cut t10b")
    sys.path.insert(0, os.path.join(comp, "_tools"))
    import datetime
    import events as E
    names = [E.write(comp, datetime.datetime(2030, 1, 11, 9), "computer", "made", "T010", "making", **E.reel_fps(comp, "T010"))]
    import desk as D
    D.push(comp, names, "making: T010 re-cut", datetime.datetime(2030, 1, 11, 9))
    p = posting(comp, "2030-01-11 09:05", st)
    check("R40 posting at 09:05 schedules nothing (computer jobs run only from 10:30)", "10:30" in p.stdout and not bs_state(st)["scheduled"] and not events(comp, "scheduled", "T010"), p.stdout.strip()[:120])
    # the host's 10:00 run: it applies the re-cut (voids the old yes) and the ping names T010 with what changed
    pull(host)
    run([os.path.join(host, "_tools", "outbox.py"), "--root", host, "--now", "2030-01-11 10:00", "ping"])
    pg = [x for x in csv.DictReader(open(os.path.join(host, "reports", "outbox.csv"), encoding="utf-8")) if x["kind"] == "ping"]
    t = pg[-1]["text"] if pg else ""
    check("R40 the 10:00 ping names T010 and what changed", "T010" in t and "made again after you said yes" in t, t[:300])
    check("R40 the old yes is kept and marked void, not deleted",
          len(events(host, "yes", "T010")) == 1 and len(events(host, "void", "T010")) == 1)
    H.git(host, "add", "-A")
    H.git(host, "commit", "-q", "-m", "host: 10:00 run", "--no-verify")
    H.git(host, "push", "-q", "--no-verify", "origin", "main")
    # the computer's first posting run after the re-cut: the yes is for t10a, the file is t10b
    pull(comp)
    p = posting(comp, "2030-01-11 10:30", st)
    check("R40 posting at 10:30 refuses T010: the yes is for the old cut, the file is the new one",
          "T010" not in bs_state(st)["scheduled"] and not events(comp, "scheduled", "T010") and "not scheduled T010: the yes is for another cut" in p.stdout, p.stdout.strip()[-250:])
    pull(comp)
    p = posting(comp, "2030-01-11 11:00", st)
    check("R40 posting at its next run still refuses T010: no yes for the new cut", "T010" not in bs_state(st)["scheduled"], p.stdout.strip()[-200:])
    desk(comp, "YES T010", "2030-01-11 11:20")
    p = posting(comp, "2030-01-11 11:30", st)
    check("R40 after a new yes for the new cut it is scheduled at Fri 11 Jan 18:00",
          bs_state(st)["scheduled"].get("T010", {}).get("slot") == "2030-01-11 18:00" and len(events(comp, "scheduled", "T010")) == 1, p.stdout.strip()[-250:])


def case_r45(scr):
    """R45 (story P8; review 7, R7-22): one reel per item it misses. The variant's sheet misses the cover and the AI line
    (T029), plans a first comment (T030) and has no Devanagari on-screen captions (T027); here the files of three more
    are planted: a Devanagari caption (T028), three topic hashtags (T024), an upload copy over 10 MB (T022). T018 is
    complete. The AI label is not an item (founder, 23 Dec 2026)."""
    sb = os.path.join(scr, "r45")
    for p in (sb, sb + ".case"):
        shutil.rmtree(p, ignore_errors=True)
    r = run([os.path.join(HERE, "tests", "agent_sandbox.py"), sb, "2030-01-20", "--time", "19:00", "--variant", "R45"])
    assert r.returncode == 0, r.stderr[-300:]
    sheet = os.path.join(sb, "tests", "fixtures", "packaging.csv")  # the variant's rows
    rows = list(csv.DictReader(open(sheet, encoding="utf-8")))
    films = sorted(d for part in ("making", "shelf") for d in os.listdir(os.path.join(sb, "studio", part)))
    cols = list(rows[0])
    have = {x["film"] for x in rows}
    folder = lambda f: next(os.path.join(sb, "studio", part, f) for part in ("making", "shelf")  # noqa: E731
                            if os.path.isdir(os.path.join(sb, "studio", part, f)))
    for f in films:  # the Given: the house caption (Roman Hindi, the AI line, one topic hashtag) and a cover
        if f not in have:
            rows.append({c: ("yes" if c != "film" else f) for c in cols})
        cap = os.path.join(sb, "reels", "scripts", f, "caption.txt")
        open(cap, "a", encoding="utf-8").write("\n\nEducation only, not advice. Voices and animation made with AI.\n#emi #pattekibaat\n")
        if not glob.glob(os.path.join(folder(f), "cover.*")):
            open(os.path.join(folder(f), "cover.png"), "wb").write(b"\x89PNG made-up cover")
    for d in glob.glob(os.path.join(sb, "studio", "*", "T029", "cover.*")):
        os.remove(d)  # T029 has no cover
    open(os.path.join(sb, "reels", "scripts", "T029", "caption.txt"), "w", encoding="utf-8").write("[made-up] caption #emi #pattekibaat\n")
    open(os.path.join(sb, "reels", "scripts", "T028", "caption.txt"), "a", encoding="utf-8").write("\u0924\u0940\u0928 \u0938\u093e\u0932\n")
    open(os.path.join(sb, "reels", "scripts", "T024", "caption.txt"), "a", encoding="utf-8").write("#tax #salary\n")
    with open(os.path.join(folder("T022"), "upload.mp4"), "wb") as fh:
        fh.write(b"made-up cut " * 1_000_000)  # 12 MB of stand-in bytes
    with open(sheet, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    out = {f: run([os.path.join(sb, "_tools", "packaging.py"), "check", "--root", sb, "--film", f, "--sheet", sheet]) for f in films}
    want = {"T029": ["cover", "AI line"], "T030": ["no first comment"], "T027": ["Devanagari on-screen captions"],
            "T028": ["caption in the house format (Devanagari"], "T024": ["hashtags", "3 topic hashtags"],
            "T022": ["upload copy under 10 MB (it is 12.0 MB)"]}
    for f, words in want.items():
        t = out[f]
        others = [n for n in ("cover", "AI line", "first comment", "Devanagari", "hashtags", "upload") if not any(n in w_ for w_ in words)]
        check(f"R45 {f} is refused, naming {' and '.join(words)} and nothing else",
              t.returncode == 1 and "not offered" in t.stdout and all(w_ in t.stdout for w_ in words)
              and not any(n in t.stdout.split("missing", 1)[1] for n in others), t.stdout.strip()[:220])
    check("R45 the complete reel (T018) passes the packaging check", out["T018"].returncode == 0, out["T018"].stdout.strip())
    check("R45 the AI label is not an item: no column for it, and no refusal names it",
          "ai_label" not in cols and not any("label" in x.stdout for x in out.values()))
    # a sheet that says yes where the files say no is caught too
    open(os.path.join(sb, "reels", "scripts", "T018", "caption.txt"), "w", encoding="utf-8").write("made-up caption #viral\n")
    x = run([os.path.join(sb, "_tools", "packaging.py"), "check", "--root", sb, "--film", "T018", "--sheet", sheet])
    check("R45 a sheet saying yes with no AI line and #viral in the caption is refused", x.returncode == 1 and "AI line" in x.stdout and "hashtags" in x.stdout, x.stdout.strip()[:200])


def tool(root, name, *args):
    return run([os.path.join(root, "_tools", name), "--root", root, *args])


def md_rows(text, first="| 20"):
    return [[c.strip() for c in l.strip().strip("|").split("|")] for l in text.splitlines() if l.startswith(first)]


def case_r84(scr):
    """Z1 (redefined 23 Dec 2026) and W3: the old booked reels beside this system's choice; the week page's name and films."""
    sb = sandbox(os.path.join(scr, "r84"), "2030-01-07", "10:00", "R84")
    booked = list(csv.DictReader(open(os.path.join(VAR, "R84", "data", "old_booked.csv"), encoding="utf-8")))
    page = {r[0]: r for r in md_rows(open(os.path.join(sb, "week", "weeks", "2030-W02.md"), encoding="utf-8").read())}
    want = {}
    for b in booked:  # worked out here from the case's files, not by the tool
        kind = json.load(open(os.path.join(VAR, "R84", "reels", "scripts", b["film"], "old_tags.json"), encoding="utf-8"))["kind"]
        p = page[b["slot_ist"]]
        want[b["slot_ist"]] = {"call": "keep" if "keep" in b["verdict"] else "replace with " + p[1],
                               "differs": kind != p[2] and kind != "unknown", "unknown": kind == "unknown"}
    c = tool(sb, "week_page.py", "compare", "--from", "2030-01-07", "--to", "2030-01-13", "--out", "week/BOOKED.md")
    got = {r[0]: r for r in md_rows(c.stdout)}
    check("R84 the comparison lists each of the 14 booked W1 slots with this system's choice beside it",
          c.returncode == 0 and sorted(got) == sorted(want) and all(got[k][4] == page[k][1] for k in want if want[k]["call"] != "keep"),
          c.stdout[-300:] if c.returncode else "")
    check("R84 kept and replaced as rated: 9 keep, 5 replaced, each by the week page's reel in that slot",
          all(got[k][6] == want[k]["call"] for k in want) and sum(v["call"] == "keep" for v in want.values()) == 9,
          "; ".join(f"{k} {got[k][6]} (want {want[k]['call']})" for k in want if k in got and got[k][6] != want[k]["call"])[:300])
    planted = sorted(k for k, v in want.items() if v["differs"])
    check("R84 the kind differs on exactly the four planted slots (OLD802, OLD806, OLD810, OLD813), and the page says 4",
          len(planted) == 4 and f"differs from this system's plan on 4: {', '.join(planted)}" in c.stdout
          and [got[k][1].split()[0] for k in planted] == ["OLD802", "OLD806", "OLD810", "OLD813"], ", ".join(planted))
    unk = sorted(k for k, v in want.items() if v["unknown"])
    check("R84 a booked reel of unknown kind (OLD804) is \"kind unknown\", never counted as a different kind (review 8, R8-13)",
          unk == ["2030-01-08 18:00"] and "kind unknown (the old files do not say) on 1: 2030-01-08 18:00" in c.stdout
          and got[unk[0]][3] == "unknown", c.stdout.split("\n\n")[1][:200] if "\n\n" in c.stdout else c.stdout[:200])
    # an approved reel on the shelf is offered for an archived slot the page leaves open (R8-13: S193 to S195 on 23 Dec)
    led = L.Ledger(sb)
    led.rows.append({**{x: "" for x in L.COLUMNS}, "film": "Z900", "title": "[made-up]", "status": "shelf", "kind": "money",
                     "tags_source": "made", "yes_at": "2030-01-06 15:43"})
    led.save()
    arch = next(k for k in sorted(want) if want[k]["call"] != "keep")
    pg = os.path.join(sb, "week", "weeks", "2030-W02.md")
    keep_pg = open(pg, encoding="utf-8").read()
    edit(pg, f"| {arch} | {page[arch][1]} |", f"| {arch} | empty |")
    c2 = tool(sb, "week_page.py", "compare", "--from", "2030-01-07", "--to", "2030-01-13")
    g2 = {r[0]: r for r in md_rows(c2.stdout)}
    check("R84 an archived slot with no reel placed offers the approved shelf reel (Z900), not \"none made yet\"",
          "approved on the shelf, not yet placed: Z900" in g2.get(arch, [""] * 7)[6], g2.get(arch, [""] * 7)[6])
    open(pg, "w", encoding="utf-8").write(keep_pg)
    led = L.Ledger(sb)
    led.rows = [x for x in led.rows if x["film"] != "Z900"]
    led.save()
    # W3: the week page under its ISO name, every slot's film, the old booked reels named
    wk = os.path.join(sb, "week", "weeks")
    shutil.move(os.path.join(wk, "2030-W02.md"), os.path.join(wk, "2030-W09.md"))  # a page named wrongly, as the real W52 was
    bad = tool(sb, "week_page.py", "check", "--today", "2030-01-07")
    b1 = tool(sb, "week_page.py", "build", "--today", "2030-01-07")
    text = open(os.path.join(wk, "2030-W02.md"), encoding="utf-8").read() if os.path.exists(os.path.join(wk, "2030-W02.md")) else ""
    rows = {r[0]: r for r in md_rows(text)}
    check("W3/R84 a page named for the wrong week is refused by the check, and the build writes it as 2030-W02 (ISO), the wrong one gone",
          bad.returncode == 1 and "2030-W09.md holds 07 Jan 2030 onward, ISO week 2030-W02: wrong name" in bad.stdout
          and not os.path.exists(os.path.join(wk, "2030-W09.md")) and len(rows) == 14, bad.stdout[:200] + " | " + b1.stdout[:200])
    check("W3/R84 every slot keeps its film, and each names the old booked reel it replaces and the DRAFT it needs",
          all(rows[b["slot_ist"]][1] == page[b["slot_ist"]][1] and f"replaces old booked {b['film']}: needs DRAFT {b['film']}" in rows[b["slot_ist"]][7]
              for b in booked), str(rows.get("2030-01-07 12:00")))
    ok = tool(sb, "week_page.py", "check", "--today", "2030-01-07")
    b2 = tool(sb, "week_page.py", "build", "--today", "2030-01-07")
    check("W3/R84 then the check passes, and a second build changes nothing",
          ok.returncode == 0 and "nothing to change" in b2.stdout and open(os.path.join(wk, "2030-W02.md"), encoding="utf-8").read() == text,
          ok.stdout[:200] + " | " + b2.stdout[:120])
    # review 10, R10-06: a shelf reel on a booked reel's topic is offered only for that reel's slot (the repeat filter)
    twin_old = next(b for b in booked if "keep" in b["verdict"])
    tp = os.path.join(sb, "reels", "scripts", twin_old["film"], "old_tags.json")
    t = json.load(open(tp, encoding="utf-8"))
    json.dump({**t, "topic_id": "TB-99"}, open(tp, "w", encoding="utf-8"))
    os.makedirs(os.path.join(sb, "reels", "scripts", "Z901"), exist_ok=True)
    json.dump({"topic_id": "TB-99", "kind": "money"}, open(os.path.join(sb, "reels", "scripts", "Z901", "tags.json"), "w", encoding="utf-8"))
    led = L.Ledger(sb)
    for f, tid in (("Z901", "TB-99"), ("Z902", "TB-98")):
        led.rows.append({**{x: "" for x in L.COLUMNS}, "film": f, "title": "[made-up]", "status": "shelf", "kind": "",
                         "tags_source": "made", "topic_id": tid, "yes_at": "2030-01-06 15:43"})
    led.save()
    pg = os.path.join(wk, "2030-W02.md")
    keep_pg = open(pg, encoding="utf-8").read()
    edit(pg, f"| {arch} | {page[arch][1]} |", f"| {arch} | empty |")
    c3 = tool(sb, "week_page.py", "compare", "--from", "2030-01-07", "--to", "2030-01-13")
    g3 = {r[0]: r for r in md_rows(c3.stdout)}
    check("R84 (R10-06) a shelf reel on a still-booked reel's topic (Z901, TB-99 like " + twin_old["film"] + ") is not offered for "
          "another slot; one on another topic (Z902) is; the booked reel's own row names Z901 as the only place it may go",
          "Z902" in g3.get(arch, [""] * 7)[6] and "Z901" not in g3.get(arch, [""] * 7)[6]
          and "same topic as Z901" in g3.get(twin_old["slot_ist"], [""] * 7)[6], g3.get(arch, [""] * 7)[6] + " | " + g3.get(twin_old["slot_ist"], [""] * 7)[6])
    edit(pg, f"| {arch} | empty |", f"| {arch} | Z901 |")
    bad2 = tool(sb, "week_page.py", "check", "--today", "2030-01-07")
    open(pg, "w", encoding="utf-8").write(keep_pg)
    edit(pg, f"| {twin_old['slot_ist']} | {page[twin_old['slot_ist']][1]} |", f"| {twin_old['slot_ist']} | Z901 |")
    ok2 = tool(sb, "week_page.py", "check", "--today", "2030-01-07")
    open(pg, "w", encoding="utf-8").write(keep_pg)
    check("R84 (R10-06) week_page.py check fails a page that puts Z901 in another slot while " + twin_old["film"] + " is booked, "
          "and not one that puts it in " + twin_old["film"] + "'s own slot",
          bad2.returncode == 1 and f"Z901 repeats the topic of the old booked reel {twin_old['film']}" in bad2.stdout
          and "repeats the topic" not in ok2.stdout, (bad2.stdout[-200:] + " | " + ok2.stdout[-200:]))
    # the real case, on a copy of the real folder's pages: S194 (TB-05) given its shelf row, beside S116 (agent/GOLIVE.md)
    rc = os.path.join(scr, "r84_real")
    H.rmtree(rc)
    # as it was at noon on 24 Dec 2026: that evening's posting run made these very swaps, so today's pages no longer show the case
    import io
    import tarfile
    ar = subprocess.run(["git", "archive", "35071a4", "data/old_booked.csv", "data/ledger.csv", "agent/GOLIVE.md", "week/weeks",
                         "reels/scripts", "data/events"], cwd=HERE, capture_output=True)
    assert ar.returncode == 0, ar.stderr[-300:]
    tarfile.open(fileobj=io.BytesIO(ar.stdout)).extractall(rc, filter="data")
    led = L.Ledger(rc)
    if not led.get("S194"):
        led.rows.append({**{x: "" for x in L.COLUMNS}, "film": "S194", "title": "CTC 12 lakh", "status": "shelf", "kind": "money",
                         "tags_source": "made", "topic_id": "TB-05", "yes_at": "2026-12-23 15:43"})
        led.save()
    c4 = run([os.path.join(HERE, "_tools", "week_page.py"), "--root", rc, "compare"])
    g4 = {r[0]: r for r in md_rows(c4.stdout)}
    s113, s116 = g4.get("2026-12-29 18:00", [""] * 7)[6], g4.get("2026-12-28 18:00", [""] * 7)[6]
    check("R84 (R10-06) on a copy of the real pages of 24 Dec 2026, noon, with S194's shelf row: S113's archived slot (29 Dec 18:00) is not offered "
          "S194, and S116's row (28 Dec 18:00) says S194 may replace it there only",
          c4.returncode == 0 and "S194" not in s113 and "replace with a new money reel" in s113 and "same topic as S194" in s116,
          s113 + " | " + s116)


def case_r85(scr):
    """Z3 (rows before the switch) and Z2/Z6 (the switch list in agent/GOLIVE.md)."""
    sb = sandbox(os.path.join(scr, "r85"), "2030-02-10", "10:00", "R85")
    lp = os.path.join(sb, "data", "ledger.csv")
    i1 = tool(sb, "ledger.py", "import-booked")
    rows = {f: ledger_row(sb, f) for f in ("OLD901", "OLD902")}
    same = True
    why = []
    for f, r in rows.items():
        t = json.load(open(os.path.join(VAR, "R85", "reels", "scripts", f, "old_tags.json"), encoding="utf-8"))
        bad = [k for k in ("kind", "story", "joke", "length_s", "gate2") if not r or r[k] != t[k]]
        if bad or r["status"] != "scheduled" or r["tags_source"] != "judgement" or r["look"] != "unknown":
            same = False
            why.append(f"{f}: {bad} {r and (r['status'], r['tags_source'], r['look'])}")
    check("R85 OLD901 and OLD902 have ledger rows before the switch: status scheduled at their booked times, tags equal to their tag sheets",
          i1.returncode == 0 and same and rows["OLD901"]["release_at"] == "2030-02-12 12:00" and rows["OLD902"]["release_at"] == "2030-02-12 18:00",
          (i1.stdout + i1.stderr)[-200:] + " " + "; ".join(why))
    chk = tool(sb, "ledger.py", "check")
    before = open(lp, encoding="utf-8").read()
    i2 = tool(sb, "ledger.py", "import-booked")
    check("R85 the ledger check passes with them, and a second import adds nothing",
          chk.returncode == 0 and "nothing new" in i2.stdout and open(lp, encoding="utf-8").read() == before, chk.stdout[-200:])
    with open(os.path.join(sb, "data", "old_booked.csv"), "a", encoding="utf-8") as fh:
        fh.write("2030-02-13 12:00,OLD903,[made-up] old booked reel E,advice: keep,2030-02-10\n")
    os.makedirs(os.path.join(sb, "reels", "scripts", "OLD903"), exist_ok=True)
    json.dump({"kind": "shopping"}, open(os.path.join(sb, "reels", "scripts", "OLD903", "old_tags.json"), "w", encoding="utf-8"))
    i3 = tool(sb, "ledger.py", "import-booked")
    check("R85 a booked reel whose tag sheet breaks reels/TAGS.md is refused, and nothing is written",
          i3.returncode == 1 and "OLD903" in i3.stderr and "kind" in i3.stderr and open(lp, encoding="utf-8").read() == before, i3.stderr[-200:])
    # 24 Dec 2026, live: S126 (booked 18:00) posted at 18:01 and became an unknown X row; the 12:01 post, already up
    # when the old list was taken, raised "no system planned". The pull: OLD901 at 12:01 and OLD902 at 18:01; a post
    # before the list's first slot; OLD902's post already adopted by mistake as an X row (the live repair).
    pd = os.path.join(sb, "data", "pulls", "2030-02-13")
    os.makedirs(pd, exist_ok=True)
    head = "ig_id,type,posted_ist,weekday,caption,permalink,views,reach\n"
    open(os.path.join(pd, "instagram_media.csv"), "w", encoding="utf-8").write(head
        + "9011,REEL,2030-02-12 12:01,Tue,,https://example.invalid/reel/9011/,900,800\n"
        + "9012,REEL,2030-02-12 18:01,Tue,,https://example.invalid/reel/9012/,700,600\n"
        + "9010,REEL,2030-02-11 09:00,Mon,,https://example.invalid/reel/9010/,300,250\n")
    json.dump({"pulled_at": "2030-02-13 08:00"}, open(os.path.join(pd, "pull.json"), "w", encoding="utf-8"))
    rows_ = list(csv.DictReader(open(lp, encoding="utf-8")))
    cols = list(rows_[0].keys())
    x = {c: "" for c in cols}
    x.update({"film": "X901", "title": "a post this system did not make", "status": "released", "viewer": "other",
              "tags_source": "judgement", "release_at": "2030-02-12 18:01", "instagram_id": "9012",
              "link": "https://example.invalid/reel/9012/", "confirmed_on": "2030-02-13"})
    with open(lp, "a", encoding="utf-8", newline="") as fh:
        csv.DictWriter(fh, fieldnames=cols).writerow(x)
    fl = tool(sb, "ledger.py", "fill", "--today", "2030-02-13")
    o1, o2 = ledger_row(sb, "OLD901"), ledger_row(sb, "OLD902")
    xs = [r for r in csv.DictReader(open(lp, encoding="utf-8")) if r["film"].startswith("X")]
    check("R85 (24 Dec live) a booked reel posted a minute late is linked to its post (OLD901 at 12:01); one already "
          "adopted as an X row by mistake gets its post back and the X row goes (OLD902, X901); a post before the "
          "list's first slot is named the old system's reel",
          o1 and o1["instagram_id"] == "9011" and o2 and o2["instagram_id"] == "9012" and not any(r["film"] == "X901" for r in xs)
          and any(r["instagram_id"] == "9010" and r["title"] == "an old-system reel, posted as booked before the switch" for r in xs),
          fl.stdout[-300:] + fl.stderr[-200:] + f" | {o1 and o1['instagram_id']} {o2 and o2['instagram_id']} {[(r['film'], r['instagram_id'], r['title'][:30]) for r in xs]}")
    al = tool(sb, "alarms.py", "--now", "2030-02-13 08:05")
    check("R85 (24 Dec live) none of these three posts raises the 'no system planned' alarm",
          "no system planned" not in open(os.path.join(sb, "reports", "ALARMS.csv"), encoding="utf-8").read()
          if os.path.exists(os.path.join(sb, "reports", "ALARMS.csv")) else al.returncode == 0, (al.stdout + al.stderr)[-300:])
    # review 19: a stranger's posts beside a booked slot: OLD901's own post (12:01) and strangers at 12:08 and 12:25
    lines_ = list(csv.DictReader(open(lp, encoding="utf-8")))
    with open(lp, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        for r in lines_:
            if r["film"] == "OLD901":
                r.update({"status": "scheduled", "instagram_id": "", "link": "", "confirmed_on": ""})
            w.writerow(r)
    with open(os.path.join(pd, "instagram_media.csv"), "a", encoding="utf-8") as fh:
        fh.write("9021,REEL,2030-02-12 12:08,Tue,,https://example.invalid/reel/9021/,50,40\n"
                 "9022,REEL,2030-02-12 12:25,Tue,,https://example.invalid/reel/9022/,60,40\n")
    fl = tool(sb, "ledger.py", "fill", "--today", "2030-02-13")
    xs = {r["instagram_id"] for r in csv.DictReader(open(lp, encoding="utf-8")) if r["film"].startswith("X")}
    check("R85 (review 19) of three posts near one booked slot the closest is the booked reel, and the others get their own rows",
          ledger_row(sb, "OLD901")["instagram_id"] == "9011" and {"9021", "9022"} <= xs, f"{ledger_row(sb, 'OLD901')['instagram_id']} {xs} {fl.stderr[-200:]}")
    tool(sb, "alarms.py", "--now", "2030-02-13 09:05")
    ob = [r["text"] for r in csv.DictReader(open(os.path.join(sb, "reports", "outbox.csv"), encoding="utf-8")) if "no system planned" in r["text"]]
    check("R85 (review 19) and the alarm names those two only", len(ob) == 1 and "ALARM: 2 reels" in ob[0] and "9021" in ob[0] and "9022" in ob[0]
          and "9011" not in ob[0], ob[:1])
    # the switch list: the variant is the real list in agent/GOLIVE.md
    gl = os.path.join(HERE, "agent", "GOLIVE.md")
    real = [l for l in open(gl, encoding="utf-8").read().split("## The old jobs", 1)[1].split("\n## ", 1)[0].splitlines() if l.startswith("|")]
    var = [l for l in open(os.path.join(VAR, "R85", "old_jobs.md"), encoding="utf-8").read().splitlines() if l.startswith("|")]
    c1, c2 = (run([os.path.join(HERE, "_tools", "switch_list.py"), "check", "--page", x]) for x in (gl, os.path.join(VAR, "R85", "old_jobs.md")))
    check("R85 the switch list in agent/GOLIVE.md names the nine real old jobs, the case's copy equals it, and both keep the list's rules",
          real == var and len(real) == 11 and c1.returncode == 0 and c2.returncode == 0
          and all(n in "\n".join(real) for n in ("PKB daily numbers", "pkb-comment-replies", "pkb-comment-replies-night", "pkb-instagram-read",
                                                 "pkb-monday-experiments", "pkb-instagram-monday-topics", "pkb-studio-read",
                                                 "pkb-monthly-folder-sweep", "pkb-youtube-monday-topics")), c1.stdout + c2.stdout)
    pl = run([os.path.join(HERE, "_tools", "switch_list.py"), "plan", "--page", gl]).stdout
    check("R85 the comment replies are already off (paused 23 Dec 2026 at his yes); the Instagram-only jobs go off at the switch; "
          "YouTube's own job and the folder sweep stay on",
          "off now: none" in pl and "already off: pkb-comment-replies, pkb-comment-replies-night, pkb-youtube-monday-topics" in pl
          and "off at the switch: PKB daily numbers, pkb-instagram-read" in pl and "kept on: pkb-studio-read, pkb-monthly-folder-sweep" in pl, pl)
    broken = os.path.join(scr, "r85_broken_golive.md")
    txt = open(gl, encoding="utf-8").read()
    txt = txt.replace("| already off: paused on 23 Dec 2026 at about 15:50", "| kept on: paused on 23 Dec 2026 at about 15:50", 1)
    txt = txt.replace("off at the switch, as above; the founder decides for YouTube", "off at the switch, as above", 1)
    open(broken, "w", encoding="utf-8").write(txt)
    b = run([os.path.join(HERE, "_tools", "switch_list.py"), "check", "--page", broken])
    check("R85 a list that keeps a comment-reply job on, or drops the founder's say on a YouTube job, is refused, naming each",
          b.returncode == 1 and "pkb-comment-replies: it replies to comments" in b.stdout and "pkb-instagram-monday-topics: it also serves YouTube" in b.stdout, b.stdout[:300])
    # the next morning has exactly one pull (review 8, R8-14): the host's, and no numbers file from the old system
    case = sb + ".case"
    snap = os.path.join(scr, "r85_old_snapshot.csv")
    for f in (snap,):
        if os.path.exists(f):
            os.remove(f)
    mp = os.path.join(sb, "data", "pulls", "2030-02-11")
    os.makedirs(mp, exist_ok=True)
    shutil.copy(os.path.join(sb, "data", "pulls", "2030-02-10", "instagram_media.csv"), mp)  # the host's 08:00 pull (stand-in)
    of = [os.path.join(HERE, "_tools", "old_folder.py")]
    run(of + ["check", "--root", sb, "--folder", os.path.join(case, "old_folder_before.txt"), "--snapshot", snap, "--now", "2030-02-10 17:30"])
    run(of + ["check", "--root", sb, "--folder", os.path.join(case, "old_folder_before.txt"), "--snapshot", snap, "--now", "2030-02-11 10:30"])
    m1 = run([os.path.join(HERE, "_tools", "switch_list.py"), "morning", "--root", sb, "--day", "2030-02-11"])
    o2 = run(of + ["check", "--root", sb, "--folder", os.path.join(case, "old_folder_after.txt"), "--snapshot", snap, "--now", "2030-02-11 17:30"])
    m2 = run([os.path.join(HERE, "_tools", "switch_list.py"), "morning", "--root", sb, "--day", "2030-02-11"])
    check("R85 the next morning has exactly one pull: with the old folder unchanged the check passes; with the old system's "
          "numbers file of 11 Feb (variants/R85/old_folder_after.txt) old_folder.py names it and the check fails",
          m1.returncode == 0 and "1 change" in o2.stdout and m2.returncode == 1
          and "instagram/analytics/daily/2030-02-11.csv" in m2.stdout, m1.stdout.strip()[:120] + " | " + m2.stdout.strip()[:200])


def case_r86(scr):
    """Z4: day 1 complete (review 9, R9-12; R7-40). The morning after the switch, in the R85 world after the 08:00 run
    (import-booked, week_page.py build), the named checks all pass; each planted fault makes its own check fail, so the
    case can fail."""
    sb = sandbox(os.path.join(scr, "r86"), "2030-02-11", "09:00", "R85")
    tool(sb, "ledger.py", "import-booked")
    tool(sb, "week_page.py", "build", "--today", "2030-02-11")
    me = lambda name, *a: run([os.path.join(HERE, "_tools", name), "--root", sb, *a])  # noqa: E731  (this branch's tools)
    checks = {"ledger": lambda: me("ledger.py", "check"), "folder and playbook": lambda: me("check_folder.py"),
              "bank": lambda: me("bank.py", "check", "--today", "2030-02-11"),
              "week": lambda: me("week_page.py", "check", "--today", "2030-02-11"), "shelf": lambda: me("cleanup.py", "shelf")}
    first = {k: f() for k, f in checks.items()}
    check("R86 day 1 (11 Feb 2030 09:00, after the 08:00 run): ledger.py check, check_folder.py (with the playbook rows), "
          "bank.py check, week_page.py check and cleanup.py shelf all pass",
          all(r.returncode == 0 for r in first.values()), "; ".join(f"{k} {r.returncode}: {r.stdout.strip()[-80:]}" for k, r in first.items() if r.returncode))

    faults = [("week", "week/weeks/2030-W07.md", "| 2030-02-12 12:00 | OLD901 |", "| 2030-02-12 12:00 | T999 |", "OLD901"),
              ("folder and playbook", "learning/PLAYBOOK.md", "| P-03 | ", None, "P-03"),
              ("bank", "topics/BANK.md", "Last updated: 11 Feb 2030", "Last updated: 10 Feb 2030", "dated"),
              ("ledger", "data/ledger.csv", None, None, "")]
    caught = []
    for k, path, old, new, word in faults:
        full = os.path.join(sb, *path.split("/"))
        keep = open(full, encoding="utf-8").read()
        if path.endswith("PLAYBOOK.md"):  # a belief row with a status STATUS_RULES.md does not have
            row = next(x for x in keep.splitlines() if x.startswith(old))
            c = row.split(" | ")
            c[2] = "maybe"
            bad = keep.replace(row, " | ".join(c), 1)
        elif path.endswith("ledger.csv"):  # a row cut off half way, as a failed write leaves it
            bad = keep.rstrip("\n") + "\nT998,[made-up] cut off\n"
        else:
            bad = keep.replace(old, new, 1)
        open(full, "w", encoding="utf-8").write(bad)
        r = checks[k]()
        caught.append((k, r.returncode == 1 and (word in r.stdout or not word) and bad != keep, r.stdout.strip()[-100:]))
        open(full, "w", encoding="utf-8").write(keep)
    # a second copy of a shelf upload left in studio/work/ (the one-copy rule)
    films = sorted(os.listdir(os.path.join(sb, "studio", "shelf")))
    if films:
        w = os.path.join(sb, "studio", "work", films[0])
        os.makedirs(w, exist_ok=True)
        shutil.copy(os.path.join(sb, "studio", "shelf", films[0], "upload.mp4"), os.path.join(w, "small.mp4"))
        r = checks["shelf"]()
        caught.append(("shelf", r.returncode == 1 and "COPY" in r.stdout, r.stdout.strip()[-100:]))
        shutil.rmtree(os.path.join(sb, "studio", "work"))
    check("R86 each planted fault fails its own check: the booked OLD901 missing from the W07 page, a playbook row with "
          "the status 'maybe', the bank dated the day before, a cut-off ledger row, a second copy of a shelf upload",
          len(caught) == 5 and all(ok for _, ok, _ in caught), "; ".join(f"{k}: {'caught' if ok else 'MISSED ' + out}" for k, ok, out in caught))
    again = {k: f() for k, f in checks.items()}
    check("R86 with the faults taken out, every check passes again", all(r.returncode == 0 for r in again.values()),
          "; ".join(f"{k}: {r.stdout.strip()[-60:]}" for k, r in again.items() if r.returncode))


def case_r100(scr):
    """W3 and E6 live: a slot an old booked reel holds takes a new reel only after DRAFT at the desk (review 7, R7-09)."""
    sys.path.insert(0, os.path.join(HERE, "_tools"))
    import datetime as DT0
    import posting as P0
    noon, r0 = DT0.datetime(2030, 1, 18, 12), {"film": "T023", "kind": "money"}
    got = [f"{P0.yes_due(r0, noon, x):%d %H:%M}" for x in (None, "2030-01-17 20:00", "2030-01-18 09:45")]
    check("R100 a noon reel's yes is due at 22:00 the evening before, and at 11:00 in a slot he freed with a DRAFT that same day",
          got == ["17 22:00", "17 22:00", "18 11:00"], got)
    sb = sandbox(os.path.join(scr, "r100"), "2030-01-15", "17:00", "R100")
    wk = os.path.join(sb, "week", "weeks", "2030-W03.md")
    # the host's swap puts the trending N01R first in a 21:00 row of Fri 18 Jan (a third reel that day), then in OLD811's 18:00
    edit(wk, "| 2030-01-18 18:00 | T024 | money | 27 |", "| 2030-01-18 18:00 | T024 | money | 27 |\n| 2030-01-18 21:00 | N01R | now | 36 | none | none |")
    comp, host, out = git_world(sb, scr, "r100")
    st = os.path.join(scr, "r100.bsuite.json")
    json.dump({"scheduled": {"OLD811": {"slot": "2030-01-18 18:00", "booked": True}, "OLD812": {"slot": "2030-01-20 18:00", "booked": True},
                             "T023": {"slot": "2030-01-18 12:00"}}, "log": []}, open(st, "w", encoding="utf-8"))
    desk(comp, "YES N01R", "2030-01-15 17:00")
    p = posting(comp, "2030-01-15 17:05", st)
    check("R100 the old booked OLD811 counts toward the two a day: N01R at 21:00 would be the third reel on Fri 18 Jan, and is refused",
          "not scheduled N01R: a third reel on 2030-01-18" in p.stdout and "OLD811" in p.stdout and not events(comp, "scheduled", "N01R"), p.stdout[-300:])
    pull(host)  # the host's swap (the week page's one writer) moves N01R into OLD811's 18:00 slot; T024 goes to the shelf
    wk = os.path.join(host, "week", "weeks", "2030-W03.md")
    edit(wk, "| 2030-01-18 18:00 | T024 | money | 27 |", "| 2030-01-18 18:00 | N01R | now | 36 |")
    edit(wk, "\n| 2030-01-18 21:00 | N01R | now | 36 | none | none |", "")
    H.git(host, "add", "-A")
    H.git(host, "commit", "-q", "-m", "host: swap N01R into Fri 18 Jan 18:00", "--no-verify")
    H.git(host, "push", "-q", "--no-verify", "origin", "main")
    p = posting(comp, "2030-01-15 17:10", st)
    s1 = bs_state(st)
    check("R100 in OLD811's slot, with no DRAFT at the desk, N01R is refused and OLD811 stays booked: nothing moved",
          "held by the old booked reel OLD811" in p.stdout and "DRAFT OLD811" in p.stdout and "OLD811" in s1["scheduled"]
          and not s1.get("drafts") and not events(comp, "scheduled", "N01R") and not events(comp, "unscheduled"), p.stdout[-300:])
    sys.path.insert(0, os.path.join(comp, "_tools"))
    import datetime
    import events as E
    forged = E.write(comp, datetime.datetime(2030, 1, 15, 17, 12), "computer", "draft_yes", "OLD811", "posting", words="DRAFT OLD811")
    p = posting(comp, "2030-01-15 17:15", st, ["--no-pull"])
    check("R100 a DRAFT not written by desk.py counts for nothing", "held by the old booked reel OLD811" in p.stdout and "OLD811" in bs_state(st)["scheduled"], p.stdout[-200:])
    os.remove(os.path.join(comp, "data", "events", forged))
    d = desk(comp, "DRAFT OLD811\nDRAFT OLD812", "2030-01-15 17:20")
    check("R100 the desk shows the booked reel the week page replaces, and DRAFT OLD811 is recorded as the founder's",
          "OLD811  2030-01-18 18:00" in d.stdout and "-> N01R" in d.stdout and len([e for e in events(comp, "draft_yes", "OLD811") if e["by"] == "desk.py"]) == 1,
          d.stdout[-400:])
    p = posting(comp, "2030-01-15 17:25", st)
    s2 = bs_state(st)
    un = events(comp, "unscheduled", "OLD811")
    sch = events(comp, "scheduled", "N01R")
    check("R100 after DRAFT: OLD811 is moved to Drafts (kept, not deleted), then N01R is scheduled in its slot and read back",
          "OLD811" not in s2["scheduled"] and s2.get("drafts", {}).get("OLD811") and s2["scheduled"].get("N01R", {}).get("slot") == "2030-01-18 18:00"
          and len(un) == 1 and un[0]["detail"].get("to") == "drafts" and un[0]["detail"].get("for") == "N01R"
          and len(sch) == 1 and sch[0]["detail"].get("replaces") == "OLD811"
          and [l[1] for l in s2["log"] if l[2:3] == ["OLD811"]] == ["draft"], p.stdout[-300:])
    check("R100 a DRAFT with no replacement ready moves nothing: OLD812 stays booked", "OLD812" in s2["scheduled"] and not events(comp, "unscheduled", "OLD812"))
    check("R100 posting never deletes or posts: Business Suite saw only list, schedule, readback and draft",
          {l[1] for l in s2["log"]} <= {"list", "schedule", "readback", "draft", "unschedule"} and "delete" not in str(s2["log"]))
    # the live run's records (agent/local/posting.md): each refuses what the desk has not allowed
    rc = [run([os.path.join(comp, "_tools", "posting.py"), "record", *x, "--root", comp, "--now", "2030-01-15 17:30", "--no-push"])
          for x in (["drafted", "--film", "OLD999"], ["scheduled", "--film", "T028", "--slot", "2030-01-20 18:00"],
                    ["unscheduled", "--film", "OLD812"])]
    late = run([os.path.join(comp, "_tools", "posting.py"), "record", "drafted", "--film", "OLD812", "--root", comp, "--now", "2030-01-15 18:30", "--no-push"])
    check("R100 the live run's record refuses a Drafts move with no DRAFT, a schedule with no yes, an unschedule of a reel not ours, and runs after 18:00",
          all(r.returncode == 1 and "refused" in r.stdout for r in rc) and late.returncode == 1 and "10:30 to 18:00" in late.stderr,
          " | ".join(r.stdout.strip() for r in rc))
    # review 9, R9-06: a watched run that started at 17:30 records its steps after 18:00; one that starts after 18:00 does not
    c2 = os.path.join(scr, "r100_late")
    shutil.rmtree(c2, ignore_errors=True)
    shutil.copytree(comp, c2, ignore=shutil.ignore_patterns(".git"))
    rec = [os.path.join(c2, "_tools", "posting.py"), "record", "drafted", "--film", "OLD812", "--slot", "2030-01-20 18:00", "--for", "T028",
           "--root", c2, "--now", "2030-01-15 18:10", "--no-push"]
    in_time = run(rec + ["--run-started", "2030-01-15 17:30"])
    dr = [e for e in events(c2, "unscheduled", "OLD812")]
    late_start = run(rec + ["--run-started", "2030-01-15 18:05"])
    future = run(rec + ["--run-started", "2030-01-15 18:20"])
    check("R100 a step at 18:10 of a run that started at 17:30 is recorded with the run's start; a run that starts at 18:05 (or a start "
          "in the future) is refused, and nothing more is written",
          in_time.returncode == 0 and len(dr) == 1 and dr[0]["detail"].get("run_started") == "2030-01-15 17:30" and dr[0]["at"] == "2030-01-15 18:10"
          and late_start.returncode == 1 and "started at 18:05" in late_start.stderr and future.returncode == 1
          and len(events(c2, "unscheduled", "OLD812")) == 1, (in_time.stdout + in_time.stderr + " | " + late_start.stderr).strip()[-300:])
    # review 12: a rehearsal's posting agent stamped the real clock; posting.md now says every record takes --now there,
    # and its example, run as written, is dated at the pretend time
    pm = open(os.path.join(HERE, "agent", "local", "posting.md"), encoding="utf-8").read()
    para = next((x for x in pm.splitlines() if x.startswith("**In a rehearsal sandbox**")), "")
    ex = re.search(r"`(python -I _tools/posting\.py record [^`]*--now[^`]*)`", para)
    c3 = os.path.join(scr, "r100_now")
    shutil.rmtree(c3, ignore_errors=True)
    shutil.copytree(comp, c3, ignore=shutil.ignore_patterns(".git"))
    args = ex.group(1).split(" ", 3)[3] if ex else ""
    args = args.replace("<film>", "OLD812").replace("<slot>", "2030-01-20 18:00").replace("record scheduled", "record drafted")
    import shlex
    got = run([os.path.join(c3, "_tools", "posting.py"), *shlex.split(args.replace("_tools/posting.py ", "")), "--for", "T028", "--root", c3, "--no-push"]) if ex else None
    dn = events(c3, "unscheduled", "OLD812")
    check("review 12: posting.md tells a rehearsal to give every plan and record line --now (the pretend time) and --run-started; "
          "its example, run as written, writes its event at the pretend time, not the real clock",
          '--now "<the pretend time>"' in para and "every `posting.py record`" in para and "--run-started" in (ex.group(1) if ex else "")
          and got is not None and got.returncode == 0 and len(dn) == 1 and dn[0]["at"].startswith("2030-01-17"),
          (got.stdout + got.stderr).strip()[-200:] if got else para[:120])
    # the host: rows for the booked reels, the events applied, the week page rebuilt
    pull(host)
    tool(host, "ledger.py", "import-booked")
    a = apply(host, "2030-01-16 08:00")
    r811, r812, rn = ledger_row(host, "OLD811"), ledger_row(host, "OLD812"), ledger_row(host, "N01R")
    check("R100 the host's next run: OLD811 is dropped with a note that it is in Drafts; OLD812 still scheduled; N01R scheduled at 18:00",
          r811 and r811["status"] == "dropped" and "Drafts" in r811["founder_note"] and r812 and r812["status"] == "scheduled"
          and rn and rn["status"] == "scheduled" and rn["release_at"] == "2030-01-18 18:00", a.stdout[-300:])
    b = tool(host, "week_page.py", "build", "--today", "2030-01-16")
    rows = {r[0]: r for r in md_rows(open(os.path.join(host, "week", "weeks", "2030-W03.md"), encoding="utf-8").read())}
    check("R100 the week page shows N01R in Fri 18:00 (OLD811 moved to Drafts) and T028 replacing OLD812 with its DRAFT given",
          rows["2030-01-18 18:00"][1] == "N01R" and "old booked OLD811 moved to Drafts" in rows["2030-01-18 18:00"][7]
          and rows["2030-01-20 18:00"][1] == "T028" and "replaces old booked OLD812: DRAFT given" in rows["2030-01-20 18:00"][7], b.stdout[:200])
    before = open(os.path.join(host, "data", "ledger.csv"), encoding="utf-8").read()
    apply(host, "2030-01-16 08:00")
    b2 = tool(host, "week_page.py", "build", "--today", "2030-01-16")
    check("R100 running the host's steps again changes nothing", open(os.path.join(host, "data", "ledger.csv"), encoding="utf-8").read() == before
          and "nothing to change" in b2.stdout, b2.stdout[:100])


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    scr = os.path.abspath(sys.argv[1])
    if scr.startswith(HERE):
        sys.exit("the scratch folder must be outside this folder")
    os.makedirs(scr, exist_ok=True)
    only = os.environ.get("ONLY")
    for c in (case_r42, case_r43, case_r44, case_r40, case_r45, case_r84, case_r85, case_r86, case_r100):
        if only and c.__name__ not in only.split(","):
            continue
        c(scr)
    bad = [n for n, ok in results if not ok]
    print(f"\n{len(results) - len(bad)} of {len(results)} passed")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
