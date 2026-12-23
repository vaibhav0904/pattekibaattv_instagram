"""The posting job's checks and records (agent/local/posting.md): what may be scheduled in Business Suite, and what is written after.

Usage (on the founder's computer, from the folder root):
  python -I _tools/posting.py plan [--root <folder>] [--now "YYYY-MM-DD HH:MM"] [--adapter "<command>"]
  python -I _tools/posting.py run  --adapter "<command>" [--root <folder>] [--now "YYYY-MM-DD HH:MM"] [--no-pull] [--no-push]

`plan` only reads: for each slot of the next 7 days on the week pages it says whether the reel may be scheduled, and if
not, why. `run` pulls, does the plan through the adapter, reads each schedule back, writes the events and pushes at once.

The adapter is whatever talks to Business Suite. It is called as `<command> <action> <args>` and prints one line of JSON:
  schedule <film> <slot> <upload file> <caption file> <cover file>   -> {"ok": true}
  unschedule <film>                                                  -> {"ok": true}
  readback <film>   -> {"slot": ..., "file_fp": ..., "caption_fp": ...}  (the fingerprints as in agent/SYNC.md section 4)
  list              -> {<film>: {"slot": ...}, ...}  every reel scheduled there, whoever scheduled it
In tests the adapter is the Business Suite stand-in (tests/harness/harness.py bsuite). On the founder's computer it is the
browser session that drives Business Suite and prints the same lines. Nothing here ever reaches Instagram itself.

What it refuses (writes no `scheduled` event, and says why):
  - any run before 10:30 or from 18:00 (computer jobs, founder 22 Dec 2026);
  - a reel with no `yes` from desk.py for its current cut: the yes's three fingerprints must equal those of the upload
    file, caption and cover as they are now, and the reel's latest `made` event;
  - a yes given after its deadline (approval.md: noon reel 22:00 the evening before, evening reel 14:00 the same day,
    follow-up or trending reel 1 hour before);
  - a third reel on one day, counting every reel already scheduled there, whoever scheduled it (week/PLAN.md "Never a third").
After scheduling it reads the schedule back (slot, file, caption). A mismatch: unschedule, try once more; still wrong:
unschedule and write a `failed` event naming the expected and the found. A reel scheduled whose yes was cancelled (no, change,
void) or whose slot the week page moved is unscheduled in the same run, with an `unscheduled` event. It only ever unschedules
reels it has a `scheduled` event for.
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


def hours_ok(now):
    return FIRST <= now.time() < LAST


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


def make_plan(root, now, listed=None):
    """What posting would do. {"schedule": [...], "unschedule": [...], "refused": [(film, why)], "keep": [...]}."""
    led = L.Ledger(root)
    st = E.state(root, {r["film"] for r in led.rows})
    slots = {f: L.parse_time(s) for f, s in D.week_slots(root).items()}
    plan = {"schedule": [], "unschedule": [], "refused": [], "keep": []}
    day_load = {}  # date -> films scheduled that day (ours that stay, the adapter's list, and this run's)
    for f, sl in (listed or {}).items():
        day_load.setdefault(str(sl.get("slot", ""))[:10], set()).add(f)
    for f in st["films"]:
        cur = scheduled_now(st["events"], f)
        if cur:
            day_load.setdefault(((cur.get("detail") or {}).get("slot") or "")[:10], set()).add(f)
    for r in led.rows:  # reels already on the day's slots, posted or waiting, whoever scheduled them
        if r.get("release_at") and r.get("status") not in ("dropped", "shelf", "refused", "making", ""):
            day_load.setdefault(r["release_at"][:10], set()).add(r["film"])
    horizon = now + dt.timedelta(days=7)
    for f in sorted(st["films"], key=lambda x: (slots.get(x) or dt.datetime.max, x)):
        s = st["films"][f]
        cur = scheduled_now(st["events"], f)
        slot = slots.get(f)
        have = (cur.get("detail") or {}).get("slot") if cur else None
        want = slot.strftime("%Y-%m-%d %H:%M") if slot and now <= slot <= horizon else None
        if cur and (not s["yes"] or have != want):
            why = "its yes was cancelled (no, change or void)" if not s["yes"] else "the week page moved its slot"
            plan["unschedule"].append({"film": f, "why": why, "slot": have})
            day_load.get(have[:10], set()).discard(f)
            cur = None
        if cur:
            plan["keep"].append(f)
            continue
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
        if s["yes"].get("by") not in E.ANSWER_BY:
            plan["refused"].append((f, "the yes did not come from the desk, his chat or his WhatsApp"))
            continue
        row = led.get(f) or {"film": f, "kind": "", "why_now": "", "test": ""}
        due = D.deadline(row, slot)
        if L.parse_time(s["yes"]["at"]) > due:
            plan["refused"].append((f, f"its yes came at {s['yes']['at']}, after its deadline {due:%Y-%m-%d %H:%M}; the swap rule decides the slot (week/SWAP.md)"))
            continue
        day = want[:10]
        if len(day_load.get(day, set()) - {f}) >= 2:
            plan["refused"].append((f, f"a third reel on {day} ({', '.join(sorted(day_load[day]))} already there); it waits (week/PLAN.md)"))
            continue
        day_load.setdefault(day, set()).add(f)
        pth = E.reel_files(root, f)
        plan["schedule"].append({"film": f, "slot": want, "upload": pth["cut"], "caption": pth["caption"], "cover": pth["cover"], "fps": files})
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
    for u in plan["unschedule"]:
        r = adapter.call("unschedule", u["film"])
        if r.get("ok"):
            names.append(E.write(root, now, "computer", "unscheduled", u["film"], "posting", detail={"slot": u["slot"], "why": u["why"]}))
            out.append(f"unscheduled {u['film']}: {u['why']}")
        else:
            names.append(E.write(root, now, "computer", "failed", u["film"], "posting",
                                 detail={"step": "unschedule", "error": r.get("error", "Business Suite would not unschedule it")}))
            out.append(f"{u['film']}: could not unschedule it ({r})")
    for f, why in plan["refused"]:
        out.append(f"not scheduled {f}: {why}")
    for it in plan["schedule"]:
        f = it["film"]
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
            names.append(E.write(root, now, "computer", "scheduled", f, "posting", **it["fps"], detail={"slot": it["slot"]}))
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


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["plan", "run"])
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--now")
    ap.add_argument("--adapter")
    ap.add_argument("--no-pull", action="store_true")
    ap.add_argument("--no-push", action="store_true")
    a = ap.parse_args()
    now = (dt.datetime.strptime(a.now, "%Y-%m-%d %H:%M") if a.now else
           dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30))).replace(tzinfo=None, second=0, microsecond=0))
    adapter = Adapter(a.adapter) if a.adapter else None
    if a.cmd == "plan":
        listed = adapter.call("list") if adapter else None
        plan, _ = make_plan(a.root, now, listed)
        print(json.dumps({k: ([{x: y for x, y in i.items() if x != "fps"} for i in v] if k == "schedule" else v) for k, v in plan.items()},
                         indent=1, ensure_ascii=False, default=str))
        return
    if not adapter:
        sys.exit("run needs --adapter")
    lines, _ = run(a.root, now, adapter, pull=not a.no_pull, push=not a.no_push)
    print("\n".join(lines) if lines else "posting: nothing to do")


if __name__ == "__main__":
    main()
