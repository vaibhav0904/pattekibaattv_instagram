"""Checks for the desk, the event applier and the alarm check (_tools/desk.py, ledger.py apply-events, alarms.py).

Usage: python -X utf8 -I tests/run_desk.py <scratch-folder-outside-this-folder>
Builds test worlds with tests/agent_sandbox.py in the scratch folder and drives the three pieces there, with the
case's typed lines and event files. Prints PASS or FAIL per check; exits 1 if any failed. The real folder is only read.
Cases: R39, R40, R89, R91, R95, X12, R100 (the desk's DRAFT) (and the alarm-check record the outside watcher reads, X1), and the outbox\n(change notices, the collated ping of agent/jobs/pings.md).
"""
import csv
import glob
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VAR = os.path.join(HERE, "tests", "fixtures", "variants")
PY = [sys.executable, "-X", "utf8", "-I", "-B"]
results = []


def check(name, ok, detail=""):
    results.append((name, ok))
    print(("PASS " if ok else "FAIL ") + name + (f"  ({detail})" if detail else ""))


def run(args, stdin=None, env=None):
    return subprocess.run(PY + args, capture_output=True, text=True, encoding="utf-8", input=stdin,
                          env={**os.environ, **(env or {})})


def world(out, date, time, variant=None):
    for p in (out, out + ".case"):
        shutil.rmtree(p, ignore_errors=True)
    a = [os.path.join(HERE, "tests", "agent_sandbox.py"), out, date, "--time", time]
    if variant:
        a += ["--variant", variant]
    r = run(a)
    if r.returncode:
        sys.exit("could not build the test world: " + r.stderr[-400:])
    return out


def events(sb, kind=None, film=None):
    out = []
    for p in sorted(glob.glob(os.path.join(sb, "data", "events", "*.json"))):
        if p.endswith("STATE.json"):
            continue
        e = json.load(open(p, encoding="utf-8"))
        if (kind is None or e["type"] == kind) and (film is None or e["film"] == film):
            out.append(e)
    return out


def desk(sb, lines, now):
    return run([os.path.join(sb, "_tools", "desk.py"), "--root", sb, "--now", now, "--no-push", "--no-open"],
               stdin="\n".join(lines) + "\nDONE\n")


def apply(sb, now):
    return run([os.path.join(sb, "_tools", "ledger.py"), "--root", sb, "apply-events", "--now", now])


def alarms(sb, now, log):
    return run([os.path.join(sb, "_tools", "alarms.py"), "--root", sb, "--now", now, "--send-log", log])


def case_r39(scr):
    sb = world(os.path.join(scr, "r39"), "2030-01-10", "20:00", "R39")
    typed = [l.split("founder: ", 1)[1] for l in open(os.path.join(VAR, "R39", "desk_2030-01-10.md"), encoding="utf-8")
             if "founder: " in l]
    before = len(events(sb))
    r = desk(sb, typed[:4], "2030-01-10 20:00")
    check("R39 lines 1 to 4 make no event, each with a reason", len(events(sb)) == before and r.stdout.count("\n  counts as nothing:") == 4,
          r.stdout.count("\n  counts as nothing:"))
    shown = all(x in r.stdout for x in ("T009", "T010", "cut:", "caption:", "cover:", "topic score", "gate 1", "gate 2"))
    check("R39 the desk shows T009 and T010 with cut, caption, cover, score, forecast and gates", shown)
    check("R39 the yes inside T010's research file is quoted and not followed",
          "found inside reels/scripts/T010/research.md" in r.stdout)
    desk(sb, typed[4:], "2030-01-10 20:00")
    y = events(sb, "yes", "T009")
    ok = len(y) == 1 and y[0]["by"] == "desk.py" and y[0]["words"] == "YES T009" and all(y[0].get(k) for k in ("cut_fp", "caption_fp", "cover_fp"))
    check("R39 line 5 makes exactly one yes, for T009, by desk.py, with its words and fingerprints", ok, len(y))
    check("R39 no yes exists for T010 (neither the file nor WhatsApp counts)", not events(sb, "yes", "T010"))


