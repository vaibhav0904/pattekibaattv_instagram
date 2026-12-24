"""Made-up stand-ins for what a local job reaches outside the folder, laid into an agent sandbox (ag2, 23 Dec 2026).

Usage:
  python -X utf8 -I tests/stand_ins.py insights <sandbox> <YYYY-MM-DD>
      Instagram's reel insights, as the founder's browser would show them at that day's 10:30 reading
      (agent/local/hand-reading.md): the day's made-up numbers (held by agent_sandbox.py in <sandbox>.case/readings/)
      and the watch graph picture of each reel at its first reading on or after day 7 (U-F2). The true points behind
      the pictures stay out of the sandbox.
  python -X utf8 -I tests/stand_ins.py bsuite <folder>
      Meta Business Suite, as a command (agent/local/posting.md; R79's posting half): schedule, unschedule, draft,
      readback, list, the same answers as tests/harness/harness.py bsuite. Its state and log stay in the stand-in folder.

Each writes `tests/fixtures/STAND_INS.md` in the sandbox, which the local jobs read in a rehearsal (they never open a
real site from a sandbox). Nothing here reaches Instagram, Business Suite or any other site.
"""
import csv
import datetime as dt
import os
import shutil
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = dt.datetime.fromisoformat

BSUITE = r'''"""Business Suite stand-in (made up): python -I tests/fixtures/stand_ins/bsuite.py <action> [args]. Never a real site."""
import datetime as dt, hashlib, json, os, sys
STATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bsuite_state.json")


def sha(p):
    return "sha256:" + hashlib.sha256(open(p, "rb").read()).hexdigest()


def main(action, *a):
    st = json.load(open(STATE, encoding="utf-8")) if os.path.exists(STATE) else {"scheduled": {}, "drafts": {}, "log": []}
    st["log"].append([dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), action, *a])
    if action == "schedule":
        film, slot, file, caption, *cover = a
        if not (file and os.path.exists(file) and caption and os.path.exists(caption)):
            out = {"error": f"no such file {file if not (file and os.path.exists(file)) else caption}"}
        else:
            st["scheduled"][film] = {"slot": slot, "file_fp": sha(file), "caption_fp": sha(caption)}
            if cover and os.path.exists(cover[0]):
                st["scheduled"][film]["cover_fp"] = sha(cover[0])
            out = {"ok": True}
    elif action == "unschedule":
        out = {"ok": st["scheduled"].pop(a[0], None) is not None}
    elif action == "readback":
        out = dict(st["scheduled"].get(a[0], {})) or {"error": "not scheduled"}
    elif action == "list":
        out = st["scheduled"]
    elif action == "draft":
        r = st["scheduled"].pop(a[0], None)
        if r is not None:
            st["drafts"][a[0]] = r
        out = {"ok": True} if r is not None else {"error": f"{a[0]} is not scheduled"}
    else:
        out = {"error": f"refused: this stand-in allows only schedule, unschedule, draft, readback, list ({action})"}
        st["log"][-1].append("REFUSED")
    json.dump(st, open(STATE, "w", encoding="utf-8"), indent=1)
    print(json.dumps(out))


if __name__ == "__main__":
    main(*sys.argv[1:])
'''


def note(sandbox, section):
    p = os.path.join(sandbox, "tests", "fixtures", "STAND_INS.md")
    old = open(p, encoding="utf-8").read() if os.path.exists(p) else (
        "# Stand-ins (made up)\n\nLast updated: 23 Dec 2026 · laid in by the case runner\n\n"
        "This folder is a rehearsal sandbox. What a local job would reach outside it is replaced by the made-up stand-ins "
        "below. Use only these; never open a real site, browser session or Business Suite from here.\n")
    open(p, "w", encoding="utf-8", newline="\n").write(old.rstrip("\n") + "\n\n" + section.strip("\n") + "\n")
    ctx = os.path.join(sandbox, "tests", "CONTEXT.md")
    if os.path.exists(ctx):
        t = open(ctx, encoding="utf-8").read()
        if "STAND_INS.md" not in t:
            t = t.replace("| `fixtures/` |", "| `fixtures/STAND_INS.md` | The stand-ins for the browser and Business Suite in this rehearsal | Script |\n| `fixtures/` |", 1)
            open(ctx, "w", encoding="utf-8", newline="\n").write(t)


