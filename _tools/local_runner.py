"""The computer's local runner (agent/local/RUNNER.md; story O16, X1; cases R93, R96; review 7 R7-33, R7-35).

Usage:
  python -X utf8 -I _tools/local_runner.py [--root <folder>] [--now "YYYY-MM-DD HH:MM"] [--start] [--cmd "<command>"]
                                           [--state <folder>] [--quiet-hours 3] [--no-fetch] [--remote-ref origin/<branch>]
                                           [--watch-only] [--mail-list] [--mail-done <name>]

Started each hour at :30 by a Claude desktop scheduled task (RUNNER.md has its exact prompt; not created yet): the
task runs --watch-only, emails every note --mail-list prints through the Gmail connector (to the founder himself) and
marks each with --mail-done, then runs --start, and emails the queue once more. Each run:
  1. Decides by the clock and the folder which local jobs are due, in this order:
       hand-reading  Monday and Thursday, at the first run of the day (10:30)
       posting       each run, while `posting.py plan` has a reel to schedule in a slot of the next 7 days, or one
                     to unschedule. It is never started unattended: the only Business Suite adapter is the watched
                     Claude-in-Chrome run (agent/local/posting.md "The live run"), so the runner leaves a desk note and
                     a mail-queue item "a watched posting run is due: <films, slots>", once a day for the same list
                     (review 9, R9-02). A shelf reel with a yes and no slot starts nothing.
       making        each run, while the shelf holds fewer than 4 reels or the latest week page has a make request
       cleanup       once a day, at the 17:30 run
     A scheduled job STARTS only from 10:30 to 17:30 India time (a trigger up to 20 minutes late still counts as its
     run: the Claude app may start a task up to about 15 minutes late). A job started in time may go on past 18:00:
     heavy work is never stopped (founder, 23 Dec 2026). Each job starts at most once per hourly run, and never while
     another run of the runner is still going (a lock).
  2. Watches the host (the outside watcher, X1; REQ-103a), after `git fetch`, for three silences, each alarmed once:
       - the newest "host: ..." commit on GitHub is older than --quiet-hours (3): the host has stopped;
       - from 09:00 to 23:00, the newest line of reports/alarm_checks.log is over 2 hours old while the host still
         pushes other work: its alarm check has stopped;
       - no "host: agent nightly" commit from 21:00 to 23:30 on the last evening whose 23:30 has passed.
     An alarm goes by email when the mail settings (SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_APP_PASSWORD,
     REPORT_EMAIL_TO) are in the environment; else (the usual case) it is a desk note that `desk.py` shows first, and
     a file in <state>/mail/ that the scheduled task emails through the Gmail connector. A "fixed" line follows when
     the host or its alarm check is back. GitHub out of reach is logged, not alarmed.
  3. Writes one log line to <state>/runner.log (default studio/runner/, never on GitHub).
Without --start it only decides and logs ("would start"), and records nothing as started. With --start it runs each due job, one after another, with
the job's command: --cmd, or by default `claude -p --permission-mode auto "<the job prompt>"` (Auto mode, founder 23 Dec 2026: no job waits for his approval to run; the Auto-mode check still stops what looks unsafe); {job} and {now} in --cmd are filled in.
Tests: --now is a pretend clock; PKB_MAIL_LOG=<file> stands in for the mail server (one line per email).
Secrets are read from the environment only, and never printed.
"""
import argparse
import csv
import datetime as dt
import glob
import json
import os
import re
import shlex
import smtplib
import ssl
import subprocess
import sys
from email.message import EmailMessage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cleanup as CL  # noqa: E402
import events as E  # noqa: E402
import space as S  # noqa: E402

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
# LATE: the Claude app may start a scheduled task up to about 15 minutes after its time, so 20 minutes late still counts
FIRST, LAST, LATE = dt.time(10, 30), dt.time(17, 30), dt.timedelta(minutes=20)
CHECK_GAP, NIGHTLY_BY = dt.timedelta(hours=2), dt.time(23, 30)  # REQ-103a: no alarm check for 2 h; no nightly by 23:30
JOBS = ("hand-reading", "posting", "making", "cleanup")
MAIL = ["SMTP_HOST", "SMTP_PORT", "SMTP_USER", "SMTP_APP_PASSWORD", "REPORT_EMAIL_TO"]


