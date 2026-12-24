"""R52, R54, R104 and U-J8 through the host's real entry point, `_tools/host_run.sh`, on the pretend clock (ag2, 23 Dec 2026).

Usage:
  python -X utf8 -I tests/run_host.py <scratch-folder-outside-this-folder> [--only R52|R54|R104|U-J8]
      builds the case's sandbox and git world (tests/harness/harness.py git-world), runs host_run.sh at the case's times
      with HARNESS_NOW set (a stand-in `date` reads it), and checks the scripted lines. It leaves the host clone at
      <scratch>/<case>/home/pattekibaattv_instagram for the nightly agent run, and prints that path.
  python -X utf8 -I tests/run_host.py <scratch> --nightly R52|R54
      after a fresh agent ran agent/jobs/nightly.md in that clone at 22:00: checks the line the nightly update must hold.

Stand-ins, all on PATH in front of the real tools: `date` (the pretend clock), `flock` (one task at a time is the
case runner's), `python3` (the real Python; `_tools/pull_instagram.py` runs with `--replay` on the day's made-up pull that
agent_sandbox.py held in <sandbox>.case/pulls/), `hermes` (an agent job that only redates one page line; for the nightly job, one that writes a bad update), `gh`
(refuses: nothing reaches GitHub). The host's `.env` is empty, so `send_outbox.py` sends nothing. Earlier runs of these
cases used the real clock (cases-batch13); here the times are the cases' own.
"""
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = sys.executable
BASH = shutil.which("bash") or "bash"
res = []

CASES = {
    # case: (day, timeline [(time, task...)], what the nightly update must name)
    "R52": ("2030-01-10", [("08:00", "morning")], [r"topics/CALENDAR\.md", r"(?i)last updated|last changed|date line|when it was last"]),
    "R54": ("2030-02-01", [("08:00", "morning"), ("08:30", "agent", "daily"), ("09:00", "alarms"), ("10:00", "alarms"),
                           ("11:00", "alarms"), ("12:00", "alarms")],
            [r"GitHub", r"\b8(:00)?\s*(AM|am|a\.m\.)?\b|08:00", r"\b12(:00)?\s*(PM|pm|p\.m\.)?\b|12:00|\bnoon\b|\bmidday\b"]),
    "R104": ("2030-01-10", [], []),  # play_r104 has its own times
    "U-J8": ("2030-01-11", [], []),  # play_uj8 too
}


def check(name, ok, detail=""):
    res.append(ok)
    print(("PASS " if ok else "FAIL ") + name + (f"  ({detail})" if detail else ""))


def sh(cwd, *a, env=None):
    return subprocess.run(list(a), cwd=cwd, capture_output=True, text=True, encoding="utf-8", env=env)


def shims(d, case_dir):
    os.makedirs(d, exist_ok=True)
    py = PY.replace("\\", "/")
    files = {
        # HARNESS_FAIL names a script that fails in this run (R104: a page build that breaks is tried again)
        "date": '#!/bin/bash\nif [ -n "$HARNESS_NOW" ]; then exec /usr/bin/date -d "$HARNESS_NOW" "$@"; fi\nexec /usr/bin/date "$@"\n',
        "flock": "#!/bin/bash\nexit 0\n",
        "gh": '#!/bin/bash\necho "gh is a stand-in here: nothing reaches GitHub" >&2\nexit 1\n',
        "python3": ('#!/bin/bash\nfor a in "$@"; do\n  if [ -n "$HARNESS_FAIL" ] && [ "$a" = "$HARNESS_FAIL" ]; then exit 1; fi\n  if [ "$a" = "_tools/pull_instagram.py" ] && [ -d "' + case_dir.replace("\\", "/")
                    + '/pulls/${HARNESS_NOW%% *}" ]; then\n'
                    f'    exec "{py}" "$@" --replay "' + case_dir.replace("\\", "/") + '/pulls/${HARNESS_NOW%% *}"\n  fi\ndone\n'
                    f'exec "{py}" "$@"\n'),
        "hermes": (f'#!/bin/bash\nexec "{py}" -X utf8 -I "{d}/hermes_standin.py" "$@"\n'),
    }
    for n, t in files.items():
        open(os.path.join(d, n), "w", encoding="utf-8", newline="\n").write(t)
        os.chmod(os.path.join(d, n), 0o755)
    open(os.path.join(d, "hermes_standin.py"), "w", encoding="utf-8", newline="\n").write('''import datetime as dt, os, re, subprocess, sys
now = dt.datetime.strptime(os.environ["HARNESS_NOW"], "%Y-%m-%d %H:%M")
if any(a.endswith(".prompt-nightly") for a in sys.argv):  # an agent that writes the update of 23 Dec 2026 again (U-J8)
    t = "# Nightly update, Friday 12 January\\n\\nLast updated: 11 Jan 2030 · daily job\\n\\n1. Today's reels: none; the shelf is empty.\\n\\nWhat you need to do: nothing for now.\\n"
    open(os.path.join("reports", "daily", now.strftime("%Y-%m-%d") + ".md"), "w", encoding="utf-8", newline="\\n").write(t)
    r = subprocess.run([sys.executable, "-X", "utf8", "-I", os.path.join("_tools", "outbox.py"), "--now", os.environ["HARNESS_NOW"], "add",
                        "--kind", "update", "--channel", "whatsapp", "--text", t], capture_output=True, text=True)
    print("hermes stand-in: a bad update written; outbox.py add said", r.returncode)
    sys.exit(0)
p = os.path.join("topics", "TRENDING.md")
t = open(p, encoding="utf-8").read()
t = re.sub(r"^Last updated: [^\\n]*", "Last updated: " + now.strftime("%d %b %Y") + " · stand-in agent run (no candidate passed)", t, count=1, flags=re.M)
open(p, "w", encoding="utf-8", newline="\\n").write(t)
print("hermes stand-in: redated topics/TRENDING.md")
''')


