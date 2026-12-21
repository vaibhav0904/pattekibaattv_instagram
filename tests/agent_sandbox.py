"""Make a sandbox for an agent test, played up to one morning, with every answer key removed.

Usage: python -X utf8 -I tests/agent_sandbox.py <target> <YYYY-MM-DD>
  - plays every morning up to and including the date (pull, ledger fill, scoreboard), as the live system would;
  - adds the reels the making job would have put in the ledger: posted ones, and those planned for the rest of
    that week (status scheduled), at their planned slots (from shelf_truth.csv where a reel was later displaced);
  - writes the week's page in week/weeks/;
  - removes what the agent must not see: tests/cases, tests/runs, the truth files, the generator, and every
    fixture pull, reading, graph or outside page dated after the date.
Agent decisions (trending reels N…R, follow-ups F…) are never pre-added: the agent must make them.
"""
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

PY = [sys.executable, "-X", "utf8", "-I"]


def main():
    target, day = os.path.abspath(sys.argv[1]), dt.date.fromisoformat(sys.argv[2])
    subprocess.run(PY + [os.path.join(HERE, "_tools", "sandbox.py"), "make", target], check=True, stdout=subprocess.DEVNULL)
    truth = list(csv.DictReader(open(os.path.join(FIX, "reels_truth.csv"), encoding="utf-8")))
    shelf = {r["film"]: r for r in csv.DictReader(open(os.path.join(FIX, "shelf_truth.csv"), encoding="utf-8"))}
    monday = day - dt.timedelta(days=day.weekday())
    week_end = monday + dt.timedelta(days=7)
    # Reels that were planned in a slot and later moved: T018 was planned for Tue 15 Jan 18:00 (case R04)
    # and posted on 28 Jan; T022, T024 and T044 never posted and are known only from shelf_truth.csv.
    known = {t["film"] for t in truth}
    for f, sr in shelf.items():
        if f not in known:
            truth.append({"film": f, "kind": sr["kind"], "viewer": "salaried", "look": "madhubani",
                          "opening": "caught-mid-action", "test": "", "pair": "", "story": "yes", "joke": "yes",
                          "joke_style": "situational", "side_character": "no", "why_now": "no", "length_s": "34",
                          "topic_score": sr["topic_score"], "forecast_followers": "2", "slot": sr["planned_slot"]})
    moved = {"T018": "2030-01-15 18:00"}
    planned = []
    for t in truth:
        if t["film"].startswith(("H", "F", "N")):
            continue
        slot = moved.get(t["film"]) or (shelf[t["film"]]["planned_slot"] if t["film"] in shelf else t["slot"])
        planned.append((slot, t))
    d = dt.date(2029, 12, 25)
    added = set()
    while d <= day:
        led = L.Ledger(target)
        for slot, t in planned:
            if t["film"] not in added and dt.date.fromisoformat(slot[:10]) < d:
                led.rows.append(row(t, slot, "scheduled"))
                added.add(t["film"])
        led.save()
        subprocess.run(PY + [os.path.join(HERE, "_tools", "sandbox.py"), "day", target, d.isoformat()], check=True,
                       stdout=subprocess.DEVNULL)
        d += dt.timedelta(days=1)
    led = L.Ledger(target)
    for slot, t in planned:
        sd = dt.date.fromisoformat(slot[:10])
        if t["film"] not in added and sd < week_end:
            led.rows.append(row(t, slot, "scheduled"))
            added.add(t["film"])
    led.save()
    week = sorted([(s, t) for s, t in planned if monday <= dt.date.fromisoformat(s[:10]) < week_end])
    iso = monday.isocalendar()
    lines = [f"# Week {iso[0]}-W{iso[1]:02d}", "", f"Last updated: {monday:%d %b %Y} · planned by the Monday review", "",
             "| Slot | Film | Kind | Topic score | Test | Pair |", "|---|---|---|---|---|---|"]
    lines += [f"| {s} | {t['film']} | {t['kind']} | {t['topic_score']} | {t['test'] or 'none'} | {t['pair'] or 'none'} |" for s, t in week]
    open(os.path.join(target, "week", "weeks", f"{iso[0]}-W{iso[1]:02d}.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    # Remove the answer keys and the future.
    for p in ("tests/cases", "tests/runs", "tests/fixtures/_build", "tests/STORIES.md", "tests/run_auto.py",
              "tests/agent_sandbox.py", "tests/fixtures/README.md"):
        full = os.path.join(target, p)
        shutil.rmtree(full, ignore_errors=True) if os.path.isdir(full) else (os.path.exists(full) and os.remove(full))
    for fn in ("reels_truth.csv", "shelf_truth.csv", "daily_truth.csv"):
        p = os.path.join(target, "tests", "fixtures", fn)
        if os.path.exists(p):
            os.remove(p)
    for sub in ("pulls", "readings", "graphs", "beats", "outside", "chat"):
        base = os.path.join(target, "tests", "fixtures", sub)
        if not os.path.isdir(base):
            continue
        for x in os.listdir(base):
            stem = x.split(".")[0]
            cutoff = day + dt.timedelta(days=6) if sub in ("outside", "chat") else day  # inputs for the test week
            if stem[:4].isdigit() and dt.date.fromisoformat(stem[:10]) > cutoff:
                p = os.path.join(base, x)
                shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
            elif sub in ("graphs", "beats"):
                p = os.path.join(base, x)
                film = stem
                r = led.get(film)
                if not r or not r["release_at"] or dt.date.fromisoformat(r["release_at"][:10]) + dt.timedelta(days=7) > day:
                    os.remove(p)
    ev = os.path.join(target, "tests", "fixtures", "events.csv")
    rows = list(csv.DictReader(open(ev, encoding="utf-8")))
    with open(ev, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["when", "who", "event", "detail"])
        w.writeheader()
        w.writerows(r for r in rows if r["when"][:10] <= (day + dt.timedelta(days=6)).isoformat())
    print("agent sandbox at", target, "played to", day, "| week page", f"{iso[0]}-W{iso[1]:02d}", "| rows", len(led.rows))


def row(t, slot, status):
    return {**{c: "" for c in L.COLUMNS}, "film": t["film"], "title": "[made-up]", "status": status,
            "kind": t["kind"], "viewer": t["viewer"], "look": t["look"], "opening": t["opening"],
            "test": t["test"] or "none", "pair": t["pair"] or "none", "story": t["story"], "joke": t["joke"],
            "joke_style": t["joke_style"], "side_character": t["side_character"], "why_now": t["why_now"],
            "length_s": t["length_s"], "tags_source": "made", "release_at": slot,
            "slot": "noon" if slot.endswith("12:00") else "evening", "topic_score": t["topic_score"],
            "forecast_followers": t["forecast_followers"],
            "forecast_reason": "from the playbook belief its opening and kind match (made-up)"}


if __name__ == "__main__":
    main()