def slot_of(t):
    """The hourly run this moment belongs to (hh:30 from 10:30 to 17:30), or None outside the starting hours."""
    s = t.replace(minute=30, second=0, microsecond=0)
    if t < s:
        s -= dt.timedelta(hours=1)
    if not (FIRST <= s.time() <= LAST) or t - s > LATE:
        return None
    return s


def load(path, default):
    try:
        return json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError):
        return default


def alive(pid):
    if not pid:
        return False
    if os.name == "nt":
        import ctypes
        h = ctypes.windll.kernel32.OpenProcess(0x1000, False, int(pid))  # PROCESS_QUERY_LIMITED_INFORMATION
        if not h:
            return False
        code = ctypes.c_ulong()
        ctypes.windll.kernel32.GetExitCodeProcess(h, ctypes.byref(code))
        ctypes.windll.kernel32.CloseHandle(h)
        return code.value == 259  # STILL_ACTIVE
    try:
        os.kill(int(pid), 0)
        return True
    except OSError:
        return False


def posting_due(root, now):
    """[(film, what)] that posting.py's plan has to do now: schedule in a slot of the next 7 days, or unschedule (R9-02)."""
    import posting as P
    plan, _ = P.make_plan(root, now)
    return ([(i["film"], f"schedule at {i['slot']}" + (f" in place of the old booked {i['replaces']}" if i.get("replaces") else ""))
             for i in plan["schedule"]] + [(u["film"], f"unschedule ({u['why']})") for u in plan["unschedule"]])


def posting_text(items):
    return "a watched posting run is due: " + "; ".join(f"{f} {w}" for f, w in items)


def waiting_to_post(root):
    """Films whose latest desk/posting event is a yes: approved, not yet scheduled (shelf reels included, slot or not:
    this is not what starts posting; posting_due is)."""
    last = {}
    for p in sorted(glob.glob(os.path.join(root, "data", "events", "*.json"))):
        e = load(p, {})
        if e.get("type") in ("yes", "no", "change", "void", "scheduled", "unscheduled") and e.get("film"):
            if e["type"] in E.FOUNDER_TYPES and E.founder_origin(e):  # the same origin rule as the host (R8-19)
                continue
            last[e["film"]] = e["type"]
    return sorted(f for f, k in last.items() if k == "yes")


def make_work(root):
    shelf = os.path.join(root, "studio", "shelf")
    # a reel booked on Instagram keeps its file until it is live, but it no longer waits (25 Dec 2026: three booked reels
    # and one waiting read as a full shelf, so nothing new was made)
    import events as EV
    import posting as P
    evs = EV.read_all(root)[0]
    n = len([d for d in os.listdir(shelf) if os.path.isdir(os.path.join(shelf, d)) and not P.scheduled_now(evs, d)]) if os.path.isdir(shelf) else 0
    import week_page as WP
    req = WP.open_request(root)  # an open row, not the words: the table's own heading said "Make requests" (review 19)
    if n < 4:
        return f"the shelf holds {n} reels, fewer than 4"
    if req:
        return "the week page has an open make request"
    return None


