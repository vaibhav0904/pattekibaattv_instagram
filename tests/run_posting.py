"""Checks for posting (_tools/posting.py) in a git world with the Business Suite stand-in: R40 (posting half), R42, R43, R44;
and for the packaging check (_tools/packaging.py): R45.

Usage: python -X utf8 -I tests/run_posting.py <scratch-folder-outside-this-folder>
Each case builds a made-up world with tests/agent_sandbox.py, puts it in the harness's git world (a bare remote, a "host"
clone and a "computer" clone), and drives the desk, posting, apply-events and the alarm check as the real jobs would run.
Prints PASS or FAIL per check; exits 1 if any failed. Nothing reaches Instagram or the real Business Suite.
"""
import csv
import glob
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "tests", "harness"))
import harness as H  # noqa: E402

VAR = os.path.join(HERE, "tests", "fixtures", "variants")
PY = [sys.executable, "-X", "utf8", "-I", "-B"]
results = []


def check(name, ok, detail=""):
    results.append((name, ok))
    print(("PASS " if ok else "FAIL ") + name + (f"  ({detail})" if detail else ""))


def run(args, stdin=None, env=None):
    return subprocess.run(PY + args, capture_output=True, text=True, encoding="utf-8", input=stdin,
                          env={**os.environ, **(env or {})})


def sandbox(out, date, time):
    for p in (out, out + ".case"):
        shutil.rmtree(p, ignore_errors=True)
    r = run([os.path.join(HERE, "tests", "agent_sandbox.py"), out, date, "--time", time])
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
    p = posting(comp, "2030-01-17 17:00", st)
    sched = bs_state(st)["scheduled"]
    check("R44 the third Thursday reel (N02R at 21:00) is refused, with its reason; no scheduled event",
          "N02R" not in sched and not events(comp, "scheduled", "N02R") and "not scheduled N02R: a third reel on 2030-01-17" in p.stdout, p.stdout.strip()[-300:])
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


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    scr = os.path.abspath(sys.argv[1])
    if scr.startswith(HERE):
        sys.exit("the scratch folder must be outside this folder")
    os.makedirs(scr, exist_ok=True)
    for c in (case_r42, case_r43, case_r44, case_r40, case_r45):
        c(scr)
    bad = [n for n, ok in results if not ok]
    print(f"\n{len(results) - len(bad)} of {len(results)} passed")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
