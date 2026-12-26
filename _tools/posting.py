"""The posting job's checks and records (agent/local/posting.md): what may be scheduled in Business Suite, and what is written after.

Usage (on the founder's computer, from the folder root):
  python -I _tools/posting.py plan [--root <folder>] [--now "YYYY-MM-DD HH:MM"] [--adapter "<command>"]
  python -I _tools/posting.py run  --adapter "<command>" [--root <folder>] [--now "YYYY-MM-DD HH:MM"] [--no-pull] [--no-push]
  python -I _tools/posting.py record scheduled|drafted|unscheduled|failed --film F [--slot S] [--for F2] [--step X] [--why Y]
                                [--run-started "YYYY-MM-DD HH:MM"]
      the live run's records (agent/local/posting.md "The live run"): one event per step done in the browser, pushed.
      --run-started is when the watched run began (default: now). A run that started from 10:30 to before 18:00 may
      record its steps after 18:00 (founder, 23 Dec 2026: a run started in time may finish later); one that STARTS at
      18:00 or later is refused, and so is a start in the future or more than 8 hours back. Each event keeps the start
      (detail run_started; review 9, R9-06).

`plan` only reads: for each slot of the next 7 days on the week pages it says whether the reel may be scheduled, and if
not, why. `run` pulls, does the plan through the adapter, reads each schedule back, writes the events and pushes at once.

The adapter is whatever talks to Business Suite. It is called as `<command> <action> <args>` and prints one line of JSON:
  schedule <film> <slot> <upload file> <caption file> <cover file>   -> {"ok": true}
  unschedule <film>                                                  -> {"ok": true}
  readback <film>   -> {"slot": ..., "file_fp": ..., "caption_fp": ...}  (the fingerprints as in agent/SYNC.md section 4)
  list              -> {<film>: {"slot": ...}, ...}  every reel scheduled there, whoever scheduled it
  draft <film>      -> {"ok": true}   an OLD BOOKED reel (data/old_booked.csv) moved to Drafts: never deleted, never posted
In tests the adapter is the Business Suite stand-in (tests/harness/harness.py bsuite). On the founder's computer it is the
browser session that drives Business Suite and prints the same lines. Nothing here ever reaches Instagram itself.

What it refuses (writes no `scheduled` event, and says why):
  - any run that starts before 10:30 or from 18:00 (computer jobs, founder 22 Dec 2026; a run started in time may
    finish later, founder 23 Dec 2026);
  - a reel with no `yes` from desk.py for its current cut: the yes's three fingerprints must equal those of the upload
    file, caption and cover as they are now, and the reel's latest `made` event;
  - a yes given after its deadline (approval.md: noon reel 22:00 the evening before, evening reel 14:00 the same day,
    follow-up or trending reel 1 hour before);
  - a third reel on one day, counting every reel already scheduled there, whoever scheduled it (week/PLAN.md "Never a third").
After scheduling it reads the schedule back (slot, file, caption). A mismatch: unschedule, try once more; still wrong:
unschedule and write a `failed` event naming the expected and the found. A reel scheduled whose yes was cancelled (no, change,
void) or whose slot the week page moved is unscheduled in the same run, with an `unscheduled` event. It only ever unschedules
reels it has a `scheduled` event for.

The old system's booked reels (data/old_booked.csv, 23 Dec 2026) hold their slots: they count toward the two a day, and a
slot one of them holds takes a new reel only after the founder's DRAFT <film> at the desk (a `draft_yes` event). Then, in
the same run and only because the new reel is about to be scheduled there, the booked reel is moved to Drafts (adapter
`draft`) and an `unscheduled` event with detail to=drafts is written; then the new reel is scheduled. A DRAFT with no
replacement ready moves nothing (founder, 23 Dec 2026: replacements are built first). It never deletes a booked reel.
"""
import argparse
import datetime as dt
import json
import os
import shlex
import subprocess
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import desk as D  # noqa: E402
import events as E  # noqa: E402
import ledger as L  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
FIRST, LAST = dt.time(10, 30), dt.time(18, 0)
RUN_LONGEST = dt.timedelta(hours=8)  # as the local runner's lock: a run older than this is not this run