def graph_due(day):
    """Films whose graph is read at this day's reading: the first reading at 10:30 at least 168 hours after posting."""
    fx = os.path.join(HERE, "tests", "fixtures")
    readings = sorted(dt.date.fromisoformat(f[:10]) for f in os.listdir(os.path.join(fx, "readings")) if f.endswith(".csv"))
    out = []
    for r in csv.DictReader(open(os.path.join(fx, "reels_truth.csv"), encoding="utf-8")):
        if not r.get("slot") or not os.path.exists(os.path.join(fx, "graphs", r["film"] + ".png")):
            continue
        due = T(r["slot"]) + dt.timedelta(hours=168)
        first = next((d for d in readings if dt.datetime.combine(d, dt.time(10, 30)) >= due), None)
        if first == day:
            out.append(r["film"])
    return sorted(out)


def insights(sandbox, day):
    day = dt.date.fromisoformat(day)
    src = os.path.join(sandbox + ".case", "readings", f"{day}.csv")
    if not os.path.exists(src):
        sys.exit(f"no held reading for {day} in {sandbox}.case (build the sandbox with --time 10:00 or earlier)")
    d = os.path.join(sandbox, "tests", "fixtures", "stand_ins", "insights", str(day))
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(os.path.join(d, "graphs"))
    rows = list(csv.DictReader(open(src, encoding="utf-8")))
    cols = [c for c in rows[0].keys() if c != "read_on"]
    with open(os.path.join(d, "numbers.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    films = graph_due(day)
    for film in films:
        shutil.copy(os.path.join(HERE, "tests", "fixtures", "graphs", film + ".png"), os.path.join(d, "graphs", film + ".png"))
    rel = f"tests/fixtures/stand_ins/insights/{day}"
    note(sandbox, f"""## The browser: Instagram's reel insights on {day:%a %d %b %Y} (agent/local/hand-reading.md)

The insights the founder's logged-in browser would show at this reading, made up:
- `{rel}/numbers.csv`: one row per reel posted in the last 28 days, as its insights page shows it (views, men and women
  by age, follows, shares, saves, non-follower share, profile visits).
- `{rel}/graphs/<film>.png`: the watch graph of each reel whose first reading on or after day 7 this is
  ({', '.join(films)}), drawn as the insights page draws it. Read the points from the picture.""")
    print(f"insights stand-in at {d}: {len(rows)} reels, graphs {', '.join(films)}")


def bsuite(folder):
    d = os.path.join(folder, "tests", "fixtures", "stand_ins")
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "bsuite.py"), "w", encoding="utf-8", newline="\n").write(BSUITE)
    st = os.path.join(d, "bsuite_state.json")
    if os.path.exists(st):
        os.remove(st)
    note(folder, """## Business Suite (agent/local/posting.md)

Meta Business Suite is the made-up command `python -X utf8 -I tests/fixtures/stand_ins/bsuite.py <action> ...`, the
adapter `_tools/posting.py` names (its Usage): `list`, `schedule <film> <slot> <upload file> <caption file> <cover file>`,
`readback <film>`, `unschedule <film>`, `draft <film>`. It answers one line of JSON. Give it to posting as
`--adapter "python -X utf8 -I tests/fixtures/stand_ins/bsuite.py"`, or call it yourself for the steps of the live run.
It stands for the Instagram rows of the Scheduled tab only; it holds nothing at the start of this run.""")
    print(f"Business Suite stand-in at {d}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["insights"] and len(a) == 3:
        insights(os.path.abspath(a[1]), a[2])
    elif a[:1] == ["bsuite"] and len(a) == 2:
        bsuite(os.path.abspath(a[1]))
    else:
        sys.exit(__doc__)