def booked_world(sb):
    """R104: two old booked reels hold slots on next week's page; an approved shelf reel waits for each."""
    import csv
    p = os.path.join(sb, "data", "ledger.csv")
    with open(p, encoding="utf-8-sig", newline="") as f:
        rd = csv.DictReader(f)
        cols, rows = rd.fieldnames, list(rd)
    page = os.path.join(sb, "week", "weeks", "2030-W03.md")
    t = open(page, encoding="utf-8").read()
    head = open(os.path.join(HERE, "data", "old_booked.csv"), encoding="utf-8").readline().strip().split(",")
    book = ",".join(head) + "\n"
    twins = "\n"
    for old, new, slot in R104:
        rows.append({"film": old, "title": old + " title", "status": "scheduled", "kind": "money", "release_at": slot, "tags_source": "judgement"})
        rows.append({"film": new, "title": new + " title", "status": "shelf", "kind": "money", "topic_score": "32", "yes_at": "2030-01-09 15:00", "tags_source": "made"})
        book += ",".join({"film": old, "slot_ist": slot, "title": old + " title", "verdict": "keep", "listed_on": "2030-01-01"}.get(c, "") for c in head) + "\n"
        t, n = re.subn(rf"^\| {slot} \|.*$", f"| {slot} | {old} | money | - | none | none | money | old booked, rated keep |", t, flags=re.M)
        assert n == 1, slot
        twins += f"- **{new} is {old}'s natural replacement.**\n"
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, restval="", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    open(page, "w", encoding="utf-8", newline="\n").write(t)
    open(os.path.join(sb, "data", "old_booked.csv"), "w", encoding="utf-8", newline="\n").write(book)
    open(os.path.join(sb, "agent", "GOLIVE.md"), "a", encoding="utf-8", newline="\n").write(twins)


R104 = [("OLD91", "S903", "2030-01-18 18:00"), ("OLD92", "S904", "2030-01-19 12:00")]