def hours_ok(now):
    return FIRST <= now.time() < LAST


def run_start_problem(now, started):
    """None if a step recorded at `now` belongs to a run that started in hours; else why not (R9-06)."""
    if not hours_ok(started):
        return (f"posting does not run: this run started at {started:%H:%M}; computer jobs start only 10:30 to 18:00 "
                f"(a run started in time may finish later); nothing written")
    if started > now or now - started > RUN_LONGEST:
        return f"the run's start {started:%Y-%m-%d %H:%M} is not before now or is over 8 hours back; nothing written"
    return None


def scheduled_now(events, film):
    """The `scheduled` event for a film that no later `unscheduled` event has undone (or None)."""
    cur = None
    for e in events:
        if e.get("film") != film:
            continue
        if e["type"] == "scheduled":
            cur = e
        elif e["type"] == "unscheduled":
            cur = None
    return cur


def yes_due(row, slot, draft_at=None):
    """The deadline for his yes: the desk's, but 1 hour before a slot he freed with a DRAFT on its own day (founder,
    25 Dec 2026: S196 at 12:00 the same day)."""
    if draft_at and draft_at[:10] == f"{slot:%Y-%m-%d}":
        return slot - dt.timedelta(hours=1)
    return D.deadline(row, slot)


def week_page_of(root, slot):
    """True if the week page that would hold this slot ("YYYY-MM-DD HH:MM") exists."""
    y, w, _ = L.parse_time(slot).isocalendar()
    return os.path.exists(os.path.join(root, "week", "weeks", f"{y}-W{w:02d}.md"))