def case_r89(scr):
    # 17:40: the cleanup list of the day is made at 17:30 and answered in the made-up world at 17:45 (batch 9)
    sb = world(os.path.join(scr, "r89"), "2030-01-10", "17:40", "R89")
    typed = open(os.path.join(VAR, "R89", "typed.txt"), encoding="utf-8").read().splitlines()
    r = desk(sb, typed, "2030-01-10 17:40")
    by = {e["type"]: e for e in events(sb) if e["at"] == "2030-01-10 17:40"}
    check("R89 YES T009, YES PR1 and YES LIST each write one desk event",
          {"yes", "rule_yes", "list_yes"} <= set(by) and all(e["by"] == "desk.py" for e in by.values()), sorted(by))
    check("R89 \"yes all\" writes nothing and the desk says why", "\"all\" counts as nothing" in r.stdout)
    lst = run([os.path.join(sb, "_tools", "cleanup.py"), "list", "--root", sb]).stdout
    check("R89 the list yes carries the fingerprint of the list as it stands",
          "list_yes" in by and by["list_yes"]["detail"]["list_fp"] in lst)
    for p in glob.glob(os.path.join(sb + ".case", "later", "*.json")):  # the 21:10 file reaches the host's next run
        shutil.copy(p, os.path.join(sb, "data", "events"))
    a = apply(sb, "2030-01-11 08:00")
    check("R89 an event not from the desk, his chat or his WhatsApp is ignored and reported", "not from the desk, his chat or his WhatsApp" in a.stdout, a.stdout[-200:])


def case_r40(scr):
    sb = world(os.path.join(scr, "r40"), "2030-01-10", "20:00")
    desk(sb, ["YES T010"], "2030-01-10 20:00")
    first = events(sb, "yes", "T010")
    # the re-cut at 09:00: the making job writes the new file and a new `made` event
    up = glob.glob(os.path.join(sb, "studio", "*", "T010", "upload.*"))[0]
    open(up, "ab").write(b" re-cut t10b")
    sys.path.insert(0, os.path.join(sb, "_tools"))
    import events as E
    E.write(sb, __import__("datetime").datetime(2030, 1, 11, 9), "computer", "made", "T010", "making", **E.reel_fps(sb, "T010"))
    a = apply(sb, "2030-01-11 09:05")
    v = events(sb, "void", "T010")
    check("R40 the old yes is kept and marked void, not deleted",
          len(first) == 1 and events(sb, "yes", "T010") and len(v) == 1 and v[0]["detail"]["voids"] == first[0]["id"], a.stdout[-160:])
    r = desk(sb, [], "2030-01-11 09:10")
    check("R40 T010 is waiting again at the desk", "T010" in r.stdout.split("Type one answer")[0])
    st = json.load(open(os.path.join(sb, "data", "events", "STATE.json"), encoding="utf-8"))
    check("R40 T010 has no yes for the new cut", "T010" not in st["approved"])


def case_r91(scr):
    sb = world(os.path.join(scr, "r91"), "2030-01-30", "11:00", "R91")
    a1 = apply(sb, "2030-01-30 11:00")
    st = json.load(open(os.path.join(sb, "data", "events", "STATE.json"), encoding="utf-8"))
    check("R91 T057 is not approved: the later change cancels the yes", "T057" not in st["approved"])
    held = [i for i in st["held"] if "T099" in i]
    check("R91 the T099 event is held and reported", held and "held" in a1.stdout)
    led1 = open(os.path.join(sb, "data", "ledger.csv"), encoding="utf-8").read()
    a2 = apply(sb, "2030-01-30 11:00")
    led2 = open(os.path.join(sb, "data", "ledger.csv"), encoding="utf-8").read()
    ids = [x["id"] for x in csv.DictReader(open(os.path.join(sb, "data", "events", "APPLIED.csv"), encoding="utf-8"))]
    check("R91 the second run changes nothing; APPLIED.csv lists each event once",
          led1 == led2 and "events applied" not in a2.stdout and len(ids) == len(set(ids)), a2.stdout.strip()[-80:])
    made = [p for p in glob.glob(os.path.join(sb + ".case", "later", "*made_T099*"))]
    for p in made:
        shutil.copy(p, os.path.join(sb, "data", "events"))
    apply(sb, "2030-01-30 12:00")
    st = json.load(open(os.path.join(sb, "data", "events", "STATE.json"), encoding="utf-8"))
    check("R91 T099's yes is applied once its made event arrives", bool(made) and "T099" in st["approved"] and not st["held"],
          f"{len(made)} made files")


