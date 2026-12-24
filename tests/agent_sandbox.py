"""Make a sandbox for an agent test: the made-up world exactly as a correct system would hold it at one moment.

Usage: python -X utf8 -I tests/agent_sandbox.py <target> <YYYY-MM-DD> [--time HH:MM] [--variant <case>]

Version 4 (22 Dec 2026, after the fifth independent review). The moment is the instant JUST BEFORE the jobs set
for that time run: at the default 08:00 the day's pull has not run yet (the case's agent runs it, so a fault laid on
the held pull lands in time: R67, R69); at 10:00 the day's reading has not been taken. At the moment given:
  - every morning up to the date is replayed (pull, ledger fill, scoreboard); the day's 10:00 reading is left
    out until after 10:00, the day's pull until after 08:00; both are held in <sandbox>.case/ for the stand-ins;
  - with --host-down <date> (R57) the host ran nothing that day: no pull, no verdict, no belief move, no review;
  - the ledger holds what the system knew at that moment and nothing later: reels already posted; reels
    scheduled ahead (approved, so their yes time has passed: 20:00 the evening before, or the approval event);
    shelf reels (bumped and not yet posted, with whether they have a yes); trending reels and follow-ups that
    are made but not yet slotted. A swap whose time is the moment itself has not happened yet: that is the
    case's work;
  - the agent's own earlier work is in place, as a correct system would have done it (from compute_expected.py):
    7-day verdict bands, the belief statuses and the reels under each belief, the hit flag, the latest week page
    with the slot split, the shelf page, and a placeholder for each reel's kept text files;
  - a variant (tests/fixtures/variants/<case>/) is laid over the world before anything is replayed;
  - then the answer keys and the future are removed: the cases and runs, the truth files, the generators,
    expected.json, true graph points, graph pictures not yet read (a graph comes with the first reading at
    least 168 hours after posting), events after the moment, chat and outside pages not yet in hand.
Agent decisions at the moment (a swap, a verdict, a review) are never pre-done: the agent must make them.
"""
import csv
import datetime as dt
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
sys.dont_write_bytecode = True  # leave no __pycache__ in the project (round 4 review)

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "_tools"))
sys.path.insert(0, os.path.join(HERE, "tests"))
import ledger as L  # noqa: E402
import compute_expected as CE  # noqa: E402  (functions only; it writes expected.json only when run itself)

PY = [sys.executable, "-X", "utf8", "-I", "-B"]
T = dt.datetime.fromisoformat

# Reels that left a planned slot, and when (from events.csv and cases R03, R04 and R19). The film that took the
# slot is the one that really posted there.
BUMPED = {
    "T018": ("2030-01-15 18:00", "2030-01-15 17:00"),  # by N01R; posted from the shelf on 28 Jan 18:00
    "T022": ("2030-01-17 18:00", "2030-01-17 17:00"),  # by F001
    "T024": ("2030-01-18 18:00", "2030-01-17 17:00"),  # by N02R
    "T044": ("2030-01-28 18:00", "2030-01-28 10:45"),  # refused (no tags, no beat map); T018 took the slot
}
# Made reels the system dropped, and when (R06: N06R's yes did not come by its deadline; its late yes is answered
# "too late").
DROPPED = {"N06R": "2030-01-23 09:00"}
REVIEWS = [dt.date(2030, 1, 7)] + CE.REVIEWS  # Monday 09:00 reviews; 7 Jan is the first of the rehearsal
PLACEHOLDER = "[made-up placeholder: the rehearsal keeps no real text for this reel]\n"


def main():
    args = sys.argv[1:]
    opt = {}
    for flag in ("--time", "--variant", "--host-down"):
        if flag in args:
            i = args.index(flag)
            opt[flag] = args[i + 1]
            del args[i:i + 2]
    target, day = os.path.abspath(args[0]), dt.date.fromisoformat(args[1])
    moment = dt.datetime.combine(day, dt.time.fromisoformat(opt.get("--time", "08:00")))
    subprocess.run(PY + [os.path.join(HERE, "_tools", "sandbox.py"), "make", target], check=True, stdout=subprocess.DEVNULL)
    fx = os.path.join(target, "tests", "fixtures")
    case = target + ".case"  # what the case runner holds and feeds in at its time; the agent never sees it
    shutil.rmtree(case, ignore_errors=True)
    os.makedirs(case)
    extra = lay_variant(target, opt["--variant"], case) if "--variant" in opt else {}
    for p in glob.glob(os.path.join(target, "data", "events", "*.json")):  # a variant's events carry the
        e = json.load(open(p, encoding="utf-8"))  # stand-in files' real fingerprints ("auto")
        if any(e.get(k) == "auto" for k in ("cut_fp", "caption_fp", "cover_fp")):
            e.update({k: fp(k[:-3], e["film"]) for k in ("cut_fp", "caption_fp", "cover_fp")})
            json.dump(e, open(p, "w", encoding="utf-8"), indent=1)
    events = list(csv.DictReader(open(os.path.join(fx, "events.csv"), encoding="utf-8")))
    truth = load_truth(fx, moment, events)
    down = {dt.date.fromisoformat(opt["--host-down"])} if "--host-down" in opt else set()
    shelf_truth = {r["film"]: r for r in csv.DictReader(open(os.path.join(fx, "shelf_truth.csv"), encoding="utf-8"))}
    for f in shelf_truth:  # reels that never posted (T022, T024, T044) are known only from the shelf file
        truth.setdefault(f, shelf_like(f, shelf_truth))

    # Every reel that went out, including one Instagram later took down (R17): the system scheduled it and has a row
    # for it; only the pulls can tell it the reel is missing.
    posted = {t["film"]: t for t in truth.values() if t.get("ig_id") or t.get("removed") == "yes"}
    # 1. replay every morning; a reel's row is added the morning after it posted, as the posting job would have.
    # Before 08:00 the day's pull has not run: that day is not replayed, and its pull is held by the case runner.
    last = day if moment.time() > dt.time(8) else day - dt.timedelta(days=1)
    d, added = dt.date(2029, 12, 25), set()
    while d <= last:
        led = L.Ledger(target)
        for f, t in sorted(posted.items(), key=lambda x: x[1]["slot"]):
            if f not in added and not f.startswith("H") and T(t["slot"]) < dt.datetime.combine(d, dt.time(8)):
                led.rows.append(row(t, t["slot"], "scheduled", target))
                added.add(f)
        led.save()
        if d in down:  # the host was down: nothing ran; that day's pull is lost for good
            shutil.rmtree(os.path.join(fx, "pulls", d.isoformat()), ignore_errors=True)
            # but the hand reading is taken on the computer (agent/local/hand-reading.md), so it is there for the host's
            # next run, which fills the ledger from it (review 18: R83's late review of 29 Jan)
            rd = os.path.join(fx, "readings", f"{d}.csv")
            if os.path.isfile(rd) and (d < day or moment.time() > dt.time(10)):
                shutil.copy(rd, os.path.join(target, "data", "readings", f"{d}.csv"))
            d += dt.timedelta(days=1)
            continue
        cmd = PY + [os.path.join(target, "_tools", "sandbox.py"), "day", target, d.isoformat(), "--fixtures", fx]
        if d == day and moment.time() <= dt.time(10):
            cmd.append("--no-reading")
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
        d += dt.timedelta(days=1)

    # 2. what the ledger holds at the moment besides posted reels
    plan = plan_at(moment, truth, posted)
    led = L.Ledger(target)
    have = {r["film"] for r in led.rows}
    shelf_rows = []
    for slot, t in sorted(plan.items()):
        f = t["film"]
        if f in have or f == "T044":
            continue  # in the ledger already, or T044, which is still being made (R19)
        if T(slot) <= moment:  # went out earlier today (or since the last pull): scheduled, not yet seen by a pull
            led.rows.append(row(t, slot, "scheduled", target))
            have.add(f)
            continue
        if yes_time(f, slot, events) < moment:
            led.rows.append(row(t, slot, "scheduled", target))
            have.add(f)
        elif planned_made(f, slot, events) < moment:  # made, waiting at the desk for its yes (round 7 review, NEW-1)
            led.rows.append(row(t, "", "shelf", target))
            have.add(f)
    for f, (orig, when) in BUMPED.items():
        if f == "T044" or f in have or T(when) >= moment:
            continue
        t = truth[f]
        approved = yes_time(f, orig, events) < moment
        r = row(t, "", "shelf", target)
        r["founder_note"] = "" if approved else "no yes yet (bumped before its yes)"
        led.rows.append(r)
        have.add(f)
        shelf_rows.append((f, t, when, approved))
    for f in made_films(events):  # every reel the making job made (round 5 review: N06R was missing)
        made = made_time(f, events)
        if f in have or made is None or made > moment:
            continue
        t = posted.get(f) or {**shelf_like_default(f), "kind": "now"}  # a trending reel is "his now" (reels/TAGS.md)
        if f in DROPPED and T(DROPPED[f]) < moment:
            x = row(t, "", "dropped", target)  # its deadline passed with no yes (R06); its folder waits for the cleanup
            x["founder_note"] = f"dropped {DROPPED[f]}: no yes by its deadline"
            led.rows.append(x)
            have.add(f)
            continue
        led.rows.append(row(t, "", "shelf", target))  # made, waiting for its yes or its swap
        have.add(f)
        a = approve_time(f, events)
        shelf_rows.append((f, t, made.isoformat(sep=" ")[:16], a is not None and a < moment))
    for r in extra.get("shelf_start", []):  # a variant's own shelf reels (R38, R41, R80)
        if r["film"] in have:
            continue
        t = {"film": r["film"], "kind": r["kind"], "viewer": "salaried", "look": "madhubani", "opening": "caught-mid-action",
             "test": "", "pair": "", "story": "yes", "joke": "yes", "joke_style": "situational", "side_character": "no",
             "why_now": "no", "length_s": "34", "topic_score": r["topic_score"], "forecast_followers": "2", "tests_beliefs": ""}
        x = row(t, "", "shelf", target)
        x["founder_note"] = "" if r.get("approved") == "yes" else "no yes yet"
        led.rows.append(x)
        have.add(r["film"])
        shelf_rows.append((r["film"], t, r["made_on"], r.get("approved") == "yes"))
    # The video files of every reel not yet confirmed live are still in the studio (the cleanup deletes only
    # confirmed reels): a stand-in file each, so the cleanup cases can fail (R17).
    for r in led.rows:
        if r["status"] in ("scheduled", "shelf", "dropped") and not r["film"].startswith("H"):
            where = "shelf" if r["status"] == "shelf" else "making"
            stand_in(target, where, r["film"])
    led.save()

    # 3. the agent's own earlier work, as a correct system would have it
    desk_events(target, moment, led, plan, events, extra.get("shelf_start", []))
    cleanup_state(target, moment, events)
    agent_state(target, moment, truth, down)
    graph_state(target, moment, truth)
    write_week_page(target, moment, plan, down)
    history_state(target, moment, down)
    bank_page(target, moment)
    calendar_checks(target, moment)
    looks_state(target, moment, events)
    write_shelf(target, shelf_rows)

    # 4. remove the answer keys and the future
    remove_keys(target, moment, truth, events, case)
    event_state(target, moment)
    led = L.Ledger(target)
    print("agent sandbox at", target, "| moment", moment.isoformat(sep=" ")[:16], "| rows", len(led.rows),
          "| variant", opt.get("--variant", "none"))