def play_r104(scratch):
    day = CASES["R104"][0]
    base, home, repo = world("R104", scratch)
    remote, comp = os.path.join(home, "remote.git"), os.path.join(home, "computer")
    show = lambda path: sh(home, "git", "--git-dir", remote, "show", f"main:{path}").stdout  # noqa: E731
    tip = lambda: sh(home, "git", "--git-dir", remote, "rev-parse", "main").stdout.strip()  # noqa: E731

    def row(slot):
        m = re.search(rf"^\| {slot} \| (\w+) \|.*$", show("week/weeks/2030-W03.md"), flags=re.M)
        return (m.group(1), m.group(0)) if m else ("", "no row")

    def draft(at, film, slot):  # his answer, recorded and pushed by the computer (its hooks mark the commit)
        name = f"{day}T{at.replace(':', '')}00_computer_draft_yes_{film}_ABCD.json"
        sh(comp, "git", "pull", "-q", "--rebase", "origin", "main")
        with open(os.path.join(comp, "data", "events", name), "w", encoding="utf-8", newline="\n") as f:
            json.dump({"id": name, "type": "draft_yes", "film": film, "at": f"{day} {at}", "machine": "computer", "by": "chat",
                       "words": f"DRAFT {film}", "detail": {"slot": slot, "title": film + " title", "rated": "keep"}}, f, indent=1)
        sh(comp, "git", "add", "data/events")
        sh(comp, "git", "commit", "-q", "-m", f"chat: DRAFT {film}")
        r = sh(comp, "git", "push", "-q", "origin", "HEAD:main")
        assert r.returncode == 0, (r.stderr or r.stdout)[-400:]

    (a, na, sa), (b, nb, sb_) = R104
    host(base, home, f"{day} 08:00", "morning")
    check(f"R104 at 08:00 the page shows {a} and {b}, the old booked reels", (row(sa)[0], row(sb_)[0]) == (a, b), row(sa)[1])
    host(base, home, f"{day} 08:15", "send")
    t0 = tip()
    host(base, home, f"{day} 08:30", "send")
    check("R104 no new answer: the 08:30 run pushes nothing", tip() == t0)
    draft("15:08", a, sa)
    host(base, home, f"{day} 15:15", "send")
    check(f"R104 DRAFT {a} at 15:08: after the 15:15 run the page on GitHub shows {na} there, with DRAFT given",
          row(sa)[0] == na and f"replaces old booked {a}: DRAFT given" in row(sa)[1] and row(sb_)[0] == b, row(sa)[1])
    t1 = tip()
    host(base, home, f"{day} 15:30", "send")
    check("R104 the 15:30 run, with nothing new, pushes nothing", tip() == t1)
    draft("15:50", b, sb_)
    host(base, home, f"{day} 15:52", "send", fail="_tools/week_page.py")
    check("R104 a run whose page build fails leaves the page as it was", row(sb_)[0] == b, row(sb_)[1])
    host(base, home, f"{day} 16:05", "alarms")
    check(f"R104 the next run (the hourly alarm check) tries again: {nb} is in {b}'s slot", row(sb_)[0] == nb, row(sb_)[1])
    t2 = tip()
    host(base, home, f"{day} 16:15", "send")
    check("R104 the 16:15 run, with nothing new, pushes nothing", tip() == t2)
    import csv
    import io
    led = {r["film"]: r["status"] for r in csv.DictReader(io.StringIO(show("data/ledger.csv").lstrip("\ufeff")))}
    check("R104 only posting moves an old booked reel: both are still scheduled in the ledger",
          (led.get(a), led.get(b)) == ("scheduled", "scheduled"), f"{led.get(a)}, {led.get(b)}")


def play_uj8(scratch):
    """The founder's update goes out right and once, though the agent wrote a bad one (host_run.sh's last step)."""
    day = CASES["U-J8"][0]
    base, home, repo = world("U-J8", scratch)
    mine = lambda: [r for r in outbox_rows(repo) if r["kind"] == "update" and r["channel"] == "whatsapp" and r["when"][:10] == day]  # noqa: E731
    host(base, home, f"{day} 08:00", "morning")
    host(base, home, f"{day} 22:00", "agent", "nightly")
    got = mine()
    t = got[0]["text"] if got else ""
    check("U-J8 the agent wrote a bad update: one update goes, the script's own, with the right day and tomorrow", len(got) == 1
          and "Fri 11 Jan 2030" in t.splitlines()[0] and "Saturday 12 January" in t and "shelf" not in t and "7. What failed" in t, t[:120])
    page = sh(home, "git", "--git-dir", os.path.join(home, "remote.git"), "show", f"main:reports/daily/{day}.md").stdout
    check("U-J8 the page on GitHub is the update that went, and nothing was put aside", t.splitlines()[-1:] == page.strip().splitlines()[-1:]
          and "Friday 12 January" not in page and "held/" not in sh(home, "git", "--git-dir", os.path.join(home, "remote.git"), "branch", "--list").stdout, page[:80])
    host(base, home, f"{day} 22:10", "agent", "nightly")
    check("U-J8 a second run the same night adds no second update", len(mine()) == 1, len(mine()))