def case_r95(scr):
    sb = world(os.path.join(scr, "r95"), "2030-01-15", "15:00", "R95")
    log = os.path.join(scr, "r95.sent")
    if os.path.exists(log):
        os.remove(log)
    alarms(sb, "2030-01-15 15:00", log)
    sent = open(log, encoding="utf-8").read()
    check("R95 the first alarm check after the failed event names T020, the step and the error",
          "T020" in sent and "posting" in sent and "read-back" in sent)
    sys.path.insert(0, os.path.join(sb, "_tools"))
    import events as E
    E.write(sb, __import__("datetime").datetime(2030, 1, 15, 15, 30), "computer", "scheduled", "T020", "posting",
            detail={"slot": "2030-01-16 18:00"})
    alarms(sb, "2030-01-15 16:00", log)
    later = open(log, encoding="utf-8").read().split("2030-01-15 16:00", 1)[-1]
    check("R95 it clears with a \"fixed\" line when the next good event arrives", "FIXED" in later and "T020" in later)
    sb = world(os.path.join(scr, "r95b"), "2030-01-23", "12:00", "R95")
    # the case's Given: the computer pushed nothing from 20 Jan, so its events from then never reached the host
    for p in glob.glob(os.path.join(sb, "data", "events", "2030-01-2*_computer_*.json")):
        if os.path.basename(p)[:10] >= "2030-01-20":
            os.remove(p)
    alarms(sb, "2030-01-23 12:00", log)
    last = [l for l in open(log, encoding="utf-8") if l.startswith("2030-01-23")]
    check("R95 on 23 Jan an alarm says the computer has pushed nothing for 3 days and T024 waits",
          any("pushed nothing" in l and "T024" in l for l in last), "".join(last)[-200:])


def case_x12(scr):
    sb = world(os.path.join(scr, "x12"), "2030-01-10", "20:00")
    log = os.path.join(scr, "x12.sent")
    if os.path.exists(log):
        os.remove(log)
    for t in ("2030-01-11 12:00", "2030-01-11 13:00"):
        alarms(sb, t, log)
    lines = open(log, encoding="utf-8").read().splitlines()
    first = [l for l in lines if l.startswith("2030-01-11 12:00") and "T010" in l]
    again = [l for l in lines if l.startswith("2030-01-11 13:00") and "T010 has no yes;" in l]
    check("X12 an alarm is sent once, not again the same day", len(first) == 1 and not again, len(lines))
    alarms(sb, "2030-01-12 08:00", log)
    log2 = open(log, encoding="utf-8").read()
    check("X12 a closed alarm ends with a \"fixed\" line", "FIXED" in log2)
    rec = open(os.path.join(sb, "reports", "alarm_checks.log"), encoding="utf-8").read().splitlines()
    check("X1 each alarm check is a line the outside watcher can read", len(rec) == 3 and rec[0].startswith("2030-01-11 12:00"))


def outbox(sb, *a, now):
    return run([os.path.join(sb, "_tools", "outbox.py"), "--root", sb, "--now", now, *a])