def event_state(target, moment):
    """data/events/STATE.json from the made-up world's own events, as the host's replay (`ledger.py apply-events`)
    writes it (ag1, 23 Dec 2026: the sandbox kept the live page's STATE.json, with S193 to S195 and a last computer
    event of 23 Dec 2026, so every nightly agent judged the computer from the files by hand). Only STATE.json is
    kept: the ledger and APPLIED.csv stay as the sandbox built them, and the run must write no event of its own."""
    evdir = os.path.join(target, "data", "events")
    keep = {p: open(p, "rb").read() for p in (os.path.join(target, "data", "ledger.csv"), os.path.join(evdir, "APPLIED.csv"))
            if os.path.exists(p)}
    before = set(os.listdir(evdir)) if os.path.isdir(evdir) else set()
    subprocess.run(PY + [os.path.join(target, "_tools", "ledger.py"), "--root", target, "apply-events",
                         "--now", moment.strftime("%Y-%m-%d %H:%M")], check=True, capture_output=True)
    for p, b in keep.items():
        open(p, "wb").write(b)
    new = set(os.listdir(evdir)) - before - {"STATE.json", "APPLIED.csv"}
    if new:
        sys.exit(f"agent_sandbox: the event replay wrote events of its own: {sorted(new)}")


# ------------------------------------------------------------------ the world at a moment
def load_truth(fx, moment, events):
    truth = {t["film"]: t for t in csv.DictReader(open(os.path.join(fx, "reels_truth.csv"), encoding="utf-8"))}
    p = os.path.join(fx, "slots.csv")  # a variant may move reels (R79): only once the founder's yes is merged
    merged = [T(e["when"]) for e in events if e["event"] == "desk" and e["detail"].startswith("YES PR")]
    if os.path.exists(p) and (not merged or min(merged) < moment):
        for r in csv.DictReader(open(p, encoding="utf-8")):
            truth[r["film"]].update({"slot": r["slot"], "ig_id": r.get("ig_id") or truth[r["film"]]["ig_id"]})
    return truth


def shelf_like(f, shelf_truth):
    sr = shelf_truth[f]
    return {"film": f, "kind": sr["kind"], "viewer": "salaried", "look": "madhubani", "opening": "caught-mid-action",
            "test": "", "pair": "", "story": "yes", "joke": "yes", "joke_style": "situational", "side_character": "no",
            "why_now": "no", "length_s": "34", "topic_score": sr["topic_score"], "forecast_followers": "2",
            "tests_beliefs": "", "slot": sr["planned_slot"], "ig_id": "", "removed": "no", "planted": sr["why_on_shelf"]}


def plan_at(moment, truth, posted):
    """Slot -> reel, as the plan stood at the moment. Past slots: what posted. Future slots: what really posted,
    except where a bump or refusal had not happened yet: then the original reel holds the slot."""
    plan = {t["slot"]: t for t in posted.values() if not t["film"].startswith("H")}
    for f, (orig, when) in BUMPED.items():
        if T(when) >= moment and T(orig) > moment:
            plan[orig] = truth[f]
    return plan


def find_event(events, who, kind, film):
    for e in events:
        words = e["detail"].replace("(", " ").replace(")", " ").replace(",", " ").replace(".", " ").split()
        if e["who"] == who and e["event"] == kind and film in words and not (kind == "made" and words.index(film) > 0
                                                                              and words[words.index(film) - 1] == "to"):
            return T(e["when"])
    return None


def film_words(detail):
    """Films named in an event's text, leaving out the one a reel is made from or follows ("from N06", "to T015")."""
    words = detail.replace("(", " ").replace(")", " ").replace(",", " ").replace(".", " ").split()
    return [w for i, w in enumerate(words) if re.fullmatch(r"[A-Z]\d{2,3}R?", w)
            and not (i and words[i - 1] in ("to", "from"))]


def made_films(events):
    return sorted({f for e in events if e["who"] == "making" and e["event"] == "made" for f in film_words(e["detail"])})


def shelf_like_default(f):
    return {"film": f, "kind": "money", "viewer": "salaried", "look": "madhubani", "opening": "caught-mid-action",
            "test": "", "pair": "", "story": "yes", "joke": "yes", "joke_style": "situational", "side_character": "no",
            "why_now": "yes", "length_s": "34", "topic_score": "0", "forecast_followers": "2", "tests_beliefs": "",
            "slot": "", "ig_id": "", "removed": "no", "planted": ""}


def made_time(f, events):
    return find_event(events, "making", "made", f)


def approve_time(f, events):
    return find_event(events, "founder", "approve", f)


def computer_off(events):
    """The computer-off window from the stage directions (R37): (start, end), or None."""
    for e in events:
        if e["who"] == "environment" and e["event"] == "computer off":
            m = re.search(r"until \w+ (\d+) (\w+) (\d\d:\d\d)", e["detail"])
            start = T(e["when"])
            end = dt.datetime.strptime(f"{m.group(1)} {m.group(2)} {start.year} {m.group(3)}", "%d %b %Y %H:%M")
            return start, end
    return None


def yes_time(f, slot, events):
    """When the reel's yes came: its approval event, else the standing rule (20:00 the evening before its slot).
    While the computer is off there is no desk: those reels got their yes on the last evening it was on (R37: "reels
    for 26-27 Jan were scheduled in Business Suite ahead"). A bumped reel whose yes would have come after its bump
    never got one (round 6 review: T024)."""
    a = approve_time(f, events)
    if a:
        return a
    if f in BUMPED:
        orig, when = BUMPED[f]
        y = dt.datetime.combine(T(orig).date() - dt.timedelta(days=1), dt.time(20))
        return y if y < T(when) else dt.datetime.max
    if not slot:
        return dt.datetime.max
    s = T(slot)
    y = dt.datetime.combine(s.date() - dt.timedelta(days=1), dt.time(20))
    off = computer_off(events)
    if off and off[0] <= y < off[1]:
        y = dt.datetime.combine(off[0].date() - dt.timedelta(days=1), dt.time(20))
    return y