def reading_gap(root, day):
    """Why the day's insights reading is not done, or "" when it is: an exit code of 0 does not show it (24 Dec 2026), nor
    does a file with one row or one that never reached GitHub, where the host reads it (review 19)."""
    rel = f"data/readings/{day}.csv"
    try:
        with open(os.path.join(root, *rel.split("/")), encoding="utf-8-sig") as f:
            got = sum(1 for x in csv.DictReader(f) if any((v or "").strip() for v in x.values() if isinstance(v, str)))
    except OSError:
        return f"it wrote no {rel}"
    pulls = sorted(p for p in glob.glob(os.path.join(root, "data", "pulls", "2*", "instagram_media.csv"))
                   if os.path.basename(os.path.dirname(p)) <= day)
    want = 1
    if pulls:
        first = str(dt.date.fromisoformat(day) - dt.timedelta(days=28))
        with open(pulls[-1], encoding="utf-8-sig") as f:
            want = max(1, sum(1 for x in csv.DictReader(f) if (x.get("posted_ist") or "")[:10] >= first) // 2)
    if got < want:
        return f"it read only {got} reel{'s' if got != 1 else ''}, where at least {want} were expected"
    if os.path.exists(os.path.join(root, ".git")) and git(root, "rev-parse", "@{u}").returncode == 0 \
            and git(root, "cat-file", "-e", f"@{{u}}:{rel}").returncode != 0:
        return f"{rel} is on this computer but was not sent to GitHub"
    return ""


def reading_done(root, day):
    return not reading_gap(root, day)


def no_reading_note(root, state_dir, now):
    """The hand reading ended without a reading: tell him once a day; the next run of the day tries again."""
    last = slot_of(now) is not None and slot_of(now).time() == LAST
    again = ("This was the day's last run; the next reading is on Monday or Thursday." if last else
             "The runner tries again at its next run today (the last is 17:30).")
    return alarm(root, state_dir, now,
                 f"ALARM: today's insights reading was not made\n\nWhat happened: the hand reading ran at {now:%H:%M}, but "
                 f"{reading_gap(root, now.strftime('%Y-%m-%d'))}.\n\nWhy it matters: follows and the age split come only from "
                 f"this reading; without it those numbers stay old.\n\nWhat it is based on: the local runner looked for the "
                 f"file after the job ended.\n\nWhat you need to do: keep Chrome open on this computer, with the Claude "
                 f"extension on and Instagram logged in as Patte Ki Baat. {again}")


def tidy(root, state_dir, now, state):
    """At every run: the working files of scheduled and live reels go (cleanup.py, under his standing yes only), then the
    folder's size is checked; above the render line he is told once a day. The 17:30 cleanup job pushes the events."""
    said = "cleanup: no standing yes"
    if CL.standing_row(root):
        r = subprocess.run([sys.executable, "-X", "utf8", "-I", "-B", os.path.join(os.path.dirname(os.path.abspath(__file__)), "cleanup.py"),
                            "delete", "--root", root, "--now", now.strftime("%Y-%m-%d %H:%M")], capture_output=True, text=True, encoding="utf-8")
        last = (r.stdout.strip().splitlines() or r.stderr.strip().splitlines() or ["no output"])[-1]
        said = f"cleanup: {last[:120]}" + (f" (exit {r.returncode})" if r.returncode else "")
    why = S.problem(root)
    if why and state.get("space_told") != now.strftime("%Y-%m-%d"):
        state["space_told"] = now.strftime("%Y-%m-%d")
        alarm(root, state_dir, now, f"ALARM: this folder is too large\n\nWhat happened: {why}.\n\nWhy it matters: no new reel and no "
              "render starts until there is room.\n\nWhat it is based on: the local runner measured the folder after the cleanup."
              "\n\nWhat you need to do: tell Claude in the project chat; it will find what can go.")
    return said + (f"; {why}" if why else "")


def decide(root, now, state):
    """[(job, reason)] due at this run, and [(job, why not)]."""
    slot = slot_of(now)
    if slot is None:
        return None, [], [("all", "outside the starting hours (10:30 to 17:30)")]
    key = slot.strftime("%Y-%m-%d %H:%M")
    done = state.get("started", {})
    due, skip = [], []
    for job in JOBS:
        if done.get(job) == key:
            skip.append((job, f"already started for the {slot:%H:%M} run"))
            continue
        if job == "hand-reading":
            if now.weekday() not in (0, 3):
                skip.append((job, "only Monday and Thursday"))
            elif reading_done(root, key[:10]):
                skip.append((job, "today's reading is already made"))
            elif (done.get(job) or "")[:10] == key[:10]:
                due.append((job, "today's earlier run wrote no reading"))
            else:
                due.append((job, "Monday or Thursday, first run of the day"))
        elif job == "posting":
            try:
                w = posting_due(root, now)
            except (Exception, SystemExit) as e:  # a damaged ledger or week page: say so, start nothing
                skip.append((job, f"posting's plan could not be read ({str(e)[:80] or type(e).__name__})"))
                continue
            told = state.get("posting_told", "")
            if not w:
                skip.append((job, "no slot is due: posting.py plan has nothing to schedule or unschedule"))
            elif told == key[:10] + " " + posting_text(w):
                skip.append((job, f"{posting_text(w)}: already told today"))
            else:
                due.append((job, posting_text(w)))
        elif job == "making":
            why = make_work(root)
            room = S.problem(root, (S.in_making(root) or [""])[0]) if why else None  # the folder stays under 3 GB (founder, 26 Dec 2026)
            (due if why and not room else skip).append((job, room or why or "the shelf is full and no make request waits"))
        elif job == "cleanup":
            if slot.time() != LAST:
                skip.append((job, "only at the 17:30 run"))
            elif (done.get(job) or "")[:10] == key[:10]:
                skip.append((job, "already ran today"))
            else:
                due.append((job, "the 17:30 run"))
    return key, due, skip


# ------------------------------------------------------------------ the outside watcher (X1)
def git(root, *a):
    return subprocess.run(["git", *a], cwd=root, capture_output=True, text=True, encoding="utf-8")


def last_host_commit(root, ref, fetch):
    if fetch and git(root, "fetch", "-q", "origin").returncode != 0:
        return None, "GitHub could not be reached: the host's silence cannot be checked this run"
    if not ref:
        up = git(root, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}").stdout.strip()
        ref = up or "origin/main"
    r = git(root, "log", "-1", "--format=%H %cI", "--grep=^host: ", ref)
    if r.returncode != 0 or not r.stdout.strip():
        return None, f"no host commit found on {ref}"
    sha, when = r.stdout.split()
    return (sha, dt.datetime.fromisoformat(when).astimezone(IST).replace(tzinfo=None)), ref


def host_times(root, ref, grep, n=60):
    """Commit times (India time, newest first) of commits on ref whose message matches grep."""
    r = git(root, "log", f"-{n}", "-E", "--format=%cI", f"--grep={grep}", ref)
    if r.returncode != 0:
        return []
    return [dt.datetime.fromisoformat(x).astimezone(IST).replace(tzinfo=None) for x in r.stdout.split()]


def last_alarm_check(root, ref):
    """The time of the newest line of reports/alarm_checks.log on ref (the host's alarm check writes one each run)."""
    r = git(root, "show", f"{ref}:reports/alarm_checks.log")
    for line in reversed(r.stdout.splitlines() if r.returncode == 0 else []):
        try:
            return dt.datetime.strptime(line[:16], "%Y-%m-%d %H:%M")
        except ValueError:
            continue
    return None


def mail_dir(state_dir):
    return os.path.join(state_dir, "mail")


def alarm(root, state_dir, now, text, note=False):
    """Send one alarm (email, else a desk note and the mail queue). note=True: a desk note as well as the email."""
    env = {k: os.environ.get(k, "").strip() for k in MAIL}
    if note and (os.environ.get("PKB_MAIL_LOG") or all(env.values())):
        with open(os.path.join(state_dir, "desk_notes.txt"), "a", encoding="utf-8") as f:
            f.write(f"{now:%Y-%m-%d %H:%M}\t{text.replace(chr(10), ' ')}\n")
    subject = "Patte Ki Baat: " + text.splitlines()[0].replace("ALARM: ", "", 1)
    if os.environ.get("PKB_MAIL_LOG"):
        with open(os.environ["PKB_MAIL_LOG"], "a", encoding="utf-8") as f:
            f.write(f"{now:%Y-%m-%d %H:%M}\temail\t{subject}\n")
        return "email"
    if all(env.values()):
        try:
            m = EmailMessage()
            m["From"], m["To"], m["Subject"] = env["SMTP_USER"], env["REPORT_EMAIL_TO"], subject
            m.set_content(text + "\n\n--\nSent by the local runner on the founder's computer. Replying does nothing.")
            with smtplib.SMTP_SSL(env["SMTP_HOST"], int(env["SMTP_PORT"]), context=ssl.create_default_context(), timeout=60) as s:
                s.login(env["SMTP_USER"], env["SMTP_APP_PASSWORD"].replace(" ", ""))
                s.send_message(m)
            return "email"
        except (smtplib.SMTPException, OSError, ValueError) as e:
            text += f"\n\n(The email could not be sent: {type(e).__name__}.)"
    with open(os.path.join(state_dir, "desk_notes.txt"), "a", encoding="utf-8") as f:
        f.write(f"{now:%Y-%m-%d %H:%M}\t{text.replace(chr(10), ' ')}\n")
    # No mail settings on this computer (the usual case): the note waits in the mail queue, and the Claude scheduled
    # task that starts this runner emails it to the founder through the Gmail connector (RUNNER.md; R7-35).
    os.makedirs(mail_dir(state_dir), exist_ok=True)
    k = 0
    while os.path.exists(os.path.join(mail_dir(state_dir), f"{now:%Y-%m-%dT%H%M}_{k}.txt")):
        k += 1
    with open(os.path.join(mail_dir(state_dir), f"{now:%Y-%m-%dT%H%M}_{k}.txt"), "w", encoding="utf-8") as f:
        f.write(f"Subject: {subject}\n\n{text}\n\n--\nSent by the local runner on the founder's computer. Replying does nothing.\n")
    return "desk note and the mail queue"


def mail_list(state_dir):
    """The queued notes, oldest first: [(file name, subject)]."""
    d = mail_dir(state_dir)
    out = []
    for fn in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if fn.endswith(".txt"):
            first = open(os.path.join(d, fn), encoding="utf-8").readline().strip()
            out.append((fn, first.replace("Subject: ", "", 1)))
    return out


def mail_done(state_dir, name):
    """Move one queued note to mail/sent/ once the scheduled task has emailed it."""
    src = os.path.join(mail_dir(state_dir), os.path.basename(name))
    if not os.path.isfile(src):
        return f"no queued note {name}"
    os.makedirs(os.path.join(mail_dir(state_dir), "sent"), exist_ok=True)
    os.replace(src, os.path.join(mail_dir(state_dir), "sent", os.path.basename(name)))
    return f"sent: {name}"


def watch(root, state_dir, now, state, hours, ref, fetch):
    """The three silences of REQ-103a, each alarmed once: the host silent for --quiet-hours; no alarm check for 2 hours
    (09:00 to 23:00) while the host still pushes; no nightly update by 23:30 the evening before."""
    got, info = last_host_commit(root, ref, fetch)
    if not got:
        return info
    w = state.setdefault("watch", {})
    out = [silence(root, state_dir, now, w, got, hours, info)]
    out.append(alarm_check_gap(root, state_dir, now, w, got, info))
    out.append(nightly_missing(root, state_dir, now, w, info))
    return "; ".join(x for x in out if x)


def alarm_check_gap(root, state_dir, now, w, got, ref):
    last = last_alarm_check(root, ref)
    if last is None or not (dt.time(9) <= now.time() <= dt.time(23)):
        return None
    if now - last <= CHECK_GAP:
        if w.get("check_alarmed_for") and w["check_alarmed_for"] != f"{last:%Y-%m-%d %H:%M}":
            w.pop("check_alarmed_for")
            alarm(root, state_dir, now, f"Fixed: the host's hourly alarm check runs again (last at {last:%a %d %b %H:%M}).")
            return "alarm check back"
        return "alarm check well"
    if got[1] <= last + dt.timedelta(minutes=30):
        return f"no alarm check since {last:%H:%M}, but the host is silent too: the silence alarm covers it"
    key = f"{last:%Y-%m-%d %H:%M}"
    if w.get("check_alarmed_for") == key:
        return f"no alarm check since {key}: already told"
    hrs = int((now - last).total_seconds() // 3600)
    via = alarm(root, state_dir, now,
                f"ALARM: the host's alarm check has not run for {hrs} hours\n\nWhat happened: the host still sends its "
                f"other work to GitHub (last at {got[1]:%a %d %b %H:%M}), but its hourly alarm check last ran at "
                f"{last:%a %d %b %H:%M} (India time).\n\nWhy it matters: while it does not run, no alarm about a reel, a "
                f"failed pull or a missed yes reaches you.\n\nWhat it is based on: the newest line of "
                f"reports/alarm_checks.log on {ref}, read by the local runner on your computer.\n\nWhat you need to do: "
                f"tell Claude in the project chat; it will look at the host's alarm job.")
    w["check_alarmed_for"] = key
    return f"no alarm check since {key}: alarm by {via}"


def nightly_missing(root, state_dir, now, w, ref):
    day = now.date() - dt.timedelta(days=0 if now.time() >= NIGHTLY_BY else 1)
    start, end = dt.datetime.combine(day, dt.time(21)), dt.datetime.combine(day, NIGHTLY_BY)
    if not [t for t in host_times(root, ref, "^host: ", 400) if t < start]:
        return None  # the host was not live yet that evening
    if any(start <= t <= end for t in host_times(root, ref, "^host: (agent )?nightly")):
        return None
    if w.get("nightly_alarmed_for") == day.isoformat():
        return f"no nightly update on {day}: already told"
    via = alarm(root, state_dir, now,
                f"ALARM: no nightly update reached GitHub by 23:30 on {day:%a %d %b}\n\nWhat happened: the host's nightly "
                f"job runs at 22:00 and sends its update to GitHub by 23:30; nothing from it arrived that evening.\n\n"
                f"Why it matters: the nightly update is where the day's problems and tomorrow's reels are told to you.\n\n"
                f"What it is based on: the commits named \"host: agent nightly\" on {ref}, read by the local runner on "
                f"your computer.\n\nWhat you need to do: tell Claude in the project chat; it will look at the host's "
                f"nightly job.")
    w["nightly_alarmed_for"] = day.isoformat()
    return f"no nightly update on {day}: alarm by {via}"


def silence(root, state_dir, now, w, got, hours, info):
    sha, when = got
    age = now - when
    if age <= dt.timedelta(hours=hours):
        if w.get("alarmed_for") and w["alarmed_for"] != sha:
            w.pop("alarmed_for")
            alarm(root, state_dir, now, f"Fixed: the host is working again (it pushed at {when:%a %d %b %H:%M}).")
            return f"host back: last push {when:%Y-%m-%d %H:%M}"
        return f"host well: last push {when:%Y-%m-%d %H:%M}"
    if w.get("alarmed_for") == sha:
        return f"host silent since {when:%Y-%m-%d %H:%M}: already told"
    hrs = int(age.total_seconds() // 3600)
    text = (f"ALARM: the host has been silent for {hrs} hours\n\nWhat happened: the hosted agent's last work reached GitHub "
            f"at {when:%a %d %b %H:%M} (India time), {hrs} hours ago. It pushes every hour from 07:00 to 23:00, so it "
            f"has stopped.\n\nWhy it matters: while it is silent there is no pull, no alarm check and no nightly update.\n\n"
            f"What it is based on: the newest commit named \"host:\" on {info}, read by the local runner on your computer.\n\n"
            f"What you need to do: open Agent37 and check the machine is running; then tell Claude in the project chat.")
    via = alarm(root, state_dir, now, text)
    w["alarmed_for"] = sha
    return f"host silent since {when:%Y-%m-%d %H:%M}: alarm by {via}"


def posting_note(root, state_dir, now, what):
    """The posting job is due, but no programme drives Business Suite: tell him a watched run is due (R9-02)."""
    return alarm(root, state_dir, now,
                 f"{what}\n\nWhat happened: posting's plan (_tools/posting.py plan) has reels to put in Business Suite "
                 f"now: {what.split(': ', 1)[1]}.\n\nWhy it matters: posting is done only by Claude in Chrome in your own "
                 f"browser with you watching (agent/local/posting.md, \"The live run\"); nothing schedules by itself, so a "
                 f"slot is missed if no run is done before it.\n\nWhat it is based on: the week page's slots and your yes "
                 f"events, read by the local runner on your computer at {now:%a %d %b %H:%M}.\n\nWhat you need to do: in a "
                 f"Claude chat on this computer, ask for the watched posting run (agent/local/posting.md), and watch it.",
                 note=True)


def job_cmd(job, now):
    """The command that starts one job. Auto mode: no prompt for him (founder, 23 Dec 2026). --chrome for the hand reading:
    without it the job has no browser (24 Dec 2026)."""
    return ["claude", *(["--chrome"] if job == "hand-reading" else []), "-p", "--permission-mode", "auto", prompt(job, now)]


def prompt(job, now):
    return (f"You are the local agent of the Patte Ki Baat Instagram system on the founder's computer. The time is "
            f"{now:%Y-%m-%d %H:%M} (India time). Read AGENTS.md and do its start of every run, then carry out "
            f"agent/local/{job}.md exactly, step by step. Never post or change anything on Instagram without the yes "
            f"the job names; never answer the desk for the founder.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--now")
    ap.add_argument("--start", action="store_true")
    ap.add_argument("--cmd")
    ap.add_argument("--state")
    ap.add_argument("--quiet-hours", type=float, default=3)
    ap.add_argument("--no-fetch", action="store_true")
    ap.add_argument("--remote-ref")
    ap.add_argument("--watch-only", action="store_true", help="only the host watcher and the log line; no job")
    ap.add_argument("--mail-list", action="store_true", help="print the queued notes to email, one per line")
    ap.add_argument("--mail-done", metavar="NAME", help="mark one queued note as emailed")
    a = ap.parse_args()
    now = dt.datetime.strptime(a.now, "%Y-%m-%d %H:%M") if a.now else dt.datetime.now(IST).replace(tzinfo=None, second=0, microsecond=0)
    sd = a.state or os.path.join(a.root, "studio", "runner")
    os.makedirs(sd, exist_ok=True)
    if a.mail_list:
        for fn, subject in mail_list(sd):
            print(f"{os.path.join(mail_dir(sd), fn)}\t{subject}")
        return
    if a.mail_done:
        print(mail_done(sd, a.mail_done))
        return
    sp, lp = os.path.join(sd, "state.json"), os.path.join(sd, "lock.json")
    state = load(sp, {})
    lock = load(lp, None)
    parts = []
    if a.watch_only:
        key, due = None, []
    elif lock and alive(lock.get("pid")) and now - dt.datetime.strptime(lock["since"], "%Y-%m-%d %H:%M") < dt.timedelta(hours=8):
        parts.append(f"a run is still going ({lock.get('job')} since {lock['since']}): nothing started")
        key, due = None, []
    else:
        key, due, skip = decide(a.root, now, state)
        parts += [f"skip {j}: {w}" for j, w in skip]
    if a.start and key:
        parts.append(tidy(a.root, sd, now, state))
    try:
        parts.append(watch(a.root, sd, now, state, a.quiet_hours, a.remote_ref, not a.no_fetch))
    except Exception as e:  # the watcher must never stop the jobs
        parts.append(f"watch failed: {type(e).__name__}")
    # saved now, and later only the "started" record is merged in: a run still going from an earlier hour must not
    # write back an older watcher state over this one (a second alarm for the same silence)
    disk = load(sp, {})
    disk["watch"] = state.get("watch", {})
    if state.get("space_told"):
        disk["space_told"] = state["space_told"]
    json.dump(disk, open(sp, "w", encoding="utf-8"), indent=1)
    for job, why in due:
        if job == "posting":  # never started unattended: a desk note and a mail-queue item instead (R9-02)
            if not a.start:
                parts.append(f"would tell posting ({why})")
                continue
            via = posting_note(a.root, sd, now, why)
            disk = load(sp, {})
            disk["posting_told"] = key[:10] + " " + why
            json.dump(disk, open(sp, "w", encoding="utf-8"), indent=1)
            parts.append(f"told posting ({why}): by {via}; not started")
            continue
        if not a.start:
            parts.append(f"would start {job} ({why})")
            continue
        disk = load(sp, {})
        disk.setdefault("started", {})[job] = key
        json.dump(disk, open(sp, "w", encoding="utf-8"), indent=1)
        json.dump({"job": job, "pid": os.getpid(), "since": now.strftime("%Y-%m-%d %H:%M")}, open(lp, "w", encoding="utf-8"))
        cmd = shlex.split(a.cmd.replace("{job}", job).replace("{now}", now.strftime("%Y-%m-%d_%H:%M")), posix=True) if a.cmd \
            else job_cmd(job, now)
        r = subprocess.run(cmd, cwd=a.root)
        parts.append(f"ran {job} ({why}): exit {r.returncode}")
        if job == "hand-reading" and not reading_done(a.root, key[:10]):
            disk = load(sp, {})
            if disk.get("reading_told") == key[:10]:
                parts.append("no reading was written: already told today")
            else:
                parts.append(f"no reading was written: told by {no_reading_note(a.root, sd, now)}")
                disk["reading_told"] = key[:10]
                json.dump(disk, open(sp, "w", encoding="utf-8"), indent=1)
    if a.start and [j for j, _ in due if j != "posting"]:
        try:
            os.remove(lp)
        except OSError:
            pass
    line = f"{now:%Y-%m-%d %H:%M}\t" + " | ".join(parts)
    with open(os.path.join(sd, "runner.log"), "a", encoding="utf-8") as f:
        f.write(line + "\n")
    print(line)


if __name__ == "__main__":
    main()