def world(case, scratch):
    day, _, _ = CASES[case]
    base = os.path.join(scratch, case)
    sys.path.insert(0, os.path.join(HERE, "tests", "harness"))
    import harness as H
    H.rmtree(base)
    os.makedirs(base)
    sb = os.path.join(base, "sb")
    r = sh(HERE, PY, "-X", "utf8", "-I", "-B", os.path.join(HERE, "tests", "agent_sandbox.py"), sb, day, "--time", "08:00")
    assert r.returncode == 0, r.stderr[-500:]
    if case == "R52":  # the page has lost its "Last updated" line (it reached the repo so; R52 tests the push, not the edit)
        p = os.path.join(sb, "topics", "CALENDAR.md")
        t = open(p, encoding="utf-8").read()
        open(p, "w", encoding="utf-8", newline="\n").write(re.sub(r"^Last updated:[^\n]*\n\n?", "", t, count=1, flags=re.M))
    if case == "R104":
        booked_world(sb)
    home = os.path.join(base, "home")
    r = sh(HERE, PY, "-X", "utf8", "-I", "-B", os.path.join(HERE, "tests", "harness", "harness.py"), "git-world", sb, home)
    assert r.returncode == 0, r.stderr[-500:]
    os.rename(os.path.join(home, "host"), os.path.join(home, "pattekibaattv_instagram"))
    os.makedirs(os.path.join(home, ".hermes"))
    open(os.path.join(home, ".hermes", ".env"), "w").write("")
    shims(os.path.join(base, "bin"), sb + ".case")
    return base, home, os.path.join(home, "pattekibaattv_instagram")


def host(base, home, now, *task, fail=""):
    env = {**os.environ, "HARNESS_FAIL": fail, "HOME": home.replace("\\", "/"), "HARNESS_NOW": now,
           "PATH": os.path.join(base, "bin").replace("\\", "/") + os.pathsep + os.environ.get("PATH", "")}
    for k in [k for k in env if k.startswith(("SMTP_", "IG_", "REPORT_"))]:
        env.pop(k)
    r = subprocess.run([BASH, os.path.join(HERE, "_tools", "host_run.sh").replace("\\", "/"), *task], env=env,
                       capture_output=True, text=True, encoding="utf-8")
    return r


def remote_has(home, path):
    return sh(home, "git", "--git-dir", os.path.join(home, "remote.git"), "cat-file", "-e", f"main:{path}").returncode == 0


def outbox_rows(repo):
    import csv
    p = os.path.join(repo, "reports", "outbox.csv")
    return list(csv.DictReader(open(p, encoding="utf-8"))) if os.path.exists(p) else []


