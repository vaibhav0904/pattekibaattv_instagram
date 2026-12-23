"""The computer's local runner (agent/local/RUNNER.md; story O16, X1; cases R93, R96; review 7 R7-33, R7-35).

Usage:
  python -X utf8 -I _tools/local_runner.py [--root <folder>] [--now "YYYY-MM-DD HH:MM"] [--start] [--cmd "<command>"]
                                           [--state <folder>] [--quiet-hours 3] [--no-fetch] [--remote-ref origin/<branch>]

Started each hour at :30 by a Windows scheduled task (RUNNER.md has the exact task; the founder creates it). Each run:
  1. Decides by the clock and the folder which local jobs are due, in this order:
       hand-reading  Monday and Thursday, at the first run of the day (10:30)
       posting       each run, while a reel has a yes from the desk and is not yet scheduled (data/events/)
       making        each run, while the shelf holds fewer than 4 reels or the latest week page has a make request
       cleanup       once a day, at the 17:30 run
     A scheduled job STARTS only from 10:30 to 17:30 India time (a trigger up to 10 minutes late still counts as its
     run). A job started in time may go on past 18:00: heavy work is never stopped (founder, 23 Dec 2026). Each job
     starts at most once per hourly run, and never while another run of the runner is still going (a lock).
  2. Watches the host (the outside watcher, X1): after `git fetch`, if the newest "host: ..." commit on GitHub is older
     than --quiet-hours, it raises one alarm for that silence: by email when the mail settings (SMTP_HOST, SMTP_PORT,
     SMTP_USER, SMTP_APP_PASSWORD, REPORT_EMAIL_TO) are in the environment, else as a desk note that `desk.py` shows
     first. It is not raised again until the host has pushed again. GitHub out of reach is logged, not alarmed.
  3. Writes one log line to <state>/runner.log (default studio/runner/, never on GitHub).
Without --start it only decides and logs ("would start"), and records nothing as started. With --start it runs each due job, one after another, with
the job's command: --cmd, or by default `claude -p "<the job prompt>"`; {job} and {now} in --cmd are filled in.
Tests: --now is a pretend clock; PKB_MAIL_LOG=<file> stands in for the mail server (one line per email).
Secrets are read from the environment only, and never printed.
"""
import argparse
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

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
FIRST, LAST, LATE = dt.time(10, 30), dt.time(17, 30), dt.timedelta(minutes=10)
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


def waiting_to_post(root):
    """Films whose latest desk/posting event is a yes: approved, not yet scheduled."""
    last = {}
    for p in sorted(glob.glob(os.path.join(root, "data", "events", "*.json"))):
        e = load(p, {})
        if e.get("type") in ("yes", "no", "change", "void", "scheduled", "unscheduled") and e.get("film"):
            if e["type"] == "yes" and e.get("by") not in ("desk.py", "chat", "whatsapp"):  # events.ANSWER_BY
                continue
            last[e["film"]] = e["type"]
    return sorted(f for f, k in last.items() if k == "yes")


def make_work(root):
    shelf = os.path.join(root, "studio", "shelf")
    n = len([d for d in os.listdir(shelf) if os.path.isdir(os.path.join(shelf, d))]) if os.path.isdir(shelf) else 0
    weeks = sorted(glob.glob(os.path.join(root, "week", "weeks", "*.md")))
    req = bool(weeks) and re.search(r"make request", open(weeks[-1], encoding="utf-8").read(), re.I) is not None
    if n < 4:
        return f"the shelf holds {n} reels, fewer than 4"
    if req:
        return "the week page has a make request"
    return None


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
            elif (done.get(job) or "")[:10] == key[:10]:
                skip.append((job, "already ran today"))
            else:
                due.append((job, "Monday or Thursday, first run of the day"))
        elif job == "posting":
            w = waiting_to_post(root)
            (due if w else skip).append((job, f"yes given, not yet scheduled: {', '.join(w)}" if w else "no reel waits to be scheduled"))
        elif job == "making":
            why = make_work(root)
            (due if why else skip).append((job, why or "the shelf is full and no make request waits"))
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


def alarm(root, state_dir, now, text):
    env = {k: os.environ.get(k, "").strip() for k in MAIL}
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
    return "desk note"


def watch(root, state_dir, now, state, hours, ref, fetch):
    got, info = last_host_commit(root, ref, fetch)
    if not got:
        return info
    sha, when = got
    w = state.setdefault("watch", {})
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
    a = ap.parse_args()
    now = dt.datetime.strptime(a.now, "%Y-%m-%d %H:%M") if a.now else dt.datetime.now(IST).replace(tzinfo=None, second=0, microsecond=0)
    sd = a.state or os.path.join(a.root, "studio", "runner")
    os.makedirs(sd, exist_ok=True)
    sp, lp = os.path.join(sd, "state.json"), os.path.join(sd, "lock.json")
    state = load(sp, {})
    lock = load(lp, None)
    parts = []
    if lock and alive(lock.get("pid")) and now - dt.datetime.strptime(lock["since"], "%Y-%m-%d %H:%M") < dt.timedelta(hours=8):
        parts.append(f"a run is still going ({lock.get('job')} since {lock['since']}): nothing started")
        key, due = None, []
    else:
        key, due, skip = decide(a.root, now, state)
        parts += [f"skip {j}: {w}" for j, w in skip]
    try:
        parts.append(watch(a.root, sd, now, state, a.quiet_hours, a.remote_ref, not a.no_fetch))
    except Exception as e:  # the watcher must never stop the jobs
        parts.append(f"watch failed: {type(e).__name__}")
    for job, why in due:
        if not a.start:
            parts.append(f"would start {job} ({why})")
            continue
        state.setdefault("started", {})[job] = key
        json.dump(state, open(sp, "w", encoding="utf-8"), indent=1)
        json.dump({"job": job, "pid": os.getpid(), "since": now.strftime("%Y-%m-%d %H:%M")}, open(lp, "w", encoding="utf-8"))
        cmd = shlex.split(a.cmd.replace("{job}", job).replace("{now}", now.strftime("%Y-%m-%d_%H:%M")), posix=True) if a.cmd \
            else ["claude", "-p", prompt(job, now)]
        r = subprocess.run(cmd, cwd=a.root)
        parts.append(f"ran {job} ({why}): exit {r.returncode}")
    if a.start and due:
        try:
            os.remove(lp)
        except OSError:
            pass
    json.dump(state, open(sp, "w", encoding="utf-8"), indent=1)
    line = f"{now:%Y-%m-%d %H:%M}\t" + " | ".join(parts)
    with open(os.path.join(sd, "runner.log"), "a", encoding="utf-8") as f:
        f.write(line + "\n")
    print(line)


if __name__ == "__main__":
    main()