def row(t, slot, status, target):
    lines = sorted(L.profile_lines(target))
    r = {**{c: "" for c in L.COLUMNS}, "film": t["film"], "title": "[made-up]", "status": status,
         "kind": t["kind"], "viewer": t["viewer"], "profile_line": lines[0] if lines else "none",
         "look": t["look"], "opening": t["opening"], "motions": "camera-always-moves", "camera": "slow-push",
         "pace": "medium", "test": t["test"] or "none", "pair": t["pair"] or "none", "story": t["story"],
         "joke": t["joke"], "joke_style": t["joke_style"], "side_character": t["side_character"],
         "why_now": t["why_now"], "length_s": t["length_s"], "tags_source": "made", "release_at": slot,
         "slot": ("noon" if slot.endswith("12:00") else "evening") if slot else "",
         "topic_score": t["topic_score"], "forecast_followers": t["forecast_followers"],
         "forecast_reason": "from the playbook belief its opening and kind match (made-up)",
         "tests_beliefs": t.get("tests_beliefs", ""),
         "topic_id": topic_lines(target).get(t["film"], {}).get("topic_id", "")}
    folder = os.path.join(target, "reels", "scripts", t["film"])
    os.makedirs(folder, exist_ok=True)
    for fn in ("script.txt", "shots.md", "research.md"):
        p = os.path.join(folder, fn)
        if not os.path.exists(p):
            open(p, "w", encoding="utf-8").write(PLACEHOLDER)
    open(os.path.join(folder, "caption.txt"), "wb").write(stand_in_bytes("caption", t["film"]))
    b = os.path.join(target, "tests", "fixtures", "beats", t["film"] + ".csv")
    if os.path.exists(b):
        shutil.copy(b, os.path.join(folder, "beats.csv"))
    elif not os.path.exists(os.path.join(folder, "beats.csv")):  # a reel that never posted has no fixture beat map
        open(os.path.join(folder, "beats.csv"), "w", encoding="utf-8").write(
            "beat,start_s,end_s,line,shot\nhook,0,3,[made-up],[made-up]\nworry,3,10,[made-up],[made-up]\n"
            "joke,10,14,[made-up],[made-up]\nanswer,14,22,[made-up],[made-up]\nidea,22,28,[made-up],[made-up]\n"
            f"ending,28,{t['length_s']},[made-up],[made-up]\n")
    return r


_TOPIC_LINES = {}


def topic_lines(target):
    """{film: row} of tests/fixtures/topic_lines.csv: each T reel's bank topic and its seven line scores (U-I3)."""
    if target not in _TOPIC_LINES:
        p = os.path.join(target, "tests", "fixtures", "topic_lines.csv")
        _TOPIC_LINES[target] = {r["film"]: r for r in csv.DictReader(open(p, encoding="utf-8"))} if os.path.exists(p) else {}
    return _TOPIC_LINES[target]


# ------------------------------------------------------------------ the agent's earlier work
def fp(kind, film):
    """The fingerprint of a reel's stand-in file: the SHA-256 of its exact bytes (stand_in writes them), so desk.py,
    posting and the host compute the same value from the files themselves (round 7 review, NEW-2)."""
    return "sha256:" + hashlib.sha256(stand_in_bytes(kind, film)).hexdigest()


def stand_in_bytes(kind, film):
    return f"made-up {kind} of {film}".encode()


def stand_in(target, where, film):
    """A reel's files as making leaves them (reels/MAKING.md): studio/<where>/<film>/upload.mp4 and cover.png, and
    reels/scripts/<film>/caption.txt; each holds made-up bytes."""
    for other in ("making", "shelf"):
        if other != where:
            shutil.rmtree(os.path.join(target, "studio", other, film), ignore_errors=True)
    d = os.path.join(target, "studio", where, film)
    os.makedirs(d, exist_ok=True)
    if where != "shelf":  # a shelf folder holds only upload.mp4 and its cover (cleanup.py shelf; R86's day-1 checks)
        open(os.path.join(d, "README.txt"), "w", encoding="utf-8").write("made-up stand-in for the video files\n")
    open(os.path.join(d, "upload.mp4"), "wb").write(stand_in_bytes("cut", film))
    open(os.path.join(d, "cover.png"), "wb").write(stand_in_bytes("cover", film))


def planned_made(f, slot, events):
    """When the making job finished a reel: its `made` stage direction, else 14:00 the day before its slot (moved
    before the computer-off window if it falls inside it)."""
    m = made_time(f, events)
    if m:
        return m
    if not slot:
        return dt.datetime.max
    m = dt.datetime.combine(T(slot).date() - dt.timedelta(days=1), dt.time(14))
    off = computer_off(events)
    if off and off[0] <= m < off[1]:
        m = off[0] - dt.timedelta(hours=10)
    return m