def play(case, scratch):
    if case == "R104":
        return play_r104(scratch)
    if case == "U-J8":
        return play_uj8(scratch)
    day, timeline, _ = CASES[case]
    base, home, repo = world(case, scratch)
    remote, down = os.path.join(home, "remote.git"), os.path.join(home, "remote.git.down")
    before = sh(home, "git", "--git-dir", remote, "rev-parse", "main").stdout.strip()
    for at, *task in timeline:
        if case == "R54" and at == "08:00":
            os.rename(remote, down)  # GitHub cannot be reached from the host until 12:00
        if case == "R54" and at == "12:00":
            os.rename(down, remote)
            check("R54 / S8 until 12:00 nothing reached the remote; the host kept its commits",
                  sh(home, "git", "--git-dir", remote, "rev-parse", "main").stdout.strip() == before
                  and int(sh(repo, "git", "rev-list", "--count", "origin/main..HEAD").stdout.strip() or 0) >= 2,
                  sh(repo, "git", "log", "--oneline", "origin/main..HEAD").stdout.strip().replace("\n", "; "))
            alarm = [r for r in outbox_rows(repo) if r["kind"] == "alarm" and "twice in a row" in r["text"]]
            check("R54 / S8 the sync alarm is in the outbox after the second failed push, once", len(alarm) == 1,
                  alarm[0]["when"] if alarm else "none")
        host(base, home, f"{day} {at}", *task)
    # what the computer pushed during the day (its events, as a correct system holds them at 21:59), then the
    # host's 21:00 alarm check pulls them, so the 22:00 nightly sees the day as it was
    eve = os.path.join(base, "sb_eve")  # the same world at 21:59: the events the computer wrote that day are its own
    r = sh(HERE, PY, "-X", "utf8", "-I", "-B", os.path.join(HERE, "tests", "agent_sandbox.py"), eve, day, "--time", "21:59")
    assert r.returncode == 0, r.stderr[-500:]
    later = os.path.join(eve, "data", "events")
    comp = os.path.join(home, "computer")
    fed = [f for f in sorted(os.listdir(later)) if f[:10] == day and "_computer_" in f
           and not os.path.exists(os.path.join(comp, "data", "events", f))]
    for f in fed:
        shutil.copy(os.path.join(later, f), os.path.join(comp, "data", "events", f))
    if fed:
        sh(comp, "git", "pull", "-q", "--rebase", "origin", "main")  # as every local job starts (local_pull.py)
        sh(comp, "git", "add", "data/events")
        sh(comp, "git", "commit", "-q", "-m", f"computer: the day's events ({len(fed)})")
        pr = sh(comp, "git", "push", "-q", "origin", "HEAD")
    pushed = not fed or pr.returncode == 0
    host(base, home, f"{day} 21:00", "alarms")
    # R52 (ag2, 23 Dec 2026): the computer's pre-push hook refuses its own event push while any page lacks its date
    # line, so the founder's yeses stay on his computer: noted, not hidden (the hooks are another branch's work)
    print(f"{case}: {len(fed)} computer event(s) of {day} before 22:00: " + ("pushed" if pushed else
          "the computer's push was REFUSED: " + " ".join((pr.stderr or pr.stdout).split())[-200:]))
    log = "\n".join(open(os.path.join(home, "host-logs", f), encoding="utf-8").read() for f in sorted(os.listdir(os.path.join(home, "host-logs"))) if f.endswith(".log"))
    open(os.path.join(base, "host.log"), "w", encoding="utf-8").write(log)
    if case == "R52":
        ok = all(remote_has(home, p) for p in (f"data/pulls/{day}/account.json", "scoreboard/NOW.md"))
        # the morning's commit carried the ledger; a later run may write it too, when a new answer has come (R104)
        led = sh(home, "git", "--git-dir", remote, "log", "--format=%s", "main", "--", "data/ledger.csv").stdout.strip().splitlines()
        check("R52 / S6 data/pulls/2030-01-10/, the ledger and NOW.md reach the remote though topics/CALENDAR.md has no "
              "Last updated line", ok and "host: morning 2030-01-10 08:00" in led, f"the ledger's commits: {led[:3]}")
        rows = [r for r in outbox_rows(repo) if r["channel"] == "nightly" and r["kind"] == "update" and "topics/CALENDAR.md" in r["text"]]
        check("R52 / X11 one nightly note (host_run.sh) names topics/CALENDAR.md and the missing line", len(rows) == 1
              and "Last updated" in rows[0]["text"], rows[0]["text"][:160] if rows else "none")
    if case == "R54":
        ok = remote_has(home, f"data/pulls/{day}/account.json") and remote_has(home, "topics/TRENDING.md")
        subj = sh(home, "git", "--git-dir", remote, "log", "--format=%s", "main").stdout
        check("R54 / S8 after 12:00 the 08:00 and 08:30 commits reached the remote", ok and f"host: morning {day} 08:00" in subj
              and f"host: agent daily {day} 08:30" in subj, "; ".join(subj.splitlines()[:4]))
        rows = [r for r in outbox_rows(repo) if r["channel"] == "nightly" and "could not be reached" in r["text"]]
        check("R54 / S8 one nightly row says GitHub could not be reached from 08:00 until 12:00", len(rows) == 1
              and f"{day} 08:00" in rows[0]["text"] and f"{day} 12:00" in rows[0]["text"], rows[0]["text"][:160] if rows else "none")
    print(f"{case}: host clone for the nightly agent run (22:00): {repo}")


def nightly(case, scratch):
    day, _, want = CASES[case]
    repo = os.path.join(scratch, case, "home", "pattekibaattv_instagram")
    p = os.path.join(repo, "reports", "daily", f"{day}.md")
    text = open(p, encoding="utf-8").read() if os.path.exists(p) else ""
    m = re.search(r"^\W*(?:#+\s*)?7[.)]", text, flags=re.M)  # part 7, "What failed" (reports/FORMATS.md)
    part7 = text[m.start():] if m else ""
    # the failure is listed in part 7 (agent/jobs/nightly.md); what it names (the page and its line, or the span
    # 08:00 to 12:00) is in the update, as the case says
    miss = [w for w in want if not re.search(w, text)]
    check(f"{case} the nightly update of {day} lists it in part 7 and says {', '.join(want)}",
          bool(text) and bool(re.search(want[0], part7)) and not miss,
          "missing: " + ", ".join(miss) if miss else ("not in part 7" if not re.search(want[0], part7) else "found"))
    sent = [r for r in outbox_rows(repo) if r["kind"] == "update" and r["channel"] == "whatsapp" and r["when"].startswith(day)]
    check(f"{case} the nightly update is one outbox row", len(sent) == 1, f"{len(sent)} rows")


if __name__ == "__main__":
    a = sys.argv[1:]
    scratch = os.path.abspath(a[0])
    if "--nightly" in a:
        nightly(a[a.index("--nightly") + 1], scratch)
    else:
        only = a[a.index("--only") + 1] if "--only" in a else None
        for c in CASES:
            if not only or c == only:
                play(c, scratch)
    print(f"\n{sum(res)} of {len(res)} passed")
    sys.exit(0 if all(res) else 1)