def make_plan(root, now, listed=None):
    """What posting would do. {"schedule": [...], "unschedule": [...], "refused": [(film, why)], "keep": [...]}."""
    led = L.Ledger(root)
    st = E.state(root, {r["film"] for r in led.rows})
    slots = {f: L.parse_time(s) for f, s in D.week_slots(root).items()}
    plan = {"schedule": [], "unschedule": [], "refused": [], "keep": []}
    gone = E.drafted(st["events"])  # old booked reels already moved to Drafts
    dyes = E.draft_yes(st["events"])
    booked = {b["slot"]: b for b in E.old_booked(root) if b["film"] not in gone}
    day_load = {}  # date -> films scheduled that day (ours that stay, the adapter's list, the old booked reels, this run's)
    for f, sl in (listed or {}).items():
        if f not in gone:
            day_load.setdefault(str(sl.get("slot", ""))[:10], set()).add(f)
    for sl, b in booked.items():
        day_load.setdefault(sl[:10], set()).add(b["film"])
    for f in st["films"]:
        cur = scheduled_now(st["events"], f)
        if cur:
            day_load.setdefault(((cur.get("detail") or {}).get("slot") or "")[:10], set()).add(f)
    for r in led.rows:  # reels already on the day's slots, posted or waiting, whoever scheduled them
        if r.get("release_at") and r["film"] not in gone and r.get("status") not in ("dropped", "shelf", "refused", "making", ""):
            day_load.setdefault(r["release_at"][:10], set()).add(r["film"])
    horizon = now + dt.timedelta(days=7)
    want_of = lambda f: (slots[f].strftime("%Y-%m-%d %H:%M") if slots.get(f) and now <= slots[f] <= horizon else None)  # noqa: E731
    order = sorted(st["films"], key=lambda x: (slots.get(x) or dt.datetime.max, x))
    todo = []  # first what is booked already, so a reel taken off a day frees its place for the one that replaces it
    for f in order:  # (review 21: a bumped reel comes last in this order, so its replacement was refused as "a third reel")
        s = st["films"][f]
        cur = scheduled_now(st["events"], f)
        have = (cur.get("detail") or {}).get("slot") if cur else None
        want = want_of(f)
        if cur and have and L.parse_time(have) <= now:
            continue  # its booked time has passed: it has posted, so there is nothing to unschedule (review 21: every reel
            # posted this way was then listed "unschedule", which would have moved a live reel to Drafts)
        if cur and s["yes"] and have and slots.get(f) in (None, L.parse_time(have)) \
                and (L.parse_time(have) > horizon or not week_page_of(root, have)):
            plan["keep"].append(f)  # booked further ahead than this plan looks, or for a week with no page yet: no page
            continue  # moved it (25 Dec 2026: S199 and S212 to S216, booked 8 to 13 days ahead, were listed "unschedule")
        if cur and (not s["yes"] or have != want):
            why = "its yes was cancelled (no, change or void)" if not s["yes"] else "the week page moved its slot"
            plan["unschedule"].append({"film": f, "why": why, "slot": have})
            day_load.get(have[:10], set()).discard(f)
            cur = None
        if cur:
            plan["keep"].append(f)
            continue
        todo.append(f)
    for f in todo:
        s, slot, want = st["films"][f], slots.get(f), want_of(f)
        if not want or not s["made"]:
            continue
        if not s["yes"]:
            if st["films"][f]["status_event"] is None or st["films"][f]["status_event"]["type"] != "no":
                old = any(e["type"] == "yes" and e.get("film") == f for e in st["events"])
                plan["refused"].append((f, "the yes is for another cut: the reel was made again after it, so its fingerprints do not match; it needs a new yes"
                                        if old else "no yes from the desk for this cut"))
            continue
        files = E.reel_fps(root, f)
        if not files or not E.same_cut(s["yes"], files) or not E.same_cut(s["made"], files):
            plan["refused"].append((f, "the yes is for another cut: its fingerprints do not match the upload file, caption and cover as they are now"))
            continue
        if E.founder_origin(s["yes"]):
            plan["refused"].append((f, "the yes did not come from the desk or his chat on the computer (events.founder_origin)"))
            continue
        row = led.get(f) or {"film": f, "kind": "", "why_now": "", "test": ""}
        occ = booked.get(want)
        due = yes_due(row, slot, (dyes.get(occ["film"]) or {}).get("at") if occ else None)
        if L.parse_time(s["yes"]["at"]) > due:
            plan["refused"].append((f, f"its yes came at {s['yes']['at']}, after its deadline {due:%Y-%m-%d %H:%M}; the swap rule decides the slot (week/SWAP.md)"))
            continue
        replaces = None
        if occ and occ["film"] != f:
            if occ["film"] not in dyes:
                plan["refused"].append((f, f"its slot {want} is held by the old booked reel {occ['film']} (\"{occ['title']}\", rated "
                                        f"{occ['verdict']}); it goes to Drafts only after DRAFT {occ['film']} at the desk (week/SWAP.md)"))
                continue
            replaces = occ["film"]
        day = want[:10]
        if len(day_load.get(day, set()) - {f, replaces}) >= 2:
            plan["refused"].append((f, f"a third reel on {day} ({', '.join(sorted(day_load[day]))} already there); it waits (week/PLAN.md)"))
            continue
        day_load.setdefault(day, set()).discard(replaces)
        day_load[day].add(f)
        pth = E.reel_files(root, f)
        plan["schedule"].append({"film": f, "slot": want, "upload": pth["cut"], "caption": pth["caption"], "cover": pth["cover"], "fps": files,
                                 "replaces": replaces, "draft_yes": dyes[replaces]["id"] if replaces else None})
    return plan, st


class Adapter:
    def __init__(self, command):
        self.cmd = shlex.split(command)

    def call(self, action, *args):
        r = subprocess.run(self.cmd + [action, *map(str, args)], capture_output=True, text=True, encoding="utf-8")
        try:
            return json.loads(r.stdout.strip().splitlines()[-1])
        except (ValueError, IndexError):
            return {"error": (r.stderr or r.stdout or "no answer").strip()[:200]}


def readback_matches(rb, item):
    return (rb.get("slot") == item["slot"] and rb.get("file_fp") == item["fps"]["cut_fp"]
            and rb.get("caption_fp") == item["fps"]["caption_fp"])


def describe(rb):
    if "error" in rb:
        return rb["error"]
    return f"slot {rb.get('slot')}, file {str(rb.get('file_fp'))[:19]}, caption {str(rb.get('caption_fp'))[:19]}"