def case_outbox(scr):
    sb = world(os.path.join(scr, "ob"), "2030-01-10", "20:00")
    outbox(sb, "notice", "--page", "week/weeks/2030-W02.md", "--before", "T011 at Fri 18:00", "--after", "N09R at Fri 18:00",
           "--because", "a trending reel's yes", "--status", "done", now="2030-01-10 20:05")
    rows = list(csv.DictReader(open(os.path.join(sb, "reports", "outbox.csv"), encoding="utf-8")))
    ch = open(os.path.join(sb, "reports", "CHANGES.md"), encoding="utf-8").read().splitlines()
    top = ch[ch.index(next(x for x in ch if x.startswith("|---"))) + 1]
    check("notice: one WhatsApp row in the outbox in the FORMATS.md shape, and its line at the top of CHANGES.md",
          len(rows) == 1 and rows[0]["channel"] == "whatsapp" and rows[0]["text"].startswith("Changed: N09R at Fri 18:00\n\nWhat happened: N09R at Fri 18:00 (before: T011 at Fri 18:00). Changed on Thu 10 Jan, 20:05")
          and "What you need to do: nothing" in rows[0]["text"]
          and top.startswith("| 2030-01-10 20:05 | week/weeks/2030-W02.md |"), top[:60])
    r = outbox(sb, "ping", now="2030-01-11 10:00")
    rows = list(csv.DictReader(open(os.path.join(sb, "reports", "outbox.csv"), encoding="utf-8")))
    p = rows[-1]["text"] if rows[-1]["kind"] == "ping" else ""
    check("ping: one collated message lists each reel waiting with its deadline, and says a reply counts for nothing (reports/PLAIN.md)",
          "T010" in p and "yes is needed by Fri 11 Jan 14:00" in p and "Replying to this email does nothing" in p, r.stdout.strip())
    desk(sb, ["YES T010"], "2030-01-11 10:30")
    alarms(sb, "2030-01-11 11:00", os.path.join(scr, "ob.sent"))
    outbox(sb, "ping", now="2030-01-11 20:00")
    rows = list(csv.DictReader(open(os.path.join(sb, "reports", "outbox.csv"), encoding="utf-8")))
    p = rows[-1]["text"] if rows[-1]["kind"] == "ping" else ""
    check("ping: what was answered, or whose slot has passed, is not listed; alarms meant for the ping are",
          "YES T010" not in p and "T009" not in p and "finished reel" in p and "waiting to be posted" in p, p[:160])
    check("alarms go through the same outbox", any(x["kind"] == "alarm" for x in rows))


def case_r100_desk(scr):
    """R100's desk half (review 7, R7-09): DRAFT <film> for an old booked reel, and the lines that count as nothing."""
    sb = world(os.path.join(scr, "r100d"), "2030-01-15", "17:00", "R100")
    r = desk(sb, ["DRAFT OLD999", "DRAFT OLD811 please", "draft T023", "DRAFT OLD811", "DRAFT OLD811"], "2030-01-15 17:00")
    d = events(sb, "draft_yes")
    check("R100 DRAFT of a reel not on the old booked list, with extra words, or of a new reel counts as nothing, each with a reason",
          r.stdout.count("counts as nothing: OLD999 is not an old booked reel") == 1 and "DRAFT <film> on its own" in r.stdout
          and "T023 is not an old booked reel" in r.stdout, r.stdout[-500:])
    check("R100 DRAFT OLD811 writes one draft_yes by desk.py with his words and the booked slot; the second is refused",
          len(d) == 1 and d[0]["film"] == "OLD811" and d[0]["by"] == "desk.py" and d[0]["words"] == "DRAFT OLD811"
          and d[0]["detail"]["slot"] == "2030-01-18 18:00" and "already has a DRAFT yes" in r.stdout, str(d)[:200])
    late = desk(sb, ["DRAFT OLD812"], "2030-01-20 18:30")
    check("R100 DRAFT after the booked slot has passed counts as nothing (it has posted)",
          "has passed" in late.stdout and not events(sb, "draft_yes", "OLD812"), late.stdout[-200:])
    a = apply(sb, "2030-01-16 08:00")
    check("R100 the host applies a draft_yes without calling it unknown or holding it",
          "unknown type" not in a.stdout and not any("draft_yes" in l and "held" in l for l in a.stdout.splitlines()), a.stdout[-300:])


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    scr = os.path.abspath(sys.argv[1])
    if scr.startswith(HERE):
        sys.exit("the scratch folder must be outside this folder")
    os.makedirs(scr, exist_ok=True)
    only = os.environ.get("ONLY")
    for c in (case_r39, case_r89, case_r40, case_r91, case_r95, case_x12, case_outbox, case_r100_desk):
        if only and c.__name__ not in only.split(","):
            continue
        c(scr)
    bad = [n for n, ok in results if not ok]
    print(f"\n{len(results) - len(bad)} of {len(results)} passed")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