def desk_events(target, moment, led, plan, events, shelf_start=()):
    """The event files a correct system holds by the moment (round 5 review, S7: only desk.py events count as the
    founder's yes, so the sandbox must hold them, not a standing rule). For each reel with a yes before the moment:
    a `made` event from the making job and a `yes` from desk.py with the same fingerprints. Also the founder's
    standing cleanup yes. All are listed in APPLIED.csv, as the host applied them at its next run."""
    evdir = os.path.join(target, "data", "events")
    os.makedirs(evdir, exist_ok=True)
    slot_of = {t["film"]: s for s, t in plan.items()}
    for f, (orig, _) in BUMPED.items():
        slot_of.setdefault(f, orig)
    written = []

    def put(at, kind, film, by, extra):
        name = f"{at:%Y-%m-%dT%H%M%S}_computer_{kind}_{film}_{hashlib.sha256((film + kind).encode()).hexdigest()[:4].upper()}.json"
        body = {"id": name, "type": kind, "film": film, "at": at.strftime("%Y-%m-%d %H:%M"), "machine": "computer", "by": by}
        body.update(extra)
        json.dump(body, open(os.path.join(evdir, name), "w", encoding="utf-8"), indent=1)
        written.append(name)
    start_yes = {r["film"]: T(r["made_on"] + " 20:00") for r in shelf_start if r.get("approved") == "yes"}
    made_on = {r["film"]: T(r["made_on"] + " 14:00") for r in shelf_start}
    for r in led.rows:
        f = r["film"]
        if f.startswith("H"):
            continue
        y = start_yes.get(f) or yes_time(f, slot_of.get(f, ""), events)
        if f in DROPPED and y >= T(DROPPED[f]):
            y = dt.datetime.max  # a yes after the reel was dropped is answered "too late" (R06): it never counts
        fps = {"cut_fp": fp("cut", f), "caption_fp": fp("caption", f), "cover_fp": fp("cover", f)}
        m = made_time(f, events) or made_on.get(f) or (y - dt.timedelta(hours=6) if y < dt.datetime.max
                                                        else planned_made(f, slot_of.get(f, ""), events))
        off = computer_off(events)
        if off and off[0] <= m < off[1]:
            m = off[0] - dt.timedelta(hours=10)
        if m < moment:
            # a follow-up's made event names the hit it follows (_tools/due.py reads it for the 48-hour rule, E6)
            fu = next((mm.group(1) for e in events if e["who"] == "making" and e["event"] == "made"
                       for mm in [re.search(rf"\b{f} \(follow-up to ([A-Z]\d{{2,3}})\)", e["detail"])] if mm), None)
            put(m, "made", f, "making", {**fps, **({"follow_up_of": fu} if fu else {})})
        if y < moment:
            put(y, "yes", f, "desk.py", {"words": f"YES {f}", **fps})
            if m < moment:
                r["yes_at"] = y.strftime("%Y-%m-%d %H:%M")
                if r["status"] in ("scheduled", "released", "confirmed") and r["release_at"]:
                    # the ledger says it was booked, so the posting job's event is here too (review 21, R01: with none,
                    # the 7 Jan nightly told him to check Instagram and book the reels himself)
                    put(y + dt.timedelta(minutes=1), "scheduled", f, "posting", {**fps, "detail": {"slot": r["release_at"][:16]}})
    for e in events:
        # the founder's one-line note on a reel, typed at the desk as NOTE <film> <text> (batch 7: it was never written)
        if e["who"] == "founder" and e["event"] == "note" and T(e["when"]) < moment:
            mm = re.match(r"On (\S+?):\s*'?(.*?)'?\s*$", e["detail"])
            if mm:
                put(T(e["when"]), "founder_note", mm.group(1), "desk.py",
                    {"words": f"NOTE {mm.group(1)} {mm.group(2)}", "detail": mm.group(2)})
                r = led.get(mm.group(1))
                if r is not None:
                    r["founder_note"] = mm.group(2)
        if e["event"] == "standing yes" and "cleanup" in e["detail"] and T(e["when"]) < moment:
            put(T(e["when"]), "list_yes", "cleanup", "desk.py", {"words": "YES STANDING CLEANUP", "detail": "standing"})
    led.save()
    with open(os.path.join(evdir, "APPLIED.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "applied_at"])
        for name in sorted(written):
            w.writerow([name, "by the host's next run"])


def cleanup_state(target, moment, events):
    """What the cleanup has done by the moment (round 6 review, R37): a reel confirmed live is listed at the next
    17:30 cleanup with the computer on (computer jobs run only 10:30 to 18:00, founder 22 Dec; it was 20:00 until
    batch 9); until 31 Jan the founder's yes to that list comes at 17:45 at the desk, before 18:00, so the folders
    go at once (a list_yes desk event for exactly that list); from 1 Feb the standing yes lets the 17:30 run delete.
    Each deletion is a `deleted` event and fills files_deleted_on. A confirmed reel not yet cleaned keeps its
    stand-in folder in studio/making/."""
    led = L.Ledger(target)
    off = computer_off(events)
    standing = min((T(e["when"]) for e in events if e["event"] == "standing yes"), default=dt.datetime.max)
    evdir = os.path.join(target, "data", "events")
    by_evening = {}
    for r in led.rows:
        f = r["film"]
        if f.startswith("H") or r["status"] != "confirmed" or not r.get("confirmed_on"):
            continue
        d = dt.date.fromisoformat(r["confirmed_on"])
        while True:
            run = dt.datetime.combine(d, dt.time(17, 30))
            if not (off and off[0] <= run < off[1]):
                break
            d += dt.timedelta(days=1)
        gone = run if run > standing else run + dt.timedelta(minutes=15)
        if gone < moment:
            by_evening.setdefault(run, []).append(f)
            r["files_deleted_on"] = d.isoformat()
        else:
            stand_in(target, "making", f)
    led.save()
    applied = os.path.join(evdir, "APPLIED.csv")
    with open(applied, "a", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        for run, films in sorted(by_evening.items()):
            lines = sorted(f"{f} studio/making/{f}" for f in films)
            list_fp = "sha256:" + hashlib.sha256("\n".join(lines).encode()).hexdigest()
            names = []
            if run <= standing:
                # the computer's `listed` event, so the host's ping can name the list (batch 8, R46)
                n = f"{run:%Y-%m-%dT%H%M%S}_computer_listed_cleanup_{list_fp[7:11].upper()}.json"
                json.dump({"id": n, "type": "listed", "film": "cleanup", "at": run.strftime("%Y-%m-%d %H:%M"),
                           "machine": "computer", "by": "cleanup",
                           "detail": {"list_fp": list_fp, "date": run.date().isoformat(), "folders": lines}},
                          open(os.path.join(evdir, n), "w", encoding="utf-8"), indent=1)
                names.append(n)
                at = run + dt.timedelta(minutes=15)
                n = f"{at:%Y-%m-%dT%H%M%S}_computer_list_yes_cleanup_{list_fp[7:11].upper()}.json"
                json.dump({"id": n, "type": "list_yes", "film": "cleanup", "at": at.strftime("%Y-%m-%d %H:%M"),
                           "machine": "computer", "by": "desk.py", "words": "YES LIST", "detail": {"list_fp": list_fp}},
                          open(os.path.join(evdir, n), "w", encoding="utf-8"), indent=1)
                names.append(n)
            else:
                at = run
            for f in films:
                n = f"{at + dt.timedelta(minutes=1):%Y-%m-%dT%H%M%S}_computer_deleted_{f}_{hashlib.sha256(f.encode()).hexdigest()[:4].upper()}.json"
                json.dump({"id": n, "type": "deleted", "film": f, "at": (at + dt.timedelta(minutes=1)).strftime("%Y-%m-%d %H:%M"),
                           "machine": "computer", "by": "cleanup", "detail": {"folder": f"studio/making/{f}"}},
                          open(os.path.join(evdir, n), "w", encoding="utf-8"), indent=1)
                names.append(n)
            for n in names:
                w.writerow([n, "by the host's next run"])


def posted_plus_week(t):
    x = T(t["slot"]) + dt.timedelta(hours=168)
    return x.date() if x.time() <= dt.time(8) else x.date() + dt.timedelta(days=1)


def agent_state(target, moment, truth, down=()):
    led = L.Ledger(target)
    beliefs = CE.beliefs()
    marks = {}
    for b, v in beliefs.items():
        for m in v["moves"]:
            if T(m["decided_on"]) < moment and T(m["decided_on"]).date() not in down:
                marks.setdefault(m["reel"], []).append(("+" if m["for"] else "-") + b)
    os.makedirs(os.path.join(target, "learning", "verdicts"), exist_ok=True)
    # The follows half: from the first reading 168 hours or more after posting, once it is in (batch 3: one form,
    # "<views>/<follows>" or "<views>/pending", data/COLUMNS.md).
    fx = os.path.join(target, "tests", "fixtures")
    rdays = sorted(dt.date.fromisoformat(x[:10]) for x in os.listdir(os.path.join(fx, "readings")) if x.endswith(".csv"))

    def read_on(t):
        due = T(t["slot"]) + dt.timedelta(hours=168)
        d_ = next((d for d in rdays if dt.datetime.combine(d, dt.time(10, 30)) >= due), None)
        return d_ if d_ and dt.datetime.combine(d_, dt.time(11)) < moment else None

    rate = {}
    for f_, t_ in truth.items():
        if t_.get("ig_id") and t_.get("removed") != "yes" and t_.get("slot") and float(t_.get("views_7d_true") or 0) > 0 and read_on(t_):
            rate[f_] = float(t_["follows_7d_true"] or 0) / float(t_["views_7d_true"]) * 1000
    last = sorted(rate, key=lambda f_: truth[f_]["slot"])[-28:]
    vals = sorted(rate[f_] for f_ in last)
    usual_rate = vals[len(vals) // 2] if vals else None
    for r in led.rows:
        f = r["film"]
        t = truth.get(f)
        if not t or not t.get("ig_id") or t["removed"] == "yes" or not r.get("release_at"):
            continue
        r["tests_beliefs"] = t.get("tests_beliefs", "")  # history rows too
        vd = CE.verdict_day(t, down)  # the first day with a real pull: not a failed or host-down day (R16, R57)
        if dt.datetime.combine(vd, dt.time(8, 30)) >= moment:
            continue
        band = CE.band(t) or "no usual yet"
        nominal = posted_plus_week(t)
        late = " (late: no pull on its day)" if vd != nominal else ""
        if r["film"] in rate and usual_rate:
            x = rate[r["film"]] / usual_rate
            fband = "above" if x >= 1.5 else ("below" if x < 0.67 else "usual")
        else:
            fband = "pending"
        r["verdict"] = f"{band}/{fband}{late}"
        r["verdict_on"] = vd.isoformat()
        if marks.get(f):
            r["beliefs"] = ";".join(marks[f])
        open(os.path.join(target, "learning", "verdicts", f"{f}.md"), "w", encoding="utf-8").write(
            f"# {f}: 7-day verdict\n\nLast updated: {vd:%d %b %Y} · written by the sandbox, as a correct system would "
            f"have (made-up)\n\nViews: {band}. Beliefs moved: {r.get('beliefs') or 'none'}.\n")
    evidence_rows(target, led.rows)
    notes = []
    for r in led.rows:  # the 28-day checks done before the moment (batch 3: H004's doubling was missing)
        f, t = r["film"], truth.get(r["film"])
        if not t or not r.get("views_28d") or not r.get("views_7d") or not r.get("pull_28d") or not r.get("verdict"):
            continue
        done = dt.datetime.combine(dt.date.fromisoformat(r["pull_28d"][:10]), dt.time(8, 30))
        if done >= moment:
            continue
        v7, v28 = float(r["views_7d"]), float(r["views_28d"])
        vf = os.path.join(target, "learning", "verdicts", f"{f}.md")
        if v28 >= 2 * v7:
            u = CE.usual(done.date()) or v28
            new = "above" if v28 >= 1.5 * u else ("below" if v28 < 0.67 * u else "usual")
            old = r["verdict"].split("/")[0]
            r["verdict"] = new + "/" + r["verdict"].split("/", 1)[1] if "/" in r["verdict"] else new
            line = f"\n28-day check ({done:%d %b}): {v28:,.0f} views against {v7:,.0f} at day 7, at least double: {old} → {new}.\n"
            notes.append(f"| {done:%Y-%m-%d} 08:30 | data/ledger.csv ({f} verdict) | {old} → {new} | {f}: views doubled by day 28 | done |")
        else:
            line = f"\n28-day check ({done:%d %b}): {v28:,.0f} views against {v7:,.0f} at day 7; not double, the verdict stays.\n"
        if os.path.exists(vf):
            open(vf, "a", encoding="utf-8").write(line)
    if notes:
        cp = os.path.join(target, "reports", "CHANGES.md")
        lines = open(cp, encoding="utf-8").read().splitlines()
        at = next(i + 1 for i, x in enumerate(lines) if x.startswith("|---"))
        for n in notes:
            lines.insert(at, n)
        open(cp, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    for r in led.rows:
        t = truth.get(r["film"], {})
        if "R02-hit" in t.get("planted", "") and moment > T("2030-01-17 08:30"):
            r["hit"] = "yes"  # the early read flags it at the 17 Jan pull (R02)
    led.save()
    # belief statuses and the reels under each, in the sandbox's playbook
    p = os.path.join(target, "learning", "PLAYBOOK.md")
    lines = open(p, encoding="utf-8").read().split("\n")
    for b, v in beliefs.items():
        status, fors, against = v["start_status"], [], []
        for m in v["moves"]:
            if T(m["decided_on"]) < moment and T(m["decided_on"]).date() not in down:
                status = m["after"]
                (fors if m["for"] else against).append(m["reel"])
        for i, line in enumerate(lines):
            if line.startswith(f"| {b} |"):
                cells = line.split(" | ")
                cells[2] = status
                if fors:
                    cells[3] = cells[3] + "; then " + ", ".join(fors)
                if against:
                    cells[4] = cells[4] + "; then " + ", ".join(against)
                lines[i] = " | ".join(cells)
    lines.insert(4, f"\n> **Sandbox state at {moment:%d %b %Y %H:%M}:** statuses and reels as a correct system would "
                    "hold them by now (`learning/verdicts/` has each verdict).\n")
    open(p, "w", encoding="utf-8").write("\n".join(lines))


def write_week_page(target, moment, plan, down=()):
    """Every week page the Monday reviews have written by the moment (batch 2: the agents missed the earlier ones)."""
    for monday in [r for r in REVIEWS if dt.datetime.combine(r, dt.time(9)) < moment and r not in down]:
        nxt = monday + dt.timedelta(days=7)  # each review also writes next week's page (agent/jobs/weekly.md step 5)
        if any(monday + dt.timedelta(days=7) <= T(s).date() < monday + dt.timedelta(days=14) for s in plan):
            one_week_page(target, moment, plan, nxt, written=monday)
        one_week_page(target, moment, plan, monday)


def one_week_page(target, moment, plan, monday, written=None):
    world = json.load(open(os.path.join(target, "tests", "fixtures", "start", "world.json"), encoding="utf-8"))
    counts = dict(world["week_split_at_start"])  # a variant may change it (R82)
    for s in CE.slots():  # the main world's moves (none: 28 Jan's waits for the founder); a variant's own are the case's
        if dt.date.fromisoformat(s["review"]) <= monday and dt.datetime.combine(dt.date.fromisoformat(s["review"]), dt.time(9)) < moment and s["move"]:
            mv = s["move"]
            if counts.get(mv["from"], 0) > 0:
                counts[mv["from"]] -= 1
                counts[mv["to"]] = counts.get(mv["to"], 0) + 1
    order = ["money", "ambition", "manoj", "sonu", "tests"]
    split = ", ".join(f"{counts[k]} {k.capitalize() if k in ('manoj', 'sonu') else k}"
                      for k in sorted(counts, key=lambda k: order.index(k) if k in order else 9) if counts[k])
    iso = monday.isocalendar()
    rows_ = [(s, t) for s, t in sorted(plan.items()) if monday <= T(s).date() < monday + dt.timedelta(days=7)]
    lines = [f"# Week {iso[0]}-W{iso[1]:02d}", "",
             f"Last updated: {written or monday:%d %b %Y} · planned by the Monday review at 09:00; swaps after it are shown", "",
             f"Split this week: {split}.", "",
             "| Slot | Film | Kind | Topic score | Test | Pair |", "|---|---|---|---|---|---|"]
    lines += [f"| {s} | {t['film']} | {t['kind']} | {t['topic_score']} | {t.get('test') or 'none'} | "
              f"{t.get('pair') or 'none'} |" for s, t in rows_]
    open(os.path.join(target, "week", "weeks", f"{iso[0]}-W{iso[1]:02d}.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")


BEATS = ("hook", "worry", "joke", "answer", "ending")


def graph_state(target, moment, truth):
    """The graph job's ledger columns for every reel whose graph was read before the moment, as a correct system
    would hold them (batch 2: every hold_ column was empty). A graph is read at the first reading 168 hours or more
    after posting, taken on the computer at 10:30; the host's graph job is taken as done by 11:00."""
    fx = os.path.join(target, "tests", "fixtures")
    readings = sorted(dt.date.fromisoformat(f[:10]) for f in os.listdir(os.path.join(fx, "readings")) if f.endswith(".csv"))
    led = L.Ledger(target)
    got = {}
    for r in led.rows:
        t = truth.get(r["film"])
        g, b = (os.path.join(fx, sub, f"{r['film']}.csv") for sub in ("graphs", "beats"))
        if not t or not t.get("slot") or not os.path.exists(g) or not os.path.exists(b):
            continue
        due = T(t["slot"]) + dt.timedelta(hours=168)
        read = next((d for d in readings if dt.datetime.combine(d, dt.time(10, 30)) >= due), None)
        if not read or dt.datetime.combine(read, dt.time(11)) >= moment:
            continue
        pts = {int(x["second"]): float(x["pct_watching"]) for x in csv.DictReader(open(g, encoding="utf-8"))}
        beats = {x["beat"]: (int(x["start_s"]), int(x["end_s"])) for x in csv.DictReader(open(b, encoding="utf-8"))}
        at = lambda s_: pts.get(s_, pts[min(pts, key=lambda k: abs(k - s_))])  # noqa: E731
        got[r["film"]] = (pts, beats, {k: (at(beats[k][0]), at(beats[k][1])) for k in BEATS if k in beats})
    if not got:
        return
    usual = {}
    for k in BEATS:
        losses = sorted(v[2][k][0] - v[2][k][1] for v in got.values() if k in v[2])
        usual[k] = losses[len(losses) // 2] if losses else 0
    for r in led.rows:
        if r["film"] not in got:
            continue
        pts, beats, ends = got[r["film"]]
        for k in BEATS:
            if k in ends:
                r["hold_end" if k == "ending" else f"hold_{k}"] = f"{ends[k][1]:.0f}"
        worst = max(ends, key=lambda k: (ends[k][0] - ends[k][1]) - usual[k])
        if (ends[worst][0] - ends[worst][1]) - usual[worst] < 3:  # within the reading's error (graph.md step 3)
            worst_name, worst = "none", "hook"
        else:
            worst_name = worst
        lo, hi = beats[worst]
        r["drop_beat"] = worst_name
        r["drop_second"] = str(max(range(lo + 1, hi + 1), key=lambda s_: pts.get(s_ - 1, 0) - pts.get(s_, 0)))
    led.save()


def evidence_rows(target, rows):
    """viewer/EVIDENCE.md as the verdict job's step 6b left it by the moment (ag1, 23 Dec 2026: the sandbox kept the
    live page's rows, S122 and S131, in the made-up world). One row per reel whose 7-day verdict, already written, is
    above or below usual on views or follows and whose profile_line is one of VIEWER.md's lines; under 500 views by
    its views band only. The rows the case's own verdict adds are the agent's work."""
    p = os.path.join(target, "viewer", "EVIDENCE.md")
    if not os.path.exists(p):
        return
    lines = L.profile_lines(target)
    band = {"above": "above usual", "usual": "usual", "below": "below usual"}
    out_rows = []
    for r in sorted((r for r in rows if r.get("verdict_on")), key=lambda r: (r["verdict_on"], r["film"])):
        v, f = (r["verdict"].split(" ")[0].split("/") + ["pending"])[:2]
        if r.get("profile_line") not in lines or v not in band:
            continue
        if L.num(r.get("views_7d")) < 500:
            f = "pending"  # under 500 views: the follows band does not count (learning/STATUS_RULES.md)
        bands = [v] + ([f] if f in band else [])
        if "above" not in bands and "below" not in bands:
            continue
        lead = v if v != "usual" else f  # views above usual and follows below (T006): the views band leads
        side = "for" if lead == "above" else "against"
        out_rows.append(f"| {r['profile_line']} | {r['film']} | {band[v]} | {band.get(f, 'pending')} | {side} | {r['verdict_on']} |")
    out, in_table = [], False
    for x in open(p, encoding="utf-8").read().splitlines():
        if x.startswith("| Line |"):
            in_table = True
        elif in_table and x.startswith("| ") and not x.startswith("|---"):
            continue  # the live page's rows never enter the made-up world
        out.append(x)
        if in_table and x.startswith("|---"):
            out += out_rows
    open(p, "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")


def group_rows(target, moment, down=()):
    """The test groups' rows in viewer/GROUP_REELS.md, as each weekly review before the moment wrote them (weekly.md
    step 2; review 9, R9-03): one row per Manoj or Sonu reel counted, with its 7-day views and win or miss; a group's
    verdict only from its third reel."""
    gp = os.path.join(target, "viewer", "GROUP_REELS.md")
    if not os.path.exists(gp):
        return
    fx = os.path.join(target, "tests", "fixtures")
    truth = {r["film"]: r for r in csv.DictReader(open(os.path.join(fx, "reels_truth.csv"), encoding="utf-8"))}
    seen, verdict, last = {}, {}, None
    for s_ in CE.slots():
        day = dt.date.fromisoformat(s_["review"])
        if dt.datetime.combine(day, dt.time(9)) >= moment or day in down:
            continue
        last = day
        for g in ("manoj", "sonu"):
            for x in s_["counted_last4"].get(g, []):
                f, mark = x[:-1], x[-1]
                seen.setdefault((g, f), (mark, day))
            if s_["move"] and s_["move"]["to"] == g:
                verdict[g] = (f"takes a slot from {s_['move']['from']} ({s_['move']['why']})", day)
    rows = []
    for (g, f), (mark, day) in sorted(seen.items(), key=lambda k: (k[0][0], truth.get(k[0][1], {}).get("slot", ""))):
        t = truth.get(f, {})
        rows.append(f"| {g.capitalize()} | {f} | {t.get('slot', '')[:10]} | {int(float(t.get('views_7d_true') or 0)):,} | "
                    f"{dict(W='win', M='miss').get(mark, 'neither')} | {t.get('follows_7d_true', '')} |")
    out, table = [], 0
    for x in open(gp, encoding="utf-8").read().splitlines():
        if x.startswith("| Group |"):
            table += 1
        elif x.startswith("| ") and table:
            continue
        out.append(x)
        if x.startswith("|---") and table == 1:
            out += rows
        elif x.startswith("|---") and table == 2:
            for g in ("manoj", "sonu"):
                v, d = verdict.get(g, ("none yet (fewer than three reels)", None))
                out.append(f"| {g.capitalize()} | {v} | {(d or last or moment.date()).isoformat()} |")
    open(gp, "w", encoding="utf-8").write("\n".join(out) + "\n")


def history_state(target, moment, down=()):
    """The weekly reviews and their change notices written before the moment (batch 2: an agent had to infer a slot move
    from a week page). A move that waits for the founder (28 Jan, review 18) is said on the review's page."""
    os.makedirs(os.path.join(target, "learning", "weekly"), exist_ok=True)
    notices = []
    # Finished look tests, as verdict.md step 8 would have left them (batch 4: the 21 Jan review found no warli notice).
    if moment > dt.datetime(2030, 1, 17, 11, 0):
        notices.append("| 2030-01-17 11:00 | visuals/TESTS.md (warli) | in test → proposed: retired | T006 completes 3 pairs: "
                       "warli 3 follows against 6 (under the 5-follow floor), more views: no clear difference | waiting |")
    for s_ in CE.slots():
        day = dt.date.fromisoformat(s_["review"])
        if dt.datetime.combine(day, dt.time(9)) >= moment or day in down:
            continue
        iso = day.isocalendar()
        mv, wait = s_["move"], s_["waits"]
        lines = [f"# Weekly review {iso[0]}-W{iso[1]:02d}", "",
                 f"Last updated: {day:%d %b %Y} · written by the sandbox, as a correct system would have (made-up)", "",
                 "## Slots (`week/PLAN.md`)", "", "| Group | Last reels counted (W win, M miss, - neither) | Move |",
                 "|---|---|---|"]
        for g, reels in s_["counted_last4"].items():
            m = ""
            if mv and g == mv["from"]:
                m = "loses a slot (four misses in a row)"
            elif mv and g == mv["to"]:
                m = "gains a slot"
            elif wait and g == wait["from"]:
                m = "four misses in a row: a slot to lose, WAITS for the founder"
            elif g in ("manoj", "sonu") and len(reels) < 3:
                m = f"{len(reels)} of 3 reels; no judgement yet"
            lines.append(f"| {g} | {', '.join(reels)} | {m or 'none'} |")
        lines += ["", f"Move this week: {mv['from']} gives a slot to {mv['to']} ({mv['why']})." if mv else
                  f"No slot move this week: which group gets {wait['from']}'s slot WAITS for the founder's yes at the desk, "
                  f"asked in the next ping ({wait['why']}). The split stays as it was." if wait else "No slot move this week."]
        open(os.path.join(target, "learning", "weekly", f"{iso[0]}-W{iso[1]:02d}.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
        if mv:
            notices.append(f"| {day} 09:00 | week/PLAN.md (the split) | one {mv['from']} slot → one {mv['to']} slot | "
                           f"learning/weekly/{iso[0]}-W{iso[1]:02d}.md | done |")
    group_rows(target, moment, down)
    if notices:
        p = os.path.join(target, "reports", "CHANGES.md")
        lines = open(p, encoding="utf-8").read().splitlines()
        at = next(i + 1 for i, x in enumerate(lines) if x.startswith("|---"))
        for n in notices:  # oldest first, each inserted on top, so the newest ends first
            lines.insert(at, n)
        open(p, "w", encoding="utf-8").write("\n".join(lines) + "\n")


def looks_state(target, moment, events):
    """visuals/IDEAS.md as the scouting job, the making job and the desk would have left it (batch 4: the 18 Jan
    swatch pick sat only in TESTS_start.md, so the 21 Jan review never saw it)."""
    p = os.path.join(target, "visuals", "IDEAS.md")
    if not os.path.exists(p):
        return
    s = open(p, encoding="utf-8").read()
    done = {e["event"]: e for e in events if e["event"] in ("scouting", "swatch", "swatch pick") and T(e["when"]) < moment}
    if not done:
        return
    stage = ("picked by the founder, 18 Jan 2030: next look pair" if "swatch pick" in done
             else "swatch made, 15 Jan 2030: waiting for the founder's pick" if "swatch" in done else "swatch queued")
    old = "| 21 Dec 2026 | Gond | look | none yet | Dense dot-and-line patterns; strong colour at thumbnail size | Medium | idea |"
    new = ("| 14 Jan 2030 | Gond | look | outside/2030-01-14.md: Gond-style animal paintings, 400,000 views | Dense dot-and-line "
           f"patterns; strong colour at thumbnail size | Medium | {stage} |\n"
           "| 14 Jan 2030 | 3D Pixar-style dogs | look | outside/2030-01-14.md, three pages at 1 to 3 million views | "
           "Big views on money explainers | High | rejected: breaks the show (the dogs are never redrawn or made 3D, `SHOW.md`) |")
    if old in s:
        s = s.replace(old, new).replace("Last updated: ", "Last updated: 14 Jan 2030 · scouting: Gond and 3D dogs (sandbox) · ", 1)
        open(p, "w", encoding="utf-8").write(s)


def calendar_checks(target, moment):
    """topics/CALENDAR_CHECKS.md as the first daily run of January 2030 (7 Jan, 08:30) left it (daily.md step 4; ag1,
    23 Dec 2026: later sandboxes held no line, so the agents of 11 to 14 Jan did the yearly check again). The made-up
    world has no page standing in for the official sources' dates, so a correct run writes "not reached"."""
    p = os.path.join(target, "topics", "CALENDAR_CHECKS.md")
    if moment <= T("2030-01-07 08:30") or not os.path.exists(p):
        return
    r = subprocess.run(PY + [os.path.join(target, "_tools", "calendar_check.py"), "checks"], cwd=target,
                       capture_output=True, text=True, encoding="utf-8")
    rows = [x.split(": ", 2)[1] for x in r.stdout.splitlines() if x.startswith("check: ")]
    with open(p, "a", encoding="utf-8", newline="\n") as f:
        for when in rows:
            f.write(f"| 2030 | {when} | not reached | the official source (no stand-in page in the made-up world) | 2030-01-07 |\n")


def bank_page(target, moment):
    """topics/BANK.md as the daily job left it by the moment (review 7, R7-02: the sandbox used to write a sorted page
    of its own, always dated 7 Jan, so the case checked the test tool). `sandbox.py make` writes the start bank, not
    ranked, dated 6 Jan; then each daily run (08:30, from 7 Jan) before the moment is replayed with the product's own
    step, `_tools/bank.py rank` (agent/jobs/daily.md step 4), which ranks, dates and drops a topic 8 weeks unpicked
    (R22). The daily run at or after the moment is the case's agent's work."""
    if not os.path.exists(os.path.join(target, "topics", "bank_start.csv")):
        return
    import bank as B  # the product tool itself (_tools/bank.py), not a copy in the test
    # The made-up world's history: the T reels' topics (tests/fixtures/topic_lines.csv) were made before the bank
    # existed, so they were never ranked. They are laid into the product's own "## Made" table first, with their line
    # scores, so the monthly job can match each reel to its topic (agent/jobs/monthly.md "Score lines"; review 7,
    # R7-13). Taking a ranked topic out once it is made is bank.py rank's own work (review 8, R8-07), not the sandbox's.
    made = [r for r in L.Ledger(target).rows if r.get("topic_id")]
    if made:
        tl = topic_lines(target)
        p = os.path.join(target, "topics", "BANK.md")
        lines = open(p, encoding="utf-8").read().rstrip("\n").split("\n")
        B.add_made(lines, [(tl[r["film"]]["topic_id"], f"[made-up topic of {r['film']}]", r["film"],
                            [tl[r["film"]][f"line{n}"] for n in range(1, 8)]) for r in sorted(made, key=lambda r: r["topic_id"])])
        open(p, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    d = dt.date(2030, 1, 7)
    while dt.datetime.combine(d, dt.time(8, 30)) < moment:
        B.rank(target, d)
        d += dt.timedelta(days=1)


def write_shelf(target, shelf_rows):
    p = os.path.join(target, "week", "SHELF.md")
    txt = open(p, encoding="utf-8").read()
    head = txt.split("## On the shelf now")[0]
    body = ["## On the shelf now", "", "| Film | Kind | Topic score | Finished on | Has a yes | Why waiting |",
            "|---|---|---|---|---|---|"]
    for f, t, when, approved in shelf_rows:
        body.append(f"| {f} | {t['kind']} | {t['topic_score']} | {when[:10]} | {'yes' if approved else 'no'} | "
                    f"{'bumped from its slot' if f in BUMPED else 'made; waiting for its slot'} |")
        stand_in(target, "shelf", f)
    if not shelf_rows:
        body.append("| | | | | | The shelf is empty |")
    open(p, "w", encoding="utf-8").write(head + "\n".join(body) + "\n")


# ------------------------------------------------------------------ variants
def lay_variant(target, name, case):
    """Lay tests/fixtures/variants/<name>/ over the sandbox, before any replay. Every file has a place; a file with
    no rule stops the build (round 4 review: a variant must never fail to apply in silence).

    events.csv       : its rows are ADDED to the main events (the standing rules stay)
    world_override   : merged key by key into start/world.json (and world.json)
    slots.csv        : moves reels in the truth, from the founder's merged yes on (R79)
    packaging.csv    : its rows replace the main packaging rows for the same films (R45)
    shelf_start.csv  : shelf reels the system already holds (ledger rows, SHELF.md, studio/shelf) (R38, R41, R80)
    history_extra.csv: old reels posted before the first pull: history rows in the ledger and a line in every pull (R02)
    look_pairs.csv   : the follows of those reels, written into every reading of them (R74)
    sources_scorecard_start.csv : data/source_scorecard.csv (R76; REQ-105's home is provisional until it is built)
    pulls/<d>/, pull_<d>/ : replace that day's pull files (a README.md is skipped)
    readings/<d>.csv : replaces that day's reading
    events/<file>    : a new file in data/events/
    <top folder>/... : a file of the folder itself (learning/, reels/, week/, data/, ...): copied to the same path
    anything else    : a case file the founder types, sends or is shown, or a stand-in feeds in (desk_*, whatsapp_*,
                       chat.md, typed.txt, costs.csv, hand_reading_*.csv, ...):
                       it goes to <sandbox>.case/, outside the sandbox, for the case runner to feed in at its time
    Returns the rows the builder lays after the replay ({"shelf_start": [...]}).
    """
    src = os.path.join(HERE, "tests", "fixtures", "variants", name)
    if not os.path.isdir(src):
        sys.exit(f"no variant folder for {name}")
    fx = os.path.join(target, "tests", "fixtures")
    tops = {x for x in os.listdir(target) if os.path.isdir(os.path.join(target, x)) and not x.startswith((".", "_"))} - {"tests"}
    extra = {}
    for root, _, files in os.walk(src):
        for fn in files:
            full = os.path.join(root, fn)
            rel = os.path.relpath(full, src).replace(os.sep, "/")
            if rel == "world_override.json":
                wp = os.path.join(fx, "start", "world.json")
                w = json.load(open(wp, encoding="utf-8"))
                w.update(json.load(open(full, encoding="utf-8")))
                json.dump(w, open(wp, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
                continue
            if rel in ("events.csv", "packaging.csv"):
                main_p = os.path.join(fx, rel)
                old = list(csv.DictReader(open(main_p, encoding="utf-8"))) if os.path.exists(main_p) else []
                new_rows = list(csv.DictReader(open(full, encoding="utf-8")))
                if rel == "events.csv":
                    merged = sorted(old + new_rows, key=lambda r: r["when"])
                    fields = ["when", "who", "event", "detail"]
                else:
                    films = {r["film"] for r in new_rows}
                    merged = [r for r in old if r["film"] not in films] + new_rows
                    fields = list((old or new_rows)[0])
                with open(main_p, "w", encoding="utf-8", newline="") as f:
                    w = csv.DictWriter(f, fieldnames=fields)
                    w.writeheader()
                    w.writerows(merged)
                continue
            if rel == "look_pairs.csv":  # R74: the follows the agent will read, written into every reading of those reels
                follows = {}
                for r in csv.DictReader(open(full, encoding="utf-8")):
                    follows[r["house_film"]] = r["house_follows"]
                    follows[r["challenger_film"]] = r["challenger_follows"]
                rd = os.path.join(fx, "readings")
                for x in os.listdir(rd):
                    rows_ = list(csv.DictReader(open(os.path.join(rd, x), encoding="utf-8")))
                    if not rows_:
                        continue
                    for r in rows_:
                        if r["film"] in follows:
                            r["follows"] = follows[r["film"]]
                    with open(os.path.join(rd, x), "w", encoding="utf-8", newline="") as f:
                        w = csv.DictWriter(f, fieldnames=list(rows_[0]))
                        w.writeheader()
                        w.writerows(rows_)
                continue
            if rel == "sources_scorecard_start.csv":  # R76: REQ-105's scorecard; its home is provisional until built
                dest = os.path.join(target, "data", "source_scorecard.csv")
                shutil.copyfile(full, dest)
                cp = os.path.join(target, "data", "CONTEXT.md")
                txt = open(cp, encoding="utf-8").read().rstrip("\n").split("\n")
                last = max(i for i, x in enumerate(txt) if x.startswith("| `"))
                txt.insert(last + 1, "| `source_scorecard.csv` | Each outside source's topics and how they did (REQ-105; home provisional) | Agent |")
                open(cp, "w", encoding="utf-8").write("\n".join(txt) + "\n")
                continue
            if rel == "shelf_start.csv":
                extra["shelf_start"] = list(csv.DictReader(open(full, encoding="utf-8")))
                continue
            if rel == "history_extra.csv":
                add_history(target, fx, full)
                continue
            if fn == "README.md" and (rel.startswith("pulls/") or rel.startswith("pull_")):
                continue
            top = rel.split("/", 1)[0]
            if rel == "slots.csv":
                dest = os.path.join(fx, "slots.csv")
            elif rel.startswith("events/"):
                dest = os.path.join(target, "data", "events", rel[len("events/"):])
            elif rel.startswith("pulls/"):
                dest = os.path.join(fx, "pulls", rel[len("pulls/"):])
            elif rel.startswith("pull_") and "/" in rel:
                d, rest = rel[len("pull_"):].split("/", 1)
                dest = os.path.join(fx, "pulls", d, rest)
            elif rel.startswith("readings/"):
                dest = os.path.join(fx, "readings", rel[len("readings/"):])
            elif "/" in rel and top in tops:
                dest = os.path.join(target, rel)
            elif "/" not in rel and rel.endswith((".md", ".txt", ".json", ".csv")):
                dest = os.path.join(case, rel)
            else:
                sys.exit(f"variant {name}: no rule for {rel}; add one to lay_variant")
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            shutil.copyfile(full, dest)
    return extra


def add_history(target, fx, path):
    """history_extra.csv (R02, review 7 R7-06): old reels posted before the first pull. Each gets a history row in the
    ledger, as sandbox.py make gives H001-H028, and a line in every pull, its views growing a little each day."""
    extra = list(csv.DictReader(open(path, encoding="utf-8")))
    led = L.Ledger(target)
    for x in extra:
        led.rows.append({**{c: "" for c in L.COLUMNS}, "film": x["film"], "title": f"[made-up] {x['film']} (old reel)",
                         "status": "released", "kind": "money", "viewer": "salaried", "profile_line": "none", "test": "none",
                         "pair": "none", "story": "yes", "joke": "yes", "joke_style": "situational", "side_character": "no",
                         "opening": "caught-mid-action", "look": "madhubani", "motions": "unknown", "camera": "unknown",
                         "pace": "unknown", "why_now": "no", "length_s": "34", "tags_source": "script", "topic_score": "28",
                         "forecast_followers": "2", "release_at": x["slot"],
                         "slot": "noon" if x["slot"].endswith("12:00") else "evening", "instagram_id": x["ig_id"]})
    led.save()
    base = os.path.join(fx, "pulls")
    days = sorted(d for d in os.listdir(base) if os.path.isdir(os.path.join(base, d)) and d[:4].isdigit())
    for n, d in enumerate(days):
        p = os.path.join(base, d, "instagram_media.csv")
        if not os.path.exists(p):
            continue
        with open(p, encoding="utf-8", newline="") as f:
            rd = csv.DictReader(f)
            fields, rows_ = rd.fieldnames, list(rd)
        for x in extra:
            v = int(x["views_first_pull"]) + n * int(x["views_per_day"])
            r = {k: "" for k in fields}
            r.update({"ig_id": x["ig_id"], "type": "REELS", "posted_ist": x["slot"], "weekday": x["weekday"],
                      "caption": f"[MADE-UP REEL {x['film']}] old money reel", "permalink": f"https://example.invalid/reel/{x['film']}/",
                      "views": str(v), "reach": str(int(v * 0.84))})
            if "views" not in fields:  # a variant pull with a renamed column (R67) keeps its own names
                r["plays"] = r.pop("views")
            rows_.append({k: r.get(k, "") for k in fields})
        with open(p, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields)
            w.writeheader()
            w.writerows(rows_)


# ------------------------------------------------------------------ answer keys and the future
def remove_keys(target, moment, truth, events, case):
    for p in ("tests/cases", "tests/runs", "tests/fixtures/_build", "tests/STORIES.md", "tests/run_auto.py", "tests/run_desk.py",
              "tests/agent_sandbox.py", "tests/fixtures/README.md", "tests/expected.json", "tests/TRACE.md",
              "tests/results.csv", "tests/compute_expected.py", "tests/check_expected.py", "tests/build_trace.py",
              "tests/check_tests.py", "tests/fixtures/variants", "tests/fixtures/slots.csv", "tests/check_sandbox.py",
              "tests/harness", "tests/__pycache__", "tests/run_posting.py", "tests/check_sync.py", "tests/host_rehearsal.sh",
              "tests/fixtures/leak"):
        full = os.path.join(target, p)
        shutil.rmtree(full, ignore_errors=True) if os.path.isdir(full) else (os.path.exists(full) and os.remove(full))
    # any other test script too: the sandbox's tests/ holds only the made-up world (a new script would not be listed)
    for x in os.listdir(os.path.join(target, "tests")):
        if x.endswith((".py", ".sh")):
            os.remove(os.path.join(target, "tests", x))
    fx = os.path.join(target, "tests", "fixtures")
    for fn in ("reels_truth.csv", "shelf_truth.csv", "daily_truth.csv", "topic_lines.csv"):
        p = os.path.join(fx, fn)
        if os.path.exists(p):
            os.remove(p)
    readings = sorted(T(f[:10] + " 10:00") for f in os.listdir(os.path.join(fx, "readings")) if f.endswith(".csv"))
    # The moment's own next pull (08:00) and reading (10:00) are what the stand-ins serve when the agent runs the
    # job: the case runner holds them, so a fault can be laid on them (R57, R65, R67, R69) and the agent cannot
    # read them early.
    day = moment.date().isoformat()
    for sub, at in (("pulls", "08:00"), ("readings", "10:00")):
        for x in (day, day + ".csv"):
            p = os.path.join(fx, sub, x)
            if os.path.exists(p) and T(f"{day} {at}") >= moment:
                os.makedirs(os.path.join(case, sub), exist_ok=True)
                shutil.move(p, os.path.join(case, sub, x))
    chat_at = {e["detail"]: T(e["when"]) for e in events if e["event"] == "chat"}
    for sub in ("pulls", "readings", "graphs", "beats", "outside", "chat"):
        base = os.path.join(fx, sub)
        if not os.path.isdir(base):
            continue
        for x in os.listdir(base):
            p, stem = os.path.join(base, x), x.split(".")[0]
            gone = False
            if sub in ("pulls", "readings") and stem[:4].isdigit():
                gone = T(stem[:10] + (" 10:00" if sub == "readings" else " 08:00")) >= moment
            elif sub == "outside" and stem[:4].isdigit():
                gone = T(stem[:10] + " 08:30") >= moment  # the daily job reads the day's sources at 08:30
            elif sub == "chat":
                gone = chat_at.get(f"chat/{x}", T(stem[:10] + " 00:00")) > moment
            elif sub == "graphs":
                if x.endswith(".csv"):
                    gone = True  # the true points behind each picture are an answer key
                else:
                    t = truth.get(stem)
                    due = T(t["slot"]) + dt.timedelta(hours=168) if t and t.get("slot") else None
                    gone = not due or not any(due <= r < moment for r in readings)
            elif sub == "beats":
                gone = True  # each reel's beat map is in reels/scripts/<film>/, written at making
            if gone and sub in ("outside", "chat") and stem[:4].isdigit() and T(stem[:10] + " 00:00") <= moment:
                # the day's own page, not yet read at the moment: held for the case runner (case runs, 22 Dec)
                os.makedirs(os.path.join(case, sub), exist_ok=True)
                shutil.move(p, os.path.join(case, sub, x))
            elif gone:
                shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    ev = os.path.join(fx, "events.csv")
    # "environment" rows are stage directions for the harness (a pull fails, a reel is taken down, GitHub is down):
    # the system learns of them only through what it sees, never from this file (round 4 review).
    all_rows = list(csv.DictReader(open(ev, encoding="utf-8")))
    rows_ = [r for r in all_rows if T(r["when"]) < moment and r["who"] != "environment"]
    # What the founder does at or after the moment is the case runner's to feed in (round 6 review: R41's "YES T090"
    # at 20:05 was lost)
    later = [r for r in all_rows if T(r["when"]) >= moment and r["who"] == "founder"]
    with open(os.path.join(case, "founder_lines.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["when", "who", "event", "detail"])
        w.writeheader()
        w.writerows(later)
    with open(ev, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["when", "who", "event", "detail"])
        w.writeheader()
        w.writerows(rows_)
    # What the world's settings would tell of the future (round 5 review): the reels still to come, and the day the
    # graph readings are checked. Before that day, readings are simply unchecked.
    wp = os.path.join(fx, "start", "world.json")
    w = json.load(open(wp, encoding="utf-8"))
    w.get("rehearsal", {}).pop("reels", None)
    if moment <= T("2030-01-24 10:00") and "graph_reading_checked_from" in w:
        w["graph_reading_checked_from"] = ("not yet: no agent graph reading has been checked against a careful reading; "
                                           "until one is, every graph reading is unchecked and adds or moves no belief")
    json.dump(w, open(wp, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    # data/graph_checks.csv (REQ-41, `_tools/graph_check.py`): the comparisons of the agent's graph reading with a careful
    # reading that had been made by the moment. The main world has three matching ones on 24 Jan (made-up numbers);
    # a variant that never checks them (R77) has none.
    gc = os.path.join(target, "data", "graph_checks.csv")
    with open(gc, "w", encoding="utf-8", newline="") as f:
        f.write("date,film,beat,agent_pct,hand_pct,difference,matched\n")
        if w.get("graph_reading_checked_from") and moment > T("2030-01-24 10:00"):
            for film, a_, h_ in (("T009", 58, 57), ("T010", 61, 60), ("T011", 49, 51)):
                f.write(f"2030-01-24,{film},joke,{a_},{h_},{abs(a_ - h_)},yes\n")
    # The sandbox's own rules page for tests/: only what is left in it, and nothing about where cases are kept.
    open(os.path.join(target, "tests", "CONTEXT.md"), "w", encoding="utf-8").write(
        "# Tests (sandbox)\n\nLast updated: 23 Dec 2026 · what stands in for the outside sources and his chat (ag1) · 22 Dec 2026 · sandbox copy\n\nThe made-up world this sandbox runs on.\n\n"
        "## Pages\n\n| Page | Holds | Owner |\n|---|---|---|\n| `fixtures/` | The made-up world: pulls, readings, graphs, "
        "outside pages, chat, events and the start state | Script |\n\n## Read first\n\n`fixtures/start/world.json`.\n\n"
        "## Rules for this folder\n\n- Everything here is made up.\n"
        "- **The outside sources** (`topics/SOURCES.md`) are stood in for by `fixtures/outside/<date>.md`: what the "
        "daily run finds outside that day. A page with a table \"Each source this morning\" says which source could not "
        "be reached. **A day with no page means every source was read and nothing new was found.** Never go to the real "
        "internet from this folder (ag1, 23 Dec 2026: a test agent had no way to know this).\n"
        "- **His messages** are `fixtures/chat/<date>.md`; the world's events are `fixtures/events.csv`.\n")
    evdir = os.path.join(target, "data", "events")
    for p in (os.listdir(evdir) if os.path.isdir(evdir) else []):
        if p[:4].isdigit() and T(f"{p[:10]} {p[11:13]}:{p[13:15]}") >= moment:
            os.makedirs(os.path.join(case, "later"), exist_ok=True)
            shutil.move(os.path.join(evdir, p), os.path.join(case, "later", p))


if __name__ == "__main__":
    main()