def run(root, now, adapter, pull=True, push=True):
    out = []
    if not hours_ok(now):
        return [f"posting does not run at {now:%H:%M}: computer jobs run only 10:30 to 18:00 (founder, 22 Dec 2026); nothing written"], []
    if pull and D.git(root, "rev-parse", "--is-inside-work-tree").returncode == 0:
        p = D.git(root, "pull", "-q", "--rebase", "origin", "HEAD")
        if p.returncode != 0:
            return ["the pull failed, so nothing is scheduled from old files: " + p.stderr.strip()[:160]], []
    listed = adapter.call("list")
    if "error" in listed:
        return ["Business Suite did not answer (" + listed["error"] + "); nothing scheduled"], []
    plan, st = make_plan(root, now, listed)
    names = []
    stuck = {}  # day -> the reel that could not be taken off it: nothing new goes on that day in this run (review 21)
    for u in plan["unschedule"]:
        r = adapter.call("unschedule", u["film"])
        if r.get("ok"):
            names.append(E.write(root, now, "computer", "unscheduled", u["film"], "posting", detail={"slot": u["slot"], "why": u["why"]}))
            out.append(f"unscheduled {u['film']}: {u['why']}")
        else:
            names.append(E.write(root, now, "computer", "failed", u["film"], "posting",
                                 detail={"step": "unschedule", "error": r.get("error", "Business Suite would not unschedule it")}))
            out.append(f"{u['film']}: could not unschedule it ({r})")
            stuck[u["slot"][:10]] = u["film"]
    for f, why in plan["refused"]:
        out.append(f"not scheduled {f}: {why}")
    for it in plan["schedule"]:
        f = it["film"]
        if it["slot"][:10] in stuck:
            out.append(f"not scheduled {f}: {stuck[it['slot'][:10]]} could not be unscheduled from {it['slot'][:10]}, so that day has no free place yet")
            continue
        if it.get("replaces"):  # the old booked reel goes to Drafts first, only now that its replacement is ready
            b = it["replaces"]
            r = adapter.call("draft", b)
            if not r.get("ok"):
                names.append(E.write(root, now, "computer", "failed", b, "posting",
                                     detail={"step": "move to Drafts", "slot": it["slot"], "for": f,
                                             "error": r.get("error", "Business Suite would not move it to Drafts")}))
                out.append(f"not scheduled {f}: the old booked reel {b} could not be moved to Drafts ({r}); it keeps its slot")
                continue
            names.append(E.write(root, now, "computer", "unscheduled", b, "posting",
                                 detail={"to": "drafts", "slot": it["slot"], "for": f, "draft_yes": it["draft_yes"],
                                         "why": "old booked reel replaced, with the founder's DRAFT at the desk"}))
            out.append(f"moved the old booked reel {b} to Drafts (its slot {it['slot']} goes to {f})")
        found = None
        for attempt in (1, 2):
            r = adapter.call("schedule", f, it["slot"], it["upload"], it["caption"], it["cover"])
            if "error" in r:
                found = r
                break
            found = adapter.call("readback", f)
            if readback_matches(found, it):
                break
            adapter.call("unschedule", f)
            out.append(f"{f}: read-back did not match on try {attempt} ({describe(found)}); unscheduled" + ("; trying once more" if attempt == 1 else ""))
        else:
            found = found
        if found is not None and "error" not in found and readback_matches(found, it):
            names.append(E.write(root, now, "computer", "scheduled", f, "posting", **it["fps"],
                                 detail={"slot": it["slot"], **({"replaces": it["replaces"]} if it.get("replaces") else {})}))
            out.append(f"scheduled {f} at {it['slot']}, read back and matched")
        else:
            expected = f"slot {it['slot']}, file {it['fps']['cut_fp'][:19]}, caption {it['fps']['caption_fp'][:19]}"
            names.append(E.write(root, now, "computer", "failed", f, "posting",
                                 detail={"step": "Business Suite read-back", "expected": expected, "found": describe(found or {}),
                                         "tried": 2, "error": "the read-back did not match after two tries; unscheduled"}))
            out.append(f"FAILED {f}: expected {expected}; found {describe(found or {})}")
    if names and push:
        out.append(D.push(root, names, f"posting: {len(names)} event(s)", now))
    return out, names


def record(root, now, kind, film, slot=None, for_=None, step=None, why=None, started=None):
    """One event for a step the live browser run did (agent/local/posting.md). Returns (event name or None, line).
    `started`: when the run began (default now); each event's detail keeps it as run_started."""
    st = E.state(root, {r["film"] for r in L.Ledger(root).rows})
    run_at = (started or now).strftime("%Y-%m-%d %H:%M")
    if kind == "scheduled":
        s = st["films"].get(film) or {}
        files = E.reel_fps(root, film)
        if not (s.get("yes") and not E.founder_origin(s["yes"]) and E.same_cut(s["yes"], files)):
            return None, f"refused: {film} has no yes from the desk or his chat for the files as they are now; record failed instead"
        return (E.write(root, now, "computer", "scheduled", film, "posting", **files, detail={"slot": slot, "run_started": run_at}),
                f"scheduled {film} at {slot}")
    if kind == "drafted":
        b = next((x for x in E.old_booked(root) if x["film"] == film), None)
        dy = E.draft_yes(st["events"]).get(film)
        if not b or not dy:
            return None, f"refused: {film} is not an old booked reel with a DRAFT from the desk"
        return (E.write(root, now, "computer", "unscheduled", film, "posting",
                        detail={"to": "drafts", "slot": slot or b["slot"], "for": for_, "draft_yes": dy["id"],
                                "why": "old booked reel replaced, with the founder's DRAFT at the desk", "run_started": run_at}),
                f"{film} moved to Drafts")
    if kind == "unscheduled":
        if not scheduled_now(st["events"], film):
            return None, f"refused: this system has no scheduled event for {film}"
        return (E.write(root, now, "computer", "unscheduled", film, "posting", detail={"slot": slot, "why": why, "run_started": run_at}),
                f"unscheduled {film}")
    return (E.write(root, now, "computer", "failed", film, "posting",
                    detail={"step": step or "Business Suite", "slot": slot, "error": why, "run_started": run_at}),
            f"failed {film}: {why}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["plan", "run", "record"])
    ap.add_argument("what", nargs="?", choices=["scheduled", "drafted", "unscheduled", "failed"])
    ap.add_argument("--film")
    ap.add_argument("--slot")
    ap.add_argument("--for", dest="for_")
    ap.add_argument("--step")
    ap.add_argument("--why")
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--now")
    ap.add_argument("--run-started")
    ap.add_argument("--adapter")
    ap.add_argument("--no-pull", action="store_true")
    ap.add_argument("--no-push", action="store_true")
    a = ap.parse_args()
    now = (dt.datetime.strptime(a.now, "%Y-%m-%d %H:%M") if a.now else
           dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30))).replace(tzinfo=None, second=0, microsecond=0))
    adapter = Adapter(a.adapter) if a.adapter else None
    if a.cmd == "record":
        if not a.what or not a.film:
            sys.exit("record needs what (scheduled, drafted, unscheduled, failed) and --film")
        started = dt.datetime.strptime(a.run_started, "%Y-%m-%d %H:%M") if a.run_started else now
        why = run_start_problem(now, started)
        if why:
            sys.exit(why)
        name, line = record(a.root, now, a.what, a.film, a.slot, a.for_, a.step, a.why, started)
        print(line)
        if not name:
            sys.exit(1)
        if not a.no_push:
            print(D.push(a.root, [name], f"posting: {line}", now))
        return
    if a.cmd == "plan":
        listed = adapter.call("list") if adapter else None
        plan, _ = make_plan(a.root, now, listed)
        print(json.dumps({k: ([{x: y for x, y in i.items() if x not in ("fps", "draft_yes")} for i in v] if k == "schedule" else v) for k, v in plan.items()},
                         indent=1, ensure_ascii=False, default=str))
        return
    if not adapter:
        sys.exit("run needs --adapter")
    lines, _ = run(a.root, now, adapter, pull=not a.no_pull, push=not a.no_push)
    print("\n".join(lines) if lines else "posting: nothing to do")


if __name__ == "__main__":
    main()
