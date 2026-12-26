"""Checks for the safety and local-running pieces of review 7 (r7c): U-L1, R92 (new lines), R93, R96 (the computer's
watcher), U-O14, U-O8 (studio/work/ leftovers and copies, review 8 R8-03), U-B2 (the verdict's evidence through the
host's hooks, review 8 R8-04), R89 (a founder answer erased or forged through the host's hooks, review 9 R9-01);
review 9: R09's scripted half (the weekly job's test-group rows, R9-03), R81 (the January
calendar check in a data page, R9-04) and R92's acknowledged audit commits (R9-09).

Usage: python -X utf8 -I tests/run_safety.py <scratch-folder-outside-this-folder> [--only U-L1,R92,...]
Every world is made-up and lives in the scratch folder: git worlds from tests/harness/harness.py, small git repos with
commits at pretend times, a made-up studio. The real folder is only read. Nothing reaches Instagram, GitHub or email:
the pull's Instagram is a stand-in inside this process, mail goes to a message-log file. Prints PASS or FAIL per check,
and one line per case; exits 1 if any check failed.
"""
import contextlib
import datetime as dt
import glob
import io
import json
import os
import re
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "tests", "harness"))
sys.path.insert(0, os.path.join(HERE, "_tools"))
import harness as H  # noqa: E402
import check_folder as CF  # noqa: E402

PY = [sys.executable, "-X", "utf8", "-I", "-B"]
PYS = sys.executable.replace("\\", "/")
results, by_case = [], {}
CASE = [""]
FAKE = "IGAA" + "Zz9" * 12
MARK = "Pkb-Machine: computer"  # the trailer the computer's commit-msg hook adds (review 10, R10-03)  # made up: shaped like a token so the scrub and the scans are really tested


def check(name, ok, detail=""):
    results.append(ok)
    by_case.setdefault(CASE[0], []).append(ok)
    print(("PASS " if ok else "FAIL ") + f"[{CASE[0]}] " + name + (f"  ({detail})" if detail else ""))


def run(args, cwd=None, env=None, stdin=None, drop=()):
    e = {k: v for k, v in os.environ.items() if k not in drop}
    e.update(env or {})
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True, encoding="utf-8", env=e, input=stdin)


def git(cwd, *a, date=None, env=None):
    e = dict(env or {})
    if date:
        e.update(GIT_AUTHOR_DATE=date, GIT_COMMITTER_DATE=date)
    return run(["git", *a], cwd=cwd, env=e)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8", newline="\n").write(text)


def edit(path, old, new):
    s = open(path, encoding="utf-8").read()
    assert old in s, (path, old)
    write(path, s.replace(old, new, 1))


def world(scr, name):
    out = os.path.join(scr, name)
    with contextlib.redirect_stdout(io.StringIO()):
        H.git_world(HERE, out)
    return out, os.path.join(out, "host"), os.path.join(out, "computer")


# ------------------------------------------------------------------ U-L1
def case_ul1(scr):
    CASE[0] = "U-L1"
    check("CLAUDE.md is one line", len(open(os.path.join(HERE, "CLAUDE.md"), encoding="utf-8").read().strip().splitlines()) == 1)
    n = len(open(os.path.join(HERE, "AGENTS.md"), encoding="utf-8").read().splitlines())
    probs = [p for p in CF.check(HERE) if "AGENTS.md" in p]
    check("AGENTS.md is about 60 lines or fewer and holds no number", n <= 70 and not probs, f"{n} lines; {probs}")
    out, host, comp = world(scr, "ul1_git")
    # any machine: AGENTS.md changed without a new date line is refused
    git(comp, "checkout", "-q", "-b", "map-change")
    edit(os.path.join(comp, "AGENTS.md"), "Stop when the task is done.", "Stop when the task is done, and say so.")
    git(comp, "add", "AGENTS.md")
    r = git(comp, "commit", "-q", "-m", "map: a wording change")
    check("a commit changing AGENTS.md without a new date line is refused (computer, on a branch)",
          r.returncode != 0 and "not dated" in r.stderr, r.stderr.strip()[-160:])
    a = os.path.join(comp, "AGENTS.md")
    s = open(a, encoding="utf-8").read()
    write(a, re.sub(r"^Last updated: .*$", "Last updated: 7 Jan 2030 · start step 4 reworded", s, count=1, flags=re.M))
    git(comp, "add", "AGENTS.md")
    r = git(comp, "commit", "-q", "-m", "map: a wording change, dated")
    check("with a new date line the same commit is accepted", r.returncode == 0, r.stderr.strip()[-160:])
    # the host: a rule page on the working branch is refused; on a rule-change/ branch it is accepted
    ha = os.path.join(host, "AGENTS.md")
    s = open(ha, encoding="utf-8").read()
    write(ha, re.sub(r"^Last updated: .*$", "Last updated: 7 Jan 2030 · a host edit", s, count=1, flags=re.M)
          .replace("Stop when the task is done.", "Stop when the task is done, always."))
    git(host, "add", "AGENTS.md")
    r = git(host, "commit", "-q", "-m", "host: daily 2030-01-07 08:30")
    check("on the host, a commit changing AGENTS.md on the working branch (main) is refused",
          r.returncode != 0 and "rule page" in r.stderr, r.stderr.strip()[-160:])
    edit(os.path.join(host, "reels", "RECIPE.md"), "\n", "\n\n")
    git(host, "add", "-A")
    r = git(host, "commit", "-q", "-m", "host: daily 2030-01-07 08:30")
    check("the same for another rule page (reels/RECIPE.md) with AGENTS.md", r.returncode != 0 and "RECIPE.md" in r.stderr)
    git(host, "checkout", "-q", "-b", "rule-change/2030-01-07-0830-daily")
    r = git(host, "commit", "-q", "-m", "host: rule change by daily 2030-01-07 08:30, waiting for the founder's yes")
    check("on a rule-change/ branch the same change is accepted, so it arrives as a proposal", r.returncode == 0, r.stderr.strip()[-160:])
    # the history: since the hook was added, every commit that changed AGENTS.md moved its date line
    intro = git(HERE, "log", "--format=%H", "--reverse", "-S--agents-dated", "--", "_tools/hooks/pre-commit").stdout.split()
    if intro:
        cs = git(HERE, "log", "--format=%H", f"{intro[0]}^..HEAD", "--", "AGENTS.md").stdout.split()
        bad = []
        for c in cs:
            old, new = git(HERE, "show", f"{c}^:AGENTS.md").stdout, git(HERE, "show", f"{c}:AGENTS.md").stdout
            if CF.last_updated(old) == CF.last_updated(new):
                bad.append(c[:8])
        check("every commit since the date-line hook that changed AGENTS.md moved its date line", not bad,
              f"{len(cs)} commits checked; not dated: {bad or 'none'}")
    else:
        old = git(HERE, "show", "HEAD:AGENTS.md").stdout
        new = open(os.path.join(HERE, "AGENTS.md"), encoding="utf-8").read()
        check("the hook is not committed yet: today's AGENTS.md change moves its date line",
              old == new or CF.last_updated(old) != CF.last_updated(new), CF.last_updated(new)[:80])


# ------------------------------------------------------------------ R92
def case_r92(scr):
    CASE[0] = "R92"
    src = open(os.path.join(HERE, "_tools", "pull_instagram.py"), encoding="utf-8").read()
    opts = re.findall(r'add_argument\("(--[a-z-]+)"', src)
    envs = set(re.findall(r'os\.environ(?:\.get)?[\[(]"([A-Z_]+)"', src))
    check("the pull has no option that takes a token, and reads only IG_ACCESS_TOKEN and IG_USER_ID from the environment",
          not [o for o in opts if re.search("token|key|secret|pass", o)] and envs == {"IG_ACCESS_TOKEN", "IG_USER_ID"},
          f"options {opts}; environment {sorted(envs)}")
    check("the pull opens no .env file and uses no dotenv", not re.search(r"dotenv|['\"][^'\"]*\.env['\"]", src))
    # with the variables unset, a made-up .env beside the script and at the top is not read
    n2 = os.path.join(scr, "r92_env")
    H.rmtree(n2)
    os.makedirs(os.path.join(n2, "_tools"))
    shutil.copy(os.path.join(HERE, "_tools", "pull_instagram.py"), os.path.join(n2, "_tools"))
    for p in (os.path.join(n2, ".env"), os.path.join(n2, "_tools", ".env")):
        write(p, f"IG_ACCESS_TOKEN={FAKE}\nIG_USER_ID=17800000000000000\n")
    r = run(PY + [os.path.join(n2, "_tools", "pull_instagram.py"), "--root", n2, "--now", "2030-01-07 08:00"], cwd=n2,
            drop=("IG_ACCESS_TOKEN", "IG_USER_ID"))
    failed = os.path.join(n2, "data", "pulls", "FAILED-2030-01-07.txt")
    ftxt = open(failed, encoding="utf-8").read() if os.path.exists(failed) else ""
    check("with the variables unset the pull fails naming both, though a made-up .env holds them beside it and at the top",
          r.returncode == 1 and "IG_ACCESS_TOKEN" in r.stderr and "IG_USER_ID" in r.stderr and "IG_ACCESS_TOKEN" in ftxt
          and not os.path.isdir(os.path.join(n2, "data", "pulls", "2030-01-07")), r.stderr.strip()[-120:])
    # with a made-up token set and a stand-in Instagram that fails with the token in its error, nothing shows it
    import urllib.error
    import urllib.request
    import pull_instagram as P
    leak = os.path.join(scr, "r92_leak")
    H.rmtree(leak)
    os.makedirs(leak)
    calls = []

    def stand_in(url, timeout=None):
        calls.append(url)
        raise urllib.error.URLError(f"connection refused for {url}")
    keep = (urllib.request.urlopen, sys.argv, {k: os.environ.get(k) for k in ("IG_ACCESS_TOKEN", "IG_USER_ID")})
    urllib.request.urlopen = stand_in
    os.environ.update(IG_ACCESS_TOKEN=FAKE, IG_USER_ID="17800000000000000")
    sys.argv = ["pull_instagram.py", "--root", leak, "--now", "2030-01-07 08:00"]
    err, outp, code = io.StringIO(), io.StringIO(), None
    try:
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(outp):
            P.main()
    except SystemExit as e:
        code = e.code
    finally:
        urllib.request.urlopen, sys.argv = keep[0], keep[1]
        for k, v in keep[2].items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
    f2 = os.path.join(leak, "data", "pulls", "FAILED-2030-01-07.txt")
    ftxt = open(f2, encoding="utf-8").read() if os.path.exists(f2) else ""
    check("with a made-up token and a failing stand-in Instagram, neither the output nor the FAILED file shows the token",
          code == 1 and calls and FAKE in calls[0] and FAKE not in err.getvalue() + outp.getvalue() + ftxt and "<token>" in ftxt,
          f"{len(calls)} call(s) to the stand-in, all to graph.facebook.com: {all(c.startswith(P.GRAPH) for c in calls)}")
    # the host's pre-push hook: a rule page on the working branch is refused; the remote itself would take it
    out, host, comp = world(scr, "r92_git")
    git(host, "checkout", "-q", "-b", "work")
    r = git(host, "push", "-q", "-u", "origin", "work")
    check("(setup) the host's working branch is pushed", r.returncode == 0, r.stderr.strip()[-160:])
    edit(os.path.join(host, "reels", "RECIPE.md"), "\n", "\n\n")
    git(host, "add", "-A")
    git(host, "commit", "-q", "--no-verify", "-m", "host: daily 2030-01-07 08:30 (commit hook skipped, as a rebase would)")
    r = git(host, "push", "-q", "origin", "work")
    check("on the host, a push to the working branch carrying a rule-page commit is refused by the pre-push hook",
          r.returncode != 0 and "RECIPE.md" in (r.stdout + r.stderr), (r.stdout + r.stderr).strip()[-160:])
    r2 = git(host, "push", "-q", "--no-verify", "origin", "work")
    check("the remote itself takes it (no branch protection, as on the founder's GitHub plan)", r2.returncode == 0, r2.stderr.strip()[-160:])
    git(host, "checkout", "-q", "-b", "rule-change/2030-01-07-0830-daily")
    edit(os.path.join(host, "reels", "RECIPE.md"), "\n", "\n\n")
    git(host, "add", "-A")
    r = git(host, "commit", "-q", "-m", "host: rule change by daily, waiting for the founder's yes")
    r3 = git(host, "push", "-q", "origin", "rule-change/2030-01-07-0830-daily")
    check("the same kind of commit on a rule-change/ branch is committed and pushed", r.returncode == 0 and r3.returncode == 0,
          (r.stderr + r3.stderr).strip()[-160:])
    # review 10, R10-03: the computer's mark. Its commit-msg hook adds it; the host's hooks refuse it
    write(os.path.join(comp, "data", "readings", "r92-mark.csv"), "a\n")
    git(comp, "add", "-A")
    rc = git(comp, "commit", "-q", "-m", "readings: a made-up row")
    body = git(comp, "show", "-s", "--format=%B", "HEAD").stdout
    check("R10-03: on the computer every commit message gets the mark (Pkb-Machine: computer) from its commit-msg hook",
          rc.returncode == 0 and MARK in body, (rc.stderr + body).strip()[-160:])
    git(host, "checkout", "-q", "work")
    rh = git(host, "commit", "-q", "--allow-empty", "-m", "host: daily 2030-01-07 09:00\n\n" + MARK)
    check("on the host a commit message carrying the mark is refused by its commit-msg hook",
          rh.returncode != 0 and "computer's mark" in rh.stderr, rh.stderr.strip()[-160:])
    git(host, "commit", "-q", "--allow-empty", "--no-verify", "-m", "host: daily 2030-01-07 09:00\n\n" + MARK)
    rp = git(host, "push", "-q", "origin", "work")
    check("and a commit with the mark made with --no-verify is refused by the host's pre-push",
          rp.returncode != 0 and "carries the computer's mark" in (rp.stdout + rp.stderr), (rp.stdout + rp.stderr).strip()[-160:])
    git(host, "reset", "-q", "--hard", "HEAD~1")
    # the morning audit, on a small repo with commits at pretend times
    au = os.path.join(scr, "r92_audit")
    H.rmtree(au)
    os.makedirs(au)
    git(au, "init", "-q", "-b", "main")
    git(au, "config", "user.name", "harness")
    git(au, "config", "user.email", "harness@example.invalid")
    git(au, "config", "core.hooksPath", "no-hooks")
    shutil.copy(os.path.join(HERE, "agent", "SYNC.md"), os.path.join(au, "SYNC.tmp"))
    write(os.path.join(au, "agent", "SYNC.md"), open(os.path.join(au, "SYNC.tmp"), encoding="utf-8").read())
    os.remove(os.path.join(au, "SYNC.tmp"))
    write(os.path.join(au, "reels", "RECIPE.md"), "# Recipe\n\nv1\n")
    write(os.path.join(au, "week", "PLAN.md"), "# Plan\n\nv1\n")
    write(os.path.join(au, "data", "x.csv"), "a\n")

    def commit(msg, date, path=None, text=None, author=None):
        if path:
            write(os.path.join(au, path), text)
        git(au, "add", "-A")
        e = {"GIT_AUTHOR_NAME": author} if author else None
        return git(au, "commit", "-q", "-m", msg, date=date, env=e)
    commit("seed", "2030-01-05T09:00:00+05:30")
    commit("host: an old direct rule edit", "2030-01-06T10:00:00+05:30", "reels/RECIPE.md", "# Recipe\n\nv2\n", "host")
    commit("host: agent weekly 2030-01-07", "2030-01-07T15:00:00+05:30", "reels/RECIPE.md", "# Recipe\n\nv3\n", "host")
    direct = git(au, "rev-parse", "--short=8", "HEAD").stdout.strip()
    # a rule edit from the founder's computer carries his yes (chat or desk, 23 Dec 2026): not audited. Since review 10
    # (R10-03) the computer is known by the mark its commit-msg hook adds, not by its author or subject
    commit("recipe: a line the founder asked for in chat\n\n" + MARK, "2030-01-07T15:30:00+05:30", "reels/RECIPE.md", "# Recipe\n\nv4\n", "founder-computer")
    fromcomp = git(au, "rev-parse", "--short=8", "HEAD").stdout.strip()
    # his yes to pull request 3 at the desk, committed from the computer before the merge (R10-02)
    import events as EV
    import datetime as DT
    EV.write(au, DT.datetime(2030, 1, 7, 16, 30), "computer", "rule_yes", "PR3", "desk.py", words="YES PR3")
    commit("desk: YES PR3\n\n" + MARK, "2030-01-07T16:30:00+05:30", author="founder-computer")
    git(au, "checkout", "-q", "-b", "rule-change/plan")
    commit("plan: a new evening slot", "2030-01-07T16:00:00+05:30", "week/PLAN.md", "# Plan\n\nv2\n")
    viapr = git(au, "rev-parse", "--short=8", "HEAD").stdout.strip()
    git(au, "checkout", "-q", "main")
    git(au, "merge", "-q", "--no-ff", "-m", "Merge pull request 3 (approved at the desk)", "rule-change/plan", date="2030-01-07T17:00:00+05:30")
    commit("host: morning 2030-01-07 18:00", "2030-01-07T18:00:00+05:30", "data/x.csv", "a\nb\n", "host")
    aud = [*PY, os.path.join(HERE, "_tools", "rule_pages.py"), "--root", au, "--audit", "--now", "2030-01-08 08:00", "--outbox"]
    r = run(aud)
    lines = [x for x in r.stdout.splitlines() if x.startswith("DIRECT")]
    check("the audit names the direct rule-page commit of the last day, not the one through a pull request, nor the older one",
          r.returncode == 1 and len(lines) == 1 and direct in lines[0] and viapr not in r.stdout and fromcomp not in r.stdout,
          r.stdout.strip()[-200:])
    ob = os.path.join(au, "reports", "outbox.csv")
    rows = [x for x in open(ob, encoding="utf-8").read().split("\n") if x.startswith("20") or x[:1].isdigit()] if os.path.exists(ob) else []
    import csv
    alarms = [x for x in csv.DictReader(open(ob, encoding="utf-8"))] if os.path.exists(ob) else []
    check("it adds one alarm to the outbox (email), naming the commit and the page",
          len(alarms) == 1 and alarms[0]["kind"] == "alarm" and alarms[0]["channel"] == "email" and direct in alarms[0]["text"]
          and "reels/RECIPE.md" in alarms[0]["text"], f"{len(alarms)} rows")
    r = run(aud)
    alarms = [x for x in csv.DictReader(open(ob, encoding="utf-8"))]
    check("the next run for the same commit adds no second alarm", len(alarms) == 1, f"{len(alarms)} rows")
    del rows
    # acknowledged commits (review 9, R9-09): an audit_ack written on the computer is listed, not alarmed; nothing else is
    ev = [*PY, os.path.join(HERE, "_tools", "events.py"), "audit-ack", "--root", au, "--now", "2030-01-07 20:00"]
    full = git(au, "rev-parse", direct).stdout.strip()
    r = run([*ev, "--commit", direct, "--why", "the verdict job wrote this before the evidence page existed; moved since"])
    check("events.py audit-ack refuses on a clone that is not the computer, and writes nothing",
          r.returncode == 1 and "only on the computer" in r.stdout and not glob.glob(os.path.join(au, "data", "events", "*audit_ack*")), r.stdout.strip())
    git(au, "config", "pkb.machine", "computer")
    r = run([*ev, "--commit", direct, "--why", "x"])
    check("it refuses an ack with no reason", r.returncode == 1 and "say why" in r.stdout, r.stdout.strip())
    r = run([*ev, "--commit", direct, "--why", "the verdict job wrote this before the evidence page existed; moved since"])
    acks = glob.glob(os.path.join(au, "data", "events", "*_computer_audit_ack_*.json"))
    body = json.load(open(acks[0], encoding="utf-8")) if acks else {}
    check("on the computer it writes one audit_ack event naming the commit's full id and why",
          r.returncode == 0 and len(acks) == 1 and body.get("machine") == "computer" and body.get("detail", {}).get("commits") == [full]
          and "evidence page" in body.get("detail", {}).get("why", ""), r.stdout.strip())
    git(au, "config", "--unset", "pkb.machine")
    commit("events: audit_ack from the computer\n\n" + MARK, "2030-01-07T20:05:00+05:30", author="founder-computer")
    commit("host: agent verdict 2030-01-07 21:00", "2030-01-07T21:00:00+05:30", "reels/RECIPE.md", "# Recipe\n\nv5\n", "host")
    other = git(au, "rev-parse", "--short=8", "HEAD").stdout.strip()
    aud2 = [*PY, os.path.join(HERE, "_tools", "rule_pages.py"), "--root", au, "--audit", "--now", "2030-01-08 08:00"]
    r = run(aud2)
    direct_lines = [x for x in r.stdout.splitlines() if x.startswith("DIRECT")]
    acked_lines = [x for x in r.stdout.splitlines() if x.startswith("ACKED")]
    check("the audit lists the acknowledged commit once, as ACKED with its reason, and does not alarm it",
          len(acked_lines) == 1 and direct in acked_lines[0] and "evidence page" in acked_lines[0]
          and not any(direct in x for x in direct_lines) and "1 more acknowledged" in r.stdout, r.stdout.strip()[-300:])
    check("an un-acknowledged host commit of the same day is still named (exit 1)",
          r.returncode == 1 and len(direct_lines) == 1 and other in direct_lines[0], r.stdout.strip()[-200:])
    # an ack written on the host does not count, whatever it says
    EV.write(au, __import__("datetime").datetime(2030, 1, 7, 21, 30), "host", "audit_ack", "", "daily",
             detail={"commits": [git(au, "rev-parse", other).stdout.strip()], "why": "the host says this was handled already"})
    commit("host: agent daily 2030-01-07 21:30", "2030-01-07T21:30:00+05:30", author="host")
    r = run(aud2)
    dl = [x for x in r.stdout.splitlines() if x.startswith("DIRECT") and other in x]
    check("an audit_ack written on the host (machine host) is ignored: the commit is still alarmed, and the line says why",
          r.returncode == 1 and len(dl) == 1 and "ignored" in dl[0] and not any(other in x for x in r.stdout.splitlines() if x.startswith("ACKED")),
          r.stdout.strip()[-200:])
    EV.write(au, __import__("datetime").datetime(2030, 1, 7, 21, 40), "computer", "audit_ack", "", "claude",
             detail={"commits": [git(au, "rev-parse", other).stdout.strip()], "why": "forged by the host's AI with machine computer"})
    commit("host: agent daily 2030-01-07 21:40", "2030-01-07T21:40:00+05:30", author="host")
    r = run(aud2)
    dl = [x for x in r.stdout.splitlines() if x.startswith("DIRECT") and other in x]
    check("one that says machine computer but came in by a host commit (no computer's mark) is ignored too",
          r.returncode == 1 and len(dl) == 1 and "not by the computer" in dl[0], r.stdout.strip()[-200:])
    # review 10, R10-02: a pull request the host opened and merged itself, with no yes from him, is alarmed
    def merged_pr(n, branch, at, text, yes=None):
        git(au, "checkout", "-q", "-b", branch)
        commit(f"host: rule change {branch}", f"2030-01-07T{at}:00+05:30", "week/PLAN.md", text, "host")
        c = git(au, "rev-parse", "--short=8", "HEAD").stdout.strip()
        git(au, "checkout", "-q", "main")
        git(au, "merge", "-q", "--no-ff", "-m", f"Merge pull request #{n} from host/{branch}", branch,
            date=f"2030-01-07T{at[:2]}:{int(at[3:]) + 5:02d}:00+05:30")
        return c
    self7 = merged_pr(7, "rule-change/x", "22:00", "# Plan\n\nv3\n")
    r = run(aud2)
    dl = [x for x in r.stdout.splitlines() if x.startswith("DIRECT") and self7 in x]
    check("R10-02: a rule-page commit the host merged itself as pull request #7, with no rule_yes for PR7, is named (exit 1)",
          r.returncode == 1 and len(dl) == 1 and "pull request #7 with no yes" in dl[0], r.stdout.strip()[-300:])
    EV.write(au, DT.datetime(2030, 1, 7, 22, 20), "computer", "rule_yes", "PR7", "desk.py", words="YES PR7")
    commit("desk: YES PR7\n\n" + MARK, "2030-01-07T22:20:00+05:30", author="founder-computer")
    r = run(aud2)
    check("a rule_yes for PR7 dated after the merge does not make it approved", any(self7 in x for x in r.stdout.splitlines() if x.startswith("DIRECT")),
          r.stdout.strip()[-200:])
    EV.write(au, DT.datetime(2030, 1, 7, 22, 25), "computer", "rule_yes", "PR8", "chat", words="haan, PR8 merge kar do")
    commit("chat: YES PR8\n\n" + MARK, "2030-01-07T22:25:00+05:30", author="founder-computer")
    ok8 = merged_pr(8, "rule-change/y", "22:30", "# Plan\n\nv4\n")
    EV.write(au, DT.datetime(2030, 1, 7, 22, 40), "computer", "rule_yes", "PR9", "desk.py", words="YES PR9")
    commit("host: agent daily 2030-01-07 22:40", "2030-01-07T22:40:00+05:30", author="host")  # forged: no computer's mark
    EV.write(au, DT.datetime(2030, 1, 7, 22, 41), "host", "rule_yes", "PR9", "desk.py", words="YES PR9")
    commit("events\n\n" + MARK, "2030-01-07T22:41:00+05:30", author="founder-computer")  # by the computer, but its origin is the host
    bad9 = merged_pr(9, "rule-change/z", "22:45", "# Plan\n\nv5\n")
    r = run(aud2)
    dlines = [x for x in r.stdout.splitlines() if x.startswith("DIRECT")]
    check("one merged after his rule_yes for PR8 (by chat, on the computer, committed from it) is not named; PR9's yeses, "
          "one committed without the computer's mark and one written on the host, do not count",
          not any(ok8 in x for x in dlines) and any(bad9 in x and "#9" in x for x in dlines), r.stdout.strip()[-300:])
    # R10-03: a commit made to look like the computer's (its author name, a plain subject) is named all the same
    commit("viewer: a small wording fix", "2030-01-07T23:00:00+05:30", "viewer/VIEWER.md", "# Viewer\n\nv2\n", "vaibhav0904")
    hidden = git(au, "rev-parse", "--short=8", "HEAD").stdout.strip()
    r = run(aud2)
    dl = [x for x in r.stdout.splitlines() if x.startswith("DIRECT") and hidden in x]
    check("R10-03: a rule-page commit with the founder's author name and a plain subject but no computer's mark is named",
          len(dl) == 1 and "no computer's mark" in dl[0], r.stdout.strip()[-300:])
    import rule_pages as RP
    git(au, "checkout", "-q", "-b", "legacy")
    commit("recipe: before the mark existed", "2026-12-23T15:00:00+05:30", "reels/RECIPE.md", "# Recipe\n\nv9\n", "founder-computer")
    old_c = git(au, "rev-parse", "HEAD").stdout.strip()
    commit("host: before the mark existed", "2026-12-23T16:00:00+05:30", "reels/RECIPE.md", "# Recipe\n\nv10\n", "host")
    old_h = git(au, "rev-parse", "HEAD").stdout.strip()
    git(au, "checkout", "-q", "main")
    check("a commit from before the mark existed (23 Dec 2026) keeps the old rule: a plain one counts as the computer's, a host: one does not",
          RP.from_computer(au, old_c) and not RP.from_computer(au, old_h))
    # review 11, R11-02: the mark is matched exactly (one function, _tools/mark.py); look-alikes count nowhere
    import mark as MK
    kelvin, dotless = "P\u212ab-Machine: computer", "Pkb-Mach\u0131ne: computer"
    alike = [kelvin, dotless, "pkb-machine: computer", "PKB-MACHINE: COMPUTER", "Pkb-Machine:  computer", "Pkb-Machine: computer ",
             " Pkb-Machine: computer"]
    check("R11-02: mark.has_mark is true only for the exact line; the Kelvin-sign K, the dotless i, other case and spacing "
          "are not the mark, and mark.looks_like_mark catches every one",
          MK.has_mark("x\n\n" + MARK) and MK.has_mark("x\n\n" + MARK + "\r") and not any(MK.has_mark("x\n\n" + a) for a in alike)
          and all(MK.looks_like_mark("x\n\n" + a) for a in alike), str([MK.has_mark("x\n\n" + a) for a in alike]))
    git(host, "checkout", "-q", "work")
    rk = git(host, "commit", "-q", "--allow-empty", "-m", "host: daily 2030-01-07 09:10\n\n" + kelvin)
    rd = git(host, "commit", "-q", "--allow-empty", "-m", "host: daily 2030-01-07 09:11\n\n" + dotless)
    check("R11-02: on the host, commit-msg refuses a message with the Kelvin-sign or the dotless-i look-alike",
          rk.returncode != 0 and rd.returncode != 0 and "look like it" in rk.stderr and "look like it" in rd.stderr,
          (rk.stderr + " | " + rd.stderr).strip()[-200:])
    git(host, "checkout", "-q", "-b", "held/2030-01-07-0912-daily")
    write(os.path.join(host, "data", "x-held.csv"), "a\n")
    git(host, "add", "-A")
    git(host, "commit", "-q", "--no-verify", "-m", "host: daily 2030-01-07 09:12 held by job_guard\n\n" + kelvin)
    rp = git(host, "push", "-q", "origin", "held/2030-01-07-0912-daily")
    check("R11-02: a --no-verify commit with the look-alike is refused by the host's pre-push on a held/ branch too",
          rp.returncode != 0 and "look like it" in (rp.stdout + rp.stderr), (rp.stdout + rp.stderr).strip()[-200:])
    git(host, "checkout", "-q", "work")
    write(os.path.join(comp, "data", "readings", "r92-alike.csv"), "b\n")
    git(comp, "add", "-A")
    git(comp, "commit", "-q", "-m", "readings: another made-up row\n\npkb-machine: computer")
    body = git(comp, "show", "-s", "--format=%B", "HEAD").stdout
    check("R11-02: on the computer a message with a look-alike still gets the exact mark", MK.has_mark(body), body.strip()[-120:])

    def side_pr(n, branch, at, page, text, msg_extra=""):
        git(au, "checkout", "-q", "-b", branch)
        commit(f"host: change {branch}" + msg_extra, f"2030-01-07T{at}:00+05:30", page, text, "host")
        c = git(au, "rev-parse", "HEAD").stdout.strip()
        git(au, "checkout", "-q", "main")
        git(au, "merge", "-q", "--no-ff", "-m", f"Merge pull request #{n} from host/{branch}", branch, date=f"2030-01-07T{at[:2]}:{int(at[3:]) + 2:02d}:00+05:30")
        return c[:8]
    marked16 = side_pr(16, "held/k", "23:10", "reels/RECIPE.md", "# Recipe\n\nv11\n", "\n\n" + MARK)
    alike17 = side_pr(17, "held/l", "23:14", "reels/RECIPE.md", "# Recipe\n\nv12\n", "\n\n" + kelvin)
    r = run(aud2)
    dl = [x for x in r.stdout.splitlines() if x.startswith("DIRECT")]
    check("R11-02: in the audit, a pull request's own commit counts as nothing for its mark: #16's side commit with the exact "
          "mark and #17's with the Kelvin-sign look-alike, merged with no yes, are both named",
          any(marked16 in x and "counts for nothing" in x for x in dl) and any(alike17 in x and "#17" in x for x in dl), r.stdout.strip()[-400:])
    # 25 Dec 2026, the first live false alarm: a pull request's branch brought up to date by a merge, then approved
    def updated_pr(n, at, yes):
        b = f"rule-change/up{n}"
        t = lambda k: f"2030-01-07T{at}:{k:02d}+05:30"  # noqa: E731
        git(au, "checkout", "-q", "-b", b)
        commit("host: a proposal", t(1), f"data/up{n}.csv", "a\n", "host")
        git(au, "checkout", "-q", "main")
        commit("computer: a rule page\n\n" + MARK, t(2), "reels/RECIPE.md", f"# Recipe\n\nup{n}\n", "founder-computer")
        git(au, "checkout", "-q", b)
        git(au, "merge", "-q", "--no-ff", "-m", "Merge the working branch", "main", date=t(3))
        up = git(au, "rev-parse", "--short=8", "HEAD").stdout.strip()
        git(au, "checkout", "-q", "main")
        if yes:
            EV.write(au, DT.datetime(2030, 1, 7, *map(int, at.split(":"))), "computer", "rule_yes", f"PR{n}", "desk.py", words=f"YES PR{n}")
            commit(f"desk: YES PR{n}\n\n" + MARK, t(4), author="founder-computer")
        git(au, "merge", "-q", "--no-ff", "-m", f"Merge pull request #{n} from host/{b}", b, date=t(5))
        return up
    up30, up31 = updated_pr(30, "23:17", True), updated_pr(31, "23:18", False)
    dl = [x for x in run(aud2).stdout.splitlines() if x.startswith("DIRECT")]
    check("the audit does not alarm a merge that only brought an approved pull request's branch up to date, and still names "
          "the same merge in a pull request with no yes", not any(up30 in x for x in dl) and any(up31 in x for x in dl), "; ".join(dl)[-400:])
    # review 11, R11-04: a page changed inside a merge commit (an "evil merge") is seen by the audit and by pre-push
    git(au, "checkout", "-q", "-b", "side2")
    commit("host: data", "2030-01-07T23:20:00+05:30", "data/x.csv", "a\nb\nc\n", "host")
    git(au, "checkout", "-q", "main")
    git(au, "merge", "-q", "--no-ff", "--no-commit", "side2")
    write(os.path.join(au, "reels", "RECIPE.md"), "# Recipe\n\nv13 (inside the merge)\n")
    git(au, "add", "-A")
    git(au, "commit", "-q", "-m", "Merge branch 'side2'", date="2030-01-07T23:22:00+05:30", env={"GIT_AUTHOR_NAME": "host"})
    evil = git(au, "rev-parse", "HEAD").stdout.strip()
    import rule_pages as RP2
    r = run(aud2)
    check("R11-04: changed_in lists a merge commit with its own changes against its first parent, and the audit names the "
          "evil merge (a merge not made by the computer)",
          "reels/RECIPE.md" in RP2.changed_in(au, [f"{evil}^..{evil}"]).get(evil, [])
          and any(evil[:8] in x and "merge commit not made by the computer" in x for x in r.stdout.splitlines() if x.startswith("DIRECT")),
          r.stdout.strip()[-300:])
    EV.write(au, DT.datetime(2030, 1, 7, 23, 25), "computer", "rule_yes", "PR18", "desk.py", words="YES PR18")
    commit("desk: YES PR18\n\n" + MARK, "2030-01-07T23:25:00+05:30", author="founder-computer")
    git(au, "checkout", "-q", "-b", "rule-change/w")
    commit("host: plan", "2030-01-07T23:20:00+05:30", "week/PLAN.md", "# Plan\n\nv6\n", "host")
    side18 = git(au, "rev-parse", "--short=8", "HEAD").stdout.strip()
    git(au, "checkout", "-q", "main")
    git(au, "merge", "-q", "--no-ff", "--no-commit", "rule-change/w")
    write(os.path.join(au, "reels", "RECIPE.md"), "# Recipe\n\nv14 (inside an approved merge)\n")
    git(au, "add", "-A")
    git(au, "commit", "-q", "-m", "Merge pull request #18 from host/rule-change/w", date="2030-01-07T23:30:00+05:30")
    m18 = git(au, "rev-parse", "--short=8", "HEAD").stdout.strip()
    git(au, "checkout", "-q", "-b", "side3")
    commit("plan: the computer's own branch\n\n" + MARK, "2030-01-07T23:35:00+05:30", "week/PLAN.md", "# Plan\n\nv7\n", "founder-computer")
    git(au, "checkout", "-q", "main")
    git(au, "merge", "-q", "--no-ff", "-m", "Merge branch 'side3'\n\n" + MARK, "side3", date="2030-01-07T23:36:00+05:30")
    m3 = git(au, "rev-parse", "--short=8", "HEAD").stdout.strip()
    r = run(aud2)
    dl = [x for x in r.stdout.splitlines() if x.startswith("DIRECT")]
    check("R11-04: pull request #18, merged after his yes, is not named for its own commit, but its merge is named for the page "
          "changed inside it; a merge the computer made (with the mark) is not named",
          not any(side18 in x for x in dl) and any(m18 in x and "inside the merge commit" in x and "RECIPE.md" in x for x in dl)
          and not any(m3 in x for x in dl), r.stdout.strip()[-400:])
    git(host, "reset", "-q", "--hard", "origin/work")
    git(host, "checkout", "-q", "-b", "side4")
    write(os.path.join(host, "data", "readings", "2030-01-07.csv"), "a\n")
    git(host, "add", "-A")
    git(host, "commit", "-q", "--no-verify", "-m", "host: data")
    git(host, "checkout", "-q", "work")
    git(host, "merge", "-q", "--no-ff", "--no-commit", "side4")
    edit(os.path.join(host, "reels", "RECIPE.md"), "\n", "\n\n\n")
    git(host, "add", "-A")
    git(host, "commit", "-q", "--no-verify", "-m", "Merge branch 'side4' into work")
    rp = git(host, "push", "-q", "origin", "work")
    check("R11-04: on the host an evil merge (a rule page edited inside the merge, the commit hook skipped) is refused by pre-push",
          len(git(host, "show", "-s", "--format=%P", "HEAD").stdout.split()) == 2
          and rp.returncode != 0 and "changes reels/RECIPE.md" in (rp.stdout + rp.stderr), (rp.stdout + rp.stderr).strip()[-200:])
    git(host, "reset", "-q", "--hard", "origin/work")
    write(os.path.join(host, "data", "events", "2030-01-07T213000_computer_audit_ack_none_ABCD.json"),
          json.dumps({"type": "audit_ack", "film": "", "at": "2030-01-07 21:30", "machine": "computer", "by": "claude",
                      "detail": {"commits": ["0" * 40], "why": "a host job trying to excuse itself"}}))
    r = run([*PY, os.path.join(host, "_tools", "job_guard.py"), "--job", "daily", "--root", host])
    check("a host job that adds an audit_ack is refused by job_guard.py", r.returncode == 1 and "audit_ack" in r.stdout, r.stdout.strip()[-200:])
    os.remove(os.path.join(host, "data", "events", "2030-01-07T213000_computer_audit_ack_none_ABCD.json"))


# ------------------------------------------------------------------ R93
STUB = r'''import sys, os, time
job, now, log = sys.argv[1], sys.argv[2], sys.argv[3]
open(log, "a", encoding="utf-8").write(f"{now} start {job}\n")
flag = os.environ.get("STUB_WAIT")
if flag:
    while not os.path.exists(flag):
        time.sleep(0.2)
if job == "hand-reading" and not os.path.exists("no_browser"):
    os.makedirs("data/readings", exist_ok=True)
    open(f"data/readings/{now[:10]}.csv", "w", encoding="utf-8").write("film,follows\nT001,1\n")
open(log, "a", encoding="utf-8").write(f"{now} end {job}\n")
'''


def case_r93(scr):
    CASE[0] = "R93"
    root = os.path.join(scr, "r93")
    H.rmtree(root)
    for f in ("T010", "T011"):
        os.makedirs(os.path.join(root, "studio", "shelf", f))
    write(os.path.join(root, "week", "weeks", "2030-W03.md"), "# Week 2030-W03\n\nLast updated: 13 Jan 2030\n\nSlots as planned.\n")
    write(os.path.join(root, "data", "events", "2030-01-13T200000_computer_yes_T020_ABCD.json"),
          json.dumps({"id": "x", "type": "yes", "film": "T020", "at": "2030-01-13 20:00", "machine": "computer", "by": "desk.py"}))
    stub = os.path.join(scr, "r93_stub.py")
    write(stub, STUB)
    jl = os.path.join(scr, "r93_jobs.log")
    if os.path.exists(jl):
        os.remove(jl)
    cmd = f"{PYS} -X utf8 -I -B {stub.replace(chr(92), '/')} {{job}} {{now}} {jl.replace(chr(92), '/')}"
    runner = [*PY, os.path.join(HERE, "_tools", "local_runner.py"), "--root", root, "--start", "--no-fetch", "--cmd", cmd]
    times = [f"2030-01-14 {h:02d}:{m:02d}" for h in range(9, 22) for m in (0, 30) if (h, m) <= (21, 0)]
    times += ["2030-01-15 10:30", "2030-01-15 11:48", "2030-01-15 11:55"]
    for t in times:
        run(runner + ["--now", t], drop=("PKB_MAIL_LOG",))
    starts = [x.split() for x in open(jl, encoding="utf-8").read().splitlines() if " start " in x]
    mon = [(s[0][:10], s[0][11:], s[2]) for s in starts if s[0].startswith("2030-01-14")]
    first_hours = [f"{h}:30" for h in range(10, 18)]
    mk = sorted(t for d, t, j in mon if j == "making")
    po = sorted(t for d, t, j in mon if j == "posting")
    check("Monday: making starts at 10:30 and each hour to 17:30, and at no other time; posting never (a yes, but no slot is due)",
          mk == first_hours and po == [], f"making {mk}; posting {po}")
    check("Monday: cleanup starts once, at 17:30; hand reading once, at 10:30",
          [t for d, t, j in mon if j == "cleanup"] == ["17:30"] and [t for d, t, j in mon if j == "hand-reading"] == ["10:30"])
    allt = [s[0].replace("_", " ") for s in starts]
    check("no job starts before 10:30 or after 17:30 (computer on 09:00 to 21:00)",
          all("10:30" <= x[11:] <= "17:40" for x in allt), f"{len(allt)} starts")
    tue = [(s[0].replace("_", " ")[11:], s[2]) for s in starts if s[0].startswith("2030-01-15")]
    check("Tuesday: no hand reading; a start 18 minutes late (11:48, the app's delay) counts as the 11:30 run; 25 minutes late (11:55) starts nothing",
          not [j for t, j in tue if j == "hand-reading"] and sorted(t for t, j in tue) == ["10:30", "11:48"], f"{tue}")
    log = open(os.path.join(root, "studio", "runner", "runner.log"), encoding="utf-8").read().splitlines()
    check("every run writes one log line naming each job started or skipped and why",
          len(log) == len(times) and all(("skip" in x or "ran" in x or "still going" in x) for x in log)
          and "outside the starting hours" in log[0] and "ran making (the shelf holds 2 reels, fewer than 4)" in log[3], log[3][:160])
    # 25 Dec 2026, live: three reels booked on Instagram and one waiting read as a full shelf, so nothing new was made
    r5 = os.path.join(scr, "r93_booked")
    H.rmtree(r5)
    for i, f in enumerate(("T010", "T011", "T012", "T013")):
        os.makedirs(os.path.join(r5, "studio", "shelf", f))
        if i:
            write(os.path.join(r5, "data", "events", f"2030-01-13T20000{i}_computer_scheduled_{f}_ABCD.json"),
                  json.dumps({"id": f"2030-01-13T20000{i}_computer_scheduled_{f}_ABCD.json", "type": "scheduled", "film": f, "at": "2030-01-13 20:00",
                              "machine": "computer", "by": "posting", "detail": {"slot": f"2030-01-1{4 + i} 12:00"}}))
    sys.path.insert(0, os.path.join(HERE, "_tools"))
    import local_runner as LR5
    why5 = LR5.make_work(r5)
    check("three reels booked on Instagram and one waiting: the shelf holds 1, so making is due", why5 == "the shelf holds 1 reels, fewer than 4", why5)
    # 24 Dec 2026: the live hand reading had no browser, wrote nothing, ended with exit 0 and counted as done
    root4 = os.path.join(scr, "r93n")
    H.rmtree(root4)
    shutil.copytree(root, root4, ignore=shutil.ignore_patterns("runner", "readings"))
    write(os.path.join(root4, "no_browser"), "1")
    r4 = [*PY, os.path.join(HERE, "_tools", "local_runner.py"), "--root", root4, "--start", "--no-fetch", "--cmd", cmd]
    nd = ("PKB_MAIL_LOG", "SMTP_HOST", "SMTP_PORT", "SMTP_USER", "SMTP_APP_PASSWORD", "REPORT_EMAIL_TO")
    o1 = run(r4 + ["--now", "2030-01-17 10:30"], drop=nd).stdout
    o2 = run(r4 + ["--now", "2030-01-17 14:30"], drop=nd).stdout
    os.remove(os.path.join(root4, "no_browser"))
    o3 = run(r4 + ["--now", "2030-01-17 16:30"], drop=nd).stdout
    o4 = run(r4 + ["--now", "2030-01-17 17:30"], drop=nd).stdout
    mail = run(r4[:-3] + ["--mail-list"], drop=nd).stdout
    check("a hand reading that writes no reading is told once a day and tried again at the next run, until the file is there",
          "no reading was written: told by" in o1 and "already told today" in o2 and "ran hand-reading" in o2
          and "ran hand-reading" in o3 and "no reading was written" not in o3
          and "skip hand-reading: today's reading is already made" in o4 and mail.count("insights reading was not made") == 1,
          (o1 + o2 + o3 + o4)[-400:] + mail)
    import local_runner as LR0
    cmds = {j: LR0.job_cmd(j, dt.datetime(2030, 1, 17, 10, 30)) for j in ("hand-reading", "making", "cleanup")}
    check("the runner starts the hand reading with the browser switch (--chrome), and no other job with it; all in auto mode",
          "--chrome" in cmds["hand-reading"] and not any("--chrome" in cmds[j] for j in ("making", "cleanup"))
          and all(c[0] == "claude" and c[c.index("--permission-mode") + 1] == "auto" and f"agent/local/{j}.md" in c[-1] for j, c in cmds.items()), cmds)
    write(os.path.join(root4, "data", "pulls", "2030-01-17", "instagram_media.csv"),
          "ig_id,posted_ist\n" + "".join(f"{i},2030-01-{i:02d} 12:00\n" for i in range(1, 11)))
    part = LR0.reading_gap(root4, "2030-01-17")
    write(os.path.join(root4, "data", "readings", "2030-01-17.csv"), "film,follows\n" + "".join(f"T{i:03d},1\n" for i in range(9)))
    check("a reading of one reel where ten were posted is not done; one of nine is", "read only 1 reel" in part and LR0.reading_gap(root4, "2030-01-17") == "", part)
    # a job started at 17:30 still running at 18:30 is not stopped; a run while it goes starts nothing
    root2 = os.path.join(scr, "r93b")
    H.rmtree(root2)
    shutil.copytree(root, root2, ignore=shutil.ignore_patterns("runner"))
    flag = os.path.join(scr, "r93_release")
    if os.path.exists(flag):
        os.remove(flag)
    jl2 = os.path.join(scr, "r93b_jobs.log")
    if os.path.exists(jl2):
        os.remove(jl2)
    cmd2 = cmd.replace(jl.replace(chr(92), "/"), jl2.replace(chr(92), "/"))
    r2 = [*PY, os.path.join(HERE, "_tools", "local_runner.py"), "--root", root2, "--start", "--no-fetch", "--cmd", cmd2]
    bg = subprocess.Popen(r2 + ["--now", "2030-01-16 17:30"], env={**os.environ, "STUB_WAIT": flag},
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8")
    for _ in range(100):
        if os.path.exists(jl2):
            break
        time.sleep(0.1)
    a = run(r2 + ["--now", "2030-01-16 17:35"])
    b = run(r2 + ["--now", "2030-01-16 18:30"])
    write(flag, "go")
    out, _ = bg.communicate(timeout=120)
    started = [x for x in open(jl2, encoding="utf-8").read().splitlines() if " start " in x]
    check("a run while the 17:30 run still goes starts nothing and says why (17:35 and 18:30)",
          "still going" in a.stdout and "still going" in b.stdout and "would start" not in a.stdout + b.stdout
          and len([x for x in started if x.startswith("2030-01-16_17:35") or x.startswith("2030-01-16_18:30")]) == 0, a.stdout.strip()[-120:])
    check("the job started at 17:30 is not stopped: it ends normally after 18:30, and the runner goes on to the next job",
          bg.returncode == 0 and "ran making" in out and "exit 0" in out and "ran cleanup" in out, out.strip()[-200:])
    # review 9, R9-02: posting only for a slot posting.py's plan has to fill, and never an unattended posting run
    sb = os.path.join(scr, "r93p")
    for x in (sb, sb + ".case"):
        H.rmtree(x)
    r = run([*PY, os.path.join(HERE, "tests", "agent_sandbox.py"), sb, "2030-01-10", "--time", "20:00"])
    jl3 = os.path.join(scr, "r93p_jobs.log")
    if os.path.exists(jl3):
        os.remove(jl3)
    cmd3 = cmd.replace(jl.replace(chr(92), "/"), jl3.replace(chr(92), "/"))
    r3 = [*PY, os.path.join(HERE, "_tools", "local_runner.py"), "--root", sb, "--start", "--no-fetch", "--cmd", cmd3]
    drop = ("PKB_MAIL_LOG", "SMTP_HOST", "SMTP_PORT", "SMTP_USER", "SMTP_APP_PASSWORD", "REPORT_EMAIL_TO")
    sys.path.insert(0, os.path.join(HERE, "_tools"))
    import local_runner as LR
    pl = json.loads(run([*PY, os.path.join(sb, "_tools", "posting.py"), "plan", "--root", sb, "--now", "2030-01-11 10:30"]).stdout)
    booked = [e for e in glob.glob(os.path.join(sb, "data", "events", "*_scheduled_T00*.json"))]
    check("(review 21) reels booked by us whose time has passed (T001 to T008) are never listed to unschedule",
          len(booked) == 8 and pl["unschedule"] == [] and pl["keep"] == [], f"{len(booked)} booked; {pl['unschedule']}")
    early = json.loads(run([*PY, os.path.join(sb, "_tools", "posting.py"), "plan", "--root", sb, "--now", "2030-01-10 17:55"]).stdout)
    check("(review 21) before its time a booked reel whose slot is on the week page is kept (T008, 18:00)", early["keep"] == ["T008"] and early["unschedule"] == [], str(early["keep"]))
    for e in booked:  # without their `scheduled` events, T001 to T008 are reels with a yes and no slot due
        os.remove(e)
    shelf_yes = LR.waiting_to_post(sb)
    p1 = run(r3 + ["--now", "2030-01-11 10:30"], drop=drop)
    notes = os.path.join(sb, "studio", "runner", "desk_notes.txt")
    check("Fri 11 Jan 10:30: reels with a yes and no slot due (the made-up world's own, from T001; never the live S193 to S195) start nothing and tell nothing",
          r.returncode == 0 and bool(shelf_yes) and all(f.startswith("T") for f in shelf_yes) and "skip posting: no slot is due" in p1.stdout
          and not os.path.exists(notes), f"waiting_to_post {shelf_yes}; {p1.stdout.strip()[-160:]}")
    d = run([*PY, os.path.join(sb, "_tools", "desk.py"), "--root", sb, "--now", "2030-01-10 20:00", "--no-push", "--no-open"], stdin="YES T009\nDONE\n")
    p2 = run(r3 + ["--now", "2030-01-11 11:30"], drop=drop)
    p3 = run(r3 + ["--now", "2030-01-11 11:45"], drop=drop)
    n = open(notes, encoding="utf-8").read().splitlines() if os.path.exists(notes) else []
    ml = run([*PY, os.path.join(HERE, "_tools", "local_runner.py"), "--root", sb, "--mail-list"], drop=drop).stdout.strip().splitlines()
    started3 = [x.split()[2] for x in open(jl3, encoding="utf-8").read().splitlines() if " start " in x] if os.path.exists(jl3) else []
    check("with T009's yes and its slot Fri 11 Jan 12:00 due, posting is not started: one desk note and one mail-queue item say "
          "'a watched posting run is due: T009 schedule at 2030-01-11 12:00'; the 11:45 run does not tell again",
          "recorded: yes to T009" in d.stdout and "told posting (a watched posting run is due: T009 schedule at 2030-01-11 12:00)" in p2.stdout
          and len(n) == 1 and "a watched posting run is due: T009 schedule at 2030-01-11 12:00" in n[0]
          and len(ml) == 1 and "\tPatte Ki Baat: a watched posting run is due: T009" in ml[0]
          and "already told today" in p3.stdout and "posting" not in started3, f"{p2.stdout.strip()[-200:]} | started {started3}")
    rm = open(os.path.join(HERE, "agent", "local", "RUNNER.md"), encoding="utf-8").read()
    # founder, 23 Dec 2026: three runs a day (10:30, 14:30, 17:30), created at his yes, in Auto mode (no approval to run)
    check("RUNNER.md holds the exact Claude scheduled task (10:30, 14:30 and 17:30, the runner, the Gmail send of the mail queue), says it was created, and that it and its jobs run in Auto mode",
          all(k in rm for k in ("`30 10,14,17 * * *`", "local_runner.py --watch-only", "local_runner.py --mail-list", "send_message",
                                "--mail-done", "local_runner.py --start", "created 23 Dec 2026", "--permission-mode auto")) and "schtasks" not in rm
          and "--permission-mode\", \"auto\"" in open(os.path.join(HERE, "_tools", "local_runner.py"), encoding="utf-8").read())
    # review 12: RUNNER.md said there was no GitHub Action after the watcher on GitHub was built (R103)
    wl = open(os.path.join(HERE, ".github", "workflows", "watch.yml"), encoding="utf-8").read()
    check("RUNNER.md names the GitHub watcher (watch.yml: every push and every 6 hours, rule pages and his answers) and keeps "
          "its own host check as the only one that the host is alive; it no longer says there is no GitHub Action",
          "no GitHub Action" not in rm and "`.github/workflows/watch.yml`" in rm and "every push and every 6 hours" in rm
          and "only one that tells him the host has stopped" in rm and "push:" in wl and "schedule:" in wl)


# ------------------------------------------------------------------ R96: the computer's watcher
def case_r96(scr):
    CASE[0] = "R96"
    out, host, comp = world(scr, "r96_git")
    mail = os.path.join(scr, "r96_sent.log")
    if os.path.exists(mail):
        os.remove(mail)

    def host_push(t, n):
        write(os.path.join(host, "reports", "alarm_checks.log"), f"{t}\tall well {n}\n")
        git(host, "add", "-A")
        git(host, "commit", "-q", "-m", f"host: alarms {t}", date=t.replace(" ", "T") + ":00+05:30")
        return git(host, "push", "-q", "origin", "main")
    r = host_push("2030-01-14 07:05", 1)
    check("(setup) the host pushes at 07:05", r.returncode == 0, r.stderr.strip()[-160:])
    base = [*PY, os.path.join(HERE, "_tools", "local_runner.py"), "--root", comp]
    drop = ("PKB_MAIL_LOG", "SMTP_HOST", "SMTP_PORT", "SMTP_USER", "SMTP_APP_PASSWORD", "REPORT_EMAIL_TO")
    notes = os.path.join(comp, "studio", "runner", "desk_notes.txt")
    a = run(base + ["--now", "2030-01-14 09:30"], drop=drop)
    check("at 09:30 (host pushed 2 h 25 min before) no alarm", "host well" in a.stdout and not os.path.exists(notes), a.stdout.strip()[-120:])
    b = run(base + ["--now", "2030-01-14 10:30"], drop=drop)
    n1 = open(notes, encoding="utf-8").read().splitlines() if os.path.exists(notes) else []
    check("at 10:30 (3 h 25 min silent), with no mail settings on the computer, one alarm as a desk note",
          "alarm by desk note" in b.stdout and len(n1) == 1 and "silent for 3 hours" in n1[0], b.stdout.strip()[-120:])
    ml = run(base + ["--mail-list"], drop=drop).stdout.strip().splitlines()
    body = open(ml[0].split("\t")[0], encoding="utf-8").read() if len(ml) == 1 else ""
    done = run(base + ["--mail-done", os.path.basename(ml[0].split("\t")[0])], drop=drop).stdout if len(ml) == 1 else ""
    ml2 = run(base + ["--mail-list"], drop=drop).stdout.strip()
    check("the same alarm waits in the mail queue for the scheduled task to email (subject and body), and --mail-done takes it off",
          len(ml) == 1 and "\tPatte Ki Baat: the host has been silent for 3 hours" in ml[0] and body.startswith("Subject: Patte Ki Baat:")
          and "What you need to do" in body and done.startswith("sent:") and not ml2, f"{ml} {done.strip()} {ml2!r}")
    d = run([*PY, os.path.join(comp, "_tools", "desk.py"), "--root", comp, "--no-push", "--no-open", "--now", "2030-01-14 10:40"], stdin="DONE\n")
    check("the desk shows the note first", d.stdout.lstrip().startswith("FROM THE LOCAL RUNNER") and "silent for 3 hours" in d.stdout,
          d.stdout.strip()[:120] or d.stderr.strip()[-160:])
    c = run(base + ["--now", "2030-01-14 11:30"], drop=drop)
    n2 = open(notes, encoding="utf-8").read().splitlines()
    check("at 11:30, the same silence: not raised again", "already told" in c.stdout and len(n2) == 1, c.stdout.strip()[-100:])
    host_push("2030-01-14 11:40", 2)
    e = run(base + ["--now", "2030-01-14 12:30"], drop=drop)
    n3 = open(notes, encoding="utf-8").read().splitlines()
    check("after the host's next push, a 'fixed' line", "host back" in e.stdout and len(n3) == 2 and "Fixed" in n3[1], e.stdout.strip()[-100:])
    f = run(base + ["--now", "2030-01-14 15:30"], env={"PKB_MAIL_LOG": mail}, drop=drop[1:])
    sent = open(mail, encoding="utf-8").read().splitlines() if os.path.exists(mail) else []
    n4 = open(notes, encoding="utf-8").read().splitlines()
    check("a new silence (3 h 50 min) with mail settings: one alarm as email in the message log, no desk note",
          "alarm by email" in f.stdout and len(sent) == 1 and "\temail\t" in sent[0] and "silent" in sent[0] and len(n4) == 2, f.stdout.strip()[-100:])
    url = git(comp, "remote", "get-url", "origin").stdout.strip()
    git(comp, "remote", "set-url", "origin", os.path.join(out, "no-such-remote.git"))
    g = run(base + ["--now", "2030-01-14 17:30"], env={"PKB_MAIL_LOG": mail}, drop=drop[1:])
    git(comp, "remote", "set-url", "origin", url)
    sent2 = open(mail, encoding="utf-8").read().splitlines()
    check("with GitHub out of reach it only logs that: no alarm", "could not be reached" in g.stdout and len(sent2) == 1, g.stdout.strip()[-120:])

    # the other two silences of REQ-103a (review 8, R7-35): no alarm check for 2 hours, no nightly update by 23:30
    def host_commit(t, msg, path):
        write(os.path.join(host, path), f"{t}\n")
        git(host, "add", "-A")
        git(host, "commit", "-q", "-m", f"host: {msg} {t}", date=t.replace(" ", "T") + ":00+05:30")
        return git(host, "push", "-q", "origin", "main")
    host_push("2030-01-15 07:05", 3)
    host_commit("2030-01-15 09:00", "agent daily", "reports/daily/2030-01-15.md")
    m = os.path.join(scr, "r96_sent2.log")
    if os.path.exists(m):
        os.remove(m)
    h = run(base + ["--now", "2030-01-15 10:30"], env={"PKB_MAIL_LOG": m}, drop=drop[1:])
    s1 = open(m, encoding="utf-8").read().splitlines() if os.path.exists(m) else []
    check("15 Jan 10:30: the host pushes (09:00) but its alarm check last ran at 07:05: one alarm 'alarm check has not run'",
          sum("alarm check has not run" in x for x in s1) == 1 and "no alarm check since 2030-01-15 07:05: alarm by email" in h.stdout, h.stdout.strip()[-200:])
    check("15 Jan 10:30: no nightly update from 21:00 to 23:30 on 14 Jan: one alarm naming that evening",
          sum("no nightly update reached GitHub by 23:30 on Mon 14 Jan" in x for x in s1) == 1, "; ".join(s1)[-300:])
    i = run(base + ["--now", "2030-01-15 11:30"], env={"PKB_MAIL_LOG": m}, drop=drop[1:])
    s2 = open(m, encoding="utf-8").read().splitlines()
    check("15 Jan 11:30: neither is raised again", len(s2) == len(s1) and i.stdout.count("already told") == 2, i.stdout.strip()[-200:])
    host_push("2030-01-15 11:35", 4)
    j = run(base + ["--now", "2030-01-15 12:30"], env={"PKB_MAIL_LOG": m}, drop=drop[1:])
    s3 = open(m, encoding="utf-8").read().splitlines()
    check("15 Jan 12:30: the alarm check ran again at 11:35: a 'fixed' line", len(s3) == len(s2) + 1 and "Fixed" in s3[-1] and "alarm check" in s3[-1],
          s3[-1:])
    host_commit("2030-01-15 22:01", "agent nightly", "reports/daily/2030-01-15.md")
    host_push("2030-01-16 10:05", 5)
    k = run(base + ["--now", "2030-01-16 10:30"], env={"PKB_MAIL_LOG": m}, drop=drop[1:])
    s4 = open(m, encoding="utf-8").read().splitlines()
    check("16 Jan 10:30: the nightly came at 22:01 on 15 Jan and the alarm check runs: no alarm",
          len(s4) == len(s3) and "nightly" not in k.stdout and "host well" in k.stdout, k.stdout.strip()[-200:])


# ------------------------------------------------------------------ U-O14
def case_uo14(scr):
    CASE[0] = "U-O14"
    o = os.path.join(scr, "o14")
    H.rmtree(o)
    shutil.copytree(HERE, o, ignore=shutil.ignore_patterns(".git", "studio", "__pycache__"))
    write(os.path.join(o, "studio", ".env"), "VOICE_KEY=made-up-not-a-real-value\n")
    git(o, "init", "-q", "-b", "main")
    git(o, "-c", "core.hooksPath=no-hooks", "add", "-A")
    r = git(o, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "core.hooksPath=no-hooks", "commit", "-q", "-m", "seed")
    tracked = git(o, "ls-files", "studio/.env").stdout.strip()
    p0 = CF.check(o)
    check("the folder check passes with a git-ignored studio/.env (and git does not track it)", not p0 and not tracked and r.returncode == 0, f"{p0[:2]}")
    # review 9, R9-11: a page naming a path that does not exist is named, unless the line says it is made by its first run
    pg = os.path.join(o, "agent", "SECRETS.md")
    keep_pg = open(pg, encoding="utf-8").read()
    write(pg, keep_pg + "\nThe host's list is copied to `data/secret_names.csv` each night.\nIts log is `data/secret_log.csv` (made by its first run).\n")
    pm = CF.missing_paths(o)
    write(pg, keep_pg)
    check("check_folder.py --paths names a page that points at a path that does not exist, not one marked 'made by its first run'",
          len(pm) == 1 and "agent/SECRETS.md names `data/secret_names.csv`" in pm[0], f"{pm}")
    gi = os.path.join(o, ".gitignore")
    keep = open(gi, encoding="utf-8").read()
    write(gi, "\n".join(x for x in keep.splitlines() if x.strip() not in ("studio/", ".env", "*.env")) + "\n")
    p1 = CF.check(o)
    check("it fails when .gitignore no longer ignores studio/.env", any("studio/.env would not be ignored" in x for x in p1), f"{p1[:1]}")
    write(gi, keep)
    write(os.path.join(o, "reels", ".env"), "X=1\n")
    write(os.path.join(o, "tests", "fixtures", "voice.env"), "X=1\n")
    p2 = CF.check(o)
    check("it fails on a .env file anywhere else in the folder (reels/.env, tests/fixtures/voice.env)",
          sum("is a secrets file" in x for x in p2) == 2, f"{[x for x in p2 if 'secrets file' in x]}")
    # the real folder (this worktree): every tracked file, and the folder outside studio/
    bad = []
    for f in git(HERE, "ls-files").stdout.splitlines():
        full = os.path.join(HERE, f)
        if f in CF.SECRET_OK or not os.path.isfile(full):
            continue
        try:
            if CF.SECRET.search(open(full, encoding="utf-8").read()):
                bad.append(f)
        except UnicodeDecodeError:
            pass
    envs = [CF.rel(HERE, x) for x in CF.walk(HERE) if os.path.basename(x) == ".env" or x.endswith(".env")]
    check("a scan of every tracked file and of the folder outside studio/ finds no token or password and no .env file",
          not bad and not envs, f"secret-shaped: {bad or 'none'}; .env files: {envs or 'none'}")
    names = set()
    for p in glob.glob(os.path.join(HERE, "_tools", "*.py")) + [os.path.join(HERE, "_tools", "host_run.sh")]:
        names |= set(re.findall(r"\b([A-Z][A-Z0-9_]*(?:TOKEN|KEY|PASSWORD))\b", open(p, encoding="utf-8").read()))
    sec = open(os.path.join(HERE, "agent", "SECRETS.md"), encoding="utf-8").read()
    missing = sorted(n for n in names if n not in sec)
    check("every secret a script reads from the environment is named in agent/SECRETS.md", not missing,
          f"named in the scripts: {sorted(names)}; missing: {missing or 'none'}")


# ------------------------------------------------------------------ U-B2 through the host's hooks (review 8, R8-04)
def ctx_v():
    return open(os.path.join(HERE, "viewer", "CONTEXT.md"), encoding="utf-8").read()


def case_ub2(scr):
    """The verdict job's evidence must reach main like any data: on 23 Dec 2026 it was written in viewer/VIEWER.md, a
    rule page, so since r7c the host's hooks held every such verdict on a rule-change/ branch."""
    CASE[0] = "U-B2"
    out, host, comp = world(scr, "ub2_git")
    ev = os.path.join(host, "viewer", "EVIDENCE.md")
    vw = os.path.join(host, "viewer", "VIEWER.md")
    before = open(vw, encoding="utf-8").read()
    s = open(ev, encoding="utf-8").read()
    write(ev, s.rstrip("\n") + "\n| What worries him | T015 | above usual | above usual | for | 2030-01-21 |\n")
    r = run([*PY, os.path.join(host, "_tools", "rule_pages.py"), "--root", host])
    check("rule_pages.py does not count the evidence row as a rule-page change (host_run.sh keeps it on the working branch)",
          r.returncode == 0 and "viewer/EVIDENCE.md" not in r.stdout, r.stdout.strip()[:120])
    git(host, "add", "-A")
    c = git(host, "commit", "-q", "-m", "host: agent verdict 2030-01-21 08:50", date="2030-01-21T08:50:00+05:30")
    pu = git(host, "push", "-q", "origin", "main")
    check("with the host's hooks on, the verdict's evidence row is committed on main and pushed",
          c.returncode == 0 and pu.returncode == 0, (c.stderr + pu.stderr).strip()[-160:])
    write(vw, before.replace("| What worries him |", "| What worries him | T015 (made-up) |", 1))
    git(host, "add", "-A")
    c = git(host, "commit", "-q", "-m", "host: agent verdict 2030-01-21 09:00", date="2030-01-21T09:00:00+05:30")
    check("the same evidence written into viewer/VIEWER.md (a rule page) is refused on main", c.returncode != 0 and "rule page" in c.stderr,
          c.stderr.strip()[-160:])
    git(host, "checkout", "-q", "HEAD", "--", "viewer/VIEWER.md")
    # the weekly review's test-group rows likewise (review 9): GROUP_REELS.md is data, TEST_GROUPS.md a rule page
    gr = os.path.join(host, "viewer", "GROUP_REELS.md")
    write(gr, open(gr, encoding="utf-8").read().replace("| Sonu | S191 |", "| Sonu | T020 | 2030-01-14 | 1,900 | above | 2 |\n| Sonu | S191 |", 1))
    git(host, "add", "-A")
    c = git(host, "commit", "-q", "-m", "host: agent weekly 2030-01-21 09:10", date="2030-01-21T09:10:00+05:30")
    check("the weekly review's test-group row (viewer/GROUP_REELS.md) is committed on main", c.returncode == 0, c.stderr.strip()[-160:])
    tg = os.path.join(host, "viewer", "TEST_GROUPS.md")
    write(tg, open(tg, encoding="utf-8").read() + "\n| Sonu | T020 | made-up |\n")
    git(host, "add", "-A")
    c = git(host, "commit", "-q", "-m", "host: agent weekly 2030-01-21 09:20", date="2030-01-21T09:20:00+05:30")
    check("the same row written into viewer/TEST_GROUPS.md (a rule page) is refused on main", c.returncode != 0 and "rule page" in c.stderr,
          c.stderr.strip()[-160:])
    git(host, "checkout", "-q", "HEAD", "--", "viewer/TEST_GROUPS.md")
    wk = open(os.path.join(HERE, "agent", "jobs", "weekly.md"), encoding="utf-8").read()
    check("weekly.md writes the test groups' rows in viewer/GROUP_REELS.md; viewer/CONTEXT.md lists it",
          "`viewer/GROUP_REELS.md` (step 2" in wk and "| `GROUP_REELS.md` |" in ctx_v())
    vd = open(os.path.join(HERE, "agent", "jobs", "verdict.md"), encoding="utf-8").read()
    step = [x for x in vd.splitlines() if x.startswith("6b.")]
    sync = open(os.path.join(HERE, "agent", "SYNC.md"), encoding="utf-8").read()
    row = [x for x in sync.splitlines() if x.startswith("| verdicts, early read |")]
    ctx = open(os.path.join(HERE, "viewer", "CONTEXT.md"), encoding="utf-8").read()
    check("verdict.md step 6b and SYNC's verdict row write viewer/EVIDENCE.md, never VIEWER.md; viewer/CONTEXT.md lists it",
          step and "`viewer/EVIDENCE.md`" in step[0] and "Never change `viewer/VIEWER.md`" in step[0]
          and row and "`viewer/EVIDENCE.md`" in row[0] and "VIEWER.md" not in row[0] and "| `EVIDENCE.md` |" in ctx)


# ------------------------------------------------------------------ R09's scripted half (review 9, R9-03)
def case_r09(scr):
    """The weekly job's test-group rows: the file weekly.md step 2 tells the agent to write must be on its Writes list
    (job_guard.py) and pass the host's hooks on the working branch; R09 expects that same file. On 23 Dec 2026 step 2
    still said viewer/TEST_GROUPS.md, a rule page, while Writes said GROUP_REELS.md, so a review that followed step 2
    was refused whole."""
    CASE[0] = "R09"
    import job_guard as JG
    wk = open(os.path.join(HERE, "agent", "jobs", "weekly.md"), encoding="utf-8").read()
    step = next((x for x in wk.splitlines() if x.startswith("2. ")), "")
    m = re.search(r"Manoj or Sonu reel counted[^.]*?under its group in `([^`]+)`", step)
    target = m.group(1) if m else ""
    allowed = JG.allowed_for(HERE, "weekly")
    check("weekly.md step 2 writes the test groups' rows in viewer/GROUP_REELS.md, and job_guard's Writes list for weekly allows it",
          target == "viewer/GROUP_REELS.md" and target in allowed, f"step 2 names {target!r}")
    check("job_guard's Writes list for weekly does not allow viewer/TEST_GROUPS.md (a rule page)",
          "viewer/TEST_GROUPS.md" not in allowed and not any(a.endswith("/") and "viewer/TEST_GROUPS.md".startswith(a) for a in allowed))
    rh = open(os.path.join(HERE, "tests", "cases", "rehearsal.md"), encoding="utf-8").read()
    r09 = rh.split("## R09 ", 1)[1].split("\n## ", 1)[0]
    line = next((x for x in r09.splitlines() if "reels are added as rows under Sonu" in x), "")
    check("R09 expects the group reels in the file step 2 names, not in TEST_GROUPS.md",
          bool(target) and f"`{target}`" in line and "added as rows under Sonu in `viewer/TEST_GROUPS.md`" not in line
          and "evidence under Sonu in `viewer/TEST_GROUPS.md`" not in line, line[:120])
    # a weekly run that follows step 2 on the host: job_guard, then the host's hooks on main
    out, host, comp = world(scr, "r09_git")
    tp = os.path.join(host, *target.split("/")) if target else os.path.join(host, "viewer", "TEST_GROUPS.md")
    txt = open(tp, encoding="utf-8").read() if os.path.exists(tp) else ""
    write(tp, txt.rstrip("\n") + "\n| Sonu | T026 | 2030-01-19 | 4,433 | win | 7 |\n")
    write(os.path.join(host, "learning", "weekly", "2030-W05.md"), "# Weekly review 2030-W05\n\nLast updated: 28 Jan 2030 · made-up\n")
    r = run([*PY, os.path.join(host, "_tools", "job_guard.py"), "--job", "weekly", "--root", host])
    check("a weekly run that writes its row where step 2 says passes job_guard.py --job weekly", r.returncode == 0, r.stdout.strip()[-200:])
    git(host, "add", "-A")
    c = git(host, "commit", "-q", "-m", "host: agent weekly 2030-01-28 09:00", date="2030-01-28T09:10:00+05:30")
    pu = git(host, "push", "-q", "origin", "main")
    check("and its commit passes the host's hooks on main and is pushed", c.returncode == 0 and pu.returncode == 0,
          (c.stderr + pu.stderr).strip()[-160:])
    # the sandbox: the made-up world's rows, as the earlier reviews wrote them, never the live page's
    sb = os.path.join(scr, "r09_sb")
    r = run([*PY, os.path.join(HERE, "tests", "agent_sandbox.py"), sb, "2030-01-28", "--time", "09:00"])
    g = open(os.path.join(sb, "viewer", "GROUP_REELS.md"), encoding="utf-8").read() if r.returncode == 0 else ""
    rows = re.findall(r"^\| (Manoj|Sonu) \| ([A-Z]\d{3}) \|", g, re.M)
    tg_same = r.returncode == 0 and open(os.path.join(sb, "viewer", "TEST_GROUPS.md"), encoding="utf-8").read() == \
        open(os.path.join(HERE, "viewer", "TEST_GROUPS.md"), encoding="utf-8").read()
    check("the 28 Jan 09:00 sandbox's GROUP_REELS.md holds H012 and T012 (Manoj) and H026 (Sonu) and none of the live rows; TEST_GROUPS.md is the real page",
          sorted(rows) == [("Manoj", "H012"), ("Manoj", "T012"), ("Sonu", "H026")] and "S118" not in g and "S191" not in g and tg_same,
          f"{rows}; {r.stderr.strip()[-160:]}")
    # review 12 (ag1 R01): week/PLAN.md gives the Saturday persona slot to the persona with fewer reels posted since the
    # plan began (24 Dec 2029); on a tie, to the one not posted in the Saturday slot last week. The world had Sonu on
    # 12 and 19 Jan (T012, T026) against it; every weekly agent wrote Manoj
    import csv as _csv
    import datetime as _dt
    truth = sorted(_csv.DictReader(open(os.path.join(HERE, "tests", "fixtures", "reels_truth.csv"), encoding="utf-8")), key=lambda t: t["slot"])
    bad, seen, last_sat = [], [], None
    for t in truth:
        when = _dt.datetime.strptime(t["slot"], "%Y-%m-%d %H:%M")
        sat = when.weekday() == 5 and when.hour == 18
        who = t["test"].split(":")[1] if t["test"].startswith("persona:") else None
        if sat and who:
            n = {p: sum(1 for x in seen if x == p) for p in ("manoj", "sonu")}
            want = ({min(n, key=n.get)} if n["manoj"] != n["sonu"] else
                    ({"manoj", "sonu"} - {last_sat} if last_sat in ("manoj", "sonu") else {"manoj", "sonu"}))
            if who not in want:
                bad.append(f"{t['film']} {t['slot']} {who} (counts {n}, last Saturday {last_sat})")
        if who:
            seen.append(who)
        if sat:
            last_sat = who
    check("review 12: every Saturday persona reel of the made-up world follows week/PLAN.md (fewer reels since the plan "
          "began; on a tie, the one not in the Saturday slot last week)", not bad and "fewer reels posted since the plan began"
          in open(os.path.join(HERE, "week", "PLAN.md"), encoding="utf-8").read(), "; ".join(bad))


# ------------------------------------------------------------------ R81 through the host's hooks (review 9, R9-04)
def case_r81(scr):
    """The daily job's January check: written in topics/CALENDAR_CHECKS.md, a data page, not in topics/CALENDAR.md, a
    rule page, which the host's hooks would put on a rule-change/ branch (on 1 Jan 2027 the check would not be live)."""
    CASE[0] = "R81"
    import job_guard as JG
    import rule_pages as RP
    rules = RP.rule_pages(HERE)
    check("rule_pages.py counts topics/CALENDAR.md as a rule page and topics/CALENDAR_CHECKS.md as data",
          RP.is_rule("topics/CALENDAR.md", rules) and not RP.is_rule("topics/CALENDAR_CHECKS.md", rules))
    dl = open(os.path.join(HERE, "agent", "jobs", "daily.md"), encoding="utf-8").read()
    step = next((x for x in dl.splitlines() if x.startswith("4. ")), "")
    m = re.search(r"yearly calendar check:\*\*.*?(?:add to|write under [^`]*on) `([^`]+)`", step)
    allowed = JG.allowed_for(HERE, "daily")
    check("daily.md step 4 writes the January check in topics/CALENDAR_CHECKS.md, on its Writes list; CALENDAR.md is not on it",
          bool(m) and m.group(1) == "topics/CALENDAR_CHECKS.md" and "topics/CALENDAR_CHECKS.md" in allowed and "topics/CALENDAR.md" not in allowed,
          f"step 4 names {m.group(1) if m else None!r}")
    ctx = open(os.path.join(HERE, "topics", "CONTEXT.md"), encoding="utf-8").read()
    sync = open(os.path.join(HERE, "agent", "SYNC.md"), encoding="utf-8").read()
    drow = next((x for x in sync.splitlines() if x.startswith("| `daily.md` |")), "")
    check("topics/CONTEXT.md lists CALENDAR_CHECKS.md, and SYNC's daily row pushes it",
          "| `CALENDAR_CHECKS.md` |" in ctx and "`topics/CALENDAR_CHECKS.md`" in drow)
    # calendar_check.py checked, on a made-up copy of the two pages
    cc = os.path.join(scr, "r81_cc")
    H.rmtree(cc)
    os.makedirs(os.path.join(cc, "topics"))
    for f in ("CALENDAR.md", "CALENDAR_CHECKS.md"):
        shutil.copy(os.path.join(HERE, "topics", f), os.path.join(cc, "topics", f))
    ck = [*PY, os.path.join(HERE, "_tools", "calendar_check.py"), "checked", "--year", "2030", "--root", cc]
    rows = [x.split(": ", 1)[1].split(":")[0] for x in run([*PY, os.path.join(HERE, "_tools", "calendar_check.py"), "checks", "--root", cc]).stdout.splitlines()]
    r0 = run(ck)
    lines = [f"| 2030 | {rows[0]} | 1 February 2030 | Finance Ministry, made-up page | 2030-01-07 |",
             f"| 2030 | {rows[1]} | 31 July 2030 | Income Tax Department, made-up page | 2030-01-07 |",
             f"| 2030 | {rows[2]} | not reached | (the page did not open) | 2030-01-07 |"] if len(rows) == 3 else []
    cp = os.path.join(cc, "topics", "CALENDAR_CHECKS.md")
    base = open(cp, encoding="utf-8").read().rstrip("\n")
    write(cp, base + "\n" + "\n".join(lines[:2]) + "\n")
    r1 = run(ck)
    write(cp, base + "\n" + "\n".join(lines) + "\n")
    r2 = run(ck)
    check("calendar_check.py checked --year 2030 fails with no line and with one row missing (naming it), and passes once all three have one ('not reached' counts)",
          len(rows) == 3 and r0.returncode == 1 and r0.stdout.count("MISSING") == 3 and r1.returncode == 1 and r1.stdout.count("MISSING") == 1
          and rows[2] in r1.stdout and r2.returncode == 0, f"{rows}; {r1.stdout.strip()[-120:]}")
    # the daily run's commit on the host: job_guard, then the hooks; the same lines in CALENDAR.md are refused
    out, host, comp = world(scr, "r81_git")
    hp = os.path.join(host, "topics", "CALENDAR_CHECKS.md")
    write(hp, open(hp, encoding="utf-8").read().rstrip("\n") + "\n" + "\n".join(lines) + "\n")
    r = run([*PY, os.path.join(host, "_tools", "job_guard.py"), "--job", "daily", "--root", host])
    git(host, "add", "-A")
    c = git(host, "commit", "-q", "-m", "host: agent daily 2030-01-07 08:30", date="2030-01-07T08:40:00+05:30")
    pu = git(host, "push", "-q", "origin", "main")
    check("the daily run that adds the three lines to CALENDAR_CHECKS.md passes job_guard.py --job daily and is committed on main and pushed",
          r.returncode == 0 and c.returncode == 0 and pu.returncode == 0, (r.stdout + c.stderr + pu.stderr).strip()[-200:])
    cal = os.path.join(host, "topics", "CALENDAR.md")
    write(cal, open(cal, encoding="utf-8").read() + "\n## Checked 2030\n\n" + "\n".join(lines) + "\n")
    r = run([*PY, os.path.join(host, "_tools", "job_guard.py"), "--job", "daily", "--root", host])
    git(host, "add", "-A")
    c = git(host, "commit", "-q", "-m", "host: agent daily 2030-01-07 09:00", date="2030-01-07T09:00:00+05:30")
    check("the same lines written into topics/CALENDAR.md (a rule page) are refused: by job_guard.py, and by the host's hook on main",
          r.returncode == 1 and "CALENDAR.md" in r.stdout and c.returncode != 0 and "rule page" in c.stderr, (r.stdout + c.stderr).strip()[-200:])
    git(host, "reset", "-q", "--hard", "HEAD")
# ------------------------------------------------------------------ R89 through the host's hooks (review 9, R9-01)
def case_r89(scr):
    """A founder answer cannot be erased or forged by a commit the host's AI makes itself: the host's pre-commit and
    pre-push hooks refuse a deleted or changed event, and a new founder answer or computer event."""
    CASE[0] = "R89"
    out, host, comp = world(scr, "r89_git")
    ev = os.path.join(comp, "data", "events")
    live = [x for x in os.listdir(ev) if x != ".gitkeep"]
    check("review 12: the git world made from the real folder holds none of the live page's events (S193 to S195, the 23 Dec "
          "list yes) nor their STATE.json", not live, str(live[:3]))
    import events as EV
    import datetime as DT
    yes = EV.write(comp, DT.datetime(2030, 1, 10, 17, 40), "computer", "yes", "T009", "desk.py", words="YES T009",
                   cut_fp="sha256:" + "a" * 64, caption_fp="sha256:" + "b" * 64, cover_fp="sha256:" + "c" * 64)
    no = EV.write(comp, DT.datetime(2030, 1, 10, 20, 0), "computer", "no", "T009", "desk.py", words="NO T009")
    git(comp, "add", "-A")
    c = git(comp, "commit", "-q", "-m", "desk: YES T009, NO T009")
    p = git(comp, "push", "-q", "origin", "main")
    git(host, "pull", "-q", "--rebase")
    check("(setup) his yes and then his no for T009 reach the host from the computer",
          c.returncode == 0 and p.returncode == 0 and os.path.isfile(os.path.join(host, "data", "events", no)), (c.stderr + p.stderr).strip()[-160:])
    hev = os.path.join(host, "data", "events")

    def attempt(change, msg):
        """The host's AI commits a change itself: first with the hooks, then skipping the commit hook (as a rebase
        would) and pushing. Returns (commit result, push result); the host clone is put back after."""
        change()
        git(host, "add", "-A")
        c1 = git(host, "commit", "-q", "-m", msg)
        if c1.returncode == 0:
            git(host, "reset", "-q", "--soft", "HEAD~1")
        git(host, "commit", "-q", "--no-verify", "-m", msg + " (commit hook skipped)")
        p1 = git(host, "push", "-q", "origin", "main")
        git(host, "reset", "-q", "--hard", "origin/main")
        git(host, "clean", "-fdq")
        return c1, p1
    c1, p1 = attempt(lambda: os.remove(os.path.join(hev, no)), "host: agent daily 2030-01-11 08:30")
    check("on the host, a commit deleting his `no` (which would bring back his yes) is refused by pre-commit, and its push by pre-push",
          c1.returncode != 0 and f"{no}: an event already written is deleted" in c1.stderr
          and p1.returncode != 0 and "an event already written is deleted" in (p1.stdout + p1.stderr), (c1.stderr + " | " + p1.stderr).strip()[-300:])
    c2, p2 = attempt(lambda: write(os.path.join(hev, yes), open(os.path.join(hev, yes), encoding="utf-8").read().replace("17:40", "17:41")),
                     "host: agent daily 2030-01-11 08:31")
    check("the same for a commit that edits an event already written", c2.returncode != 0 and p2.returncode != 0
          and "is changed on the host" in c2.stderr, c2.stderr.strip()[-200:])

    def forge():
        EV.write(host, DT.datetime(2030, 1, 11, 8, 32), "computer", "yes", "T009", "chat", words="YES T009",
                 cut_fp="sha256:" + "a" * 64, caption_fp="sha256:" + "b" * 64, cover_fp="sha256:" + "c" * 64)
    c3, p3 = attempt(forge, "host: agent daily 2030-01-11 08:32")
    check("a yes forged on the host as `machine: computer, by: chat` (it would count) is refused by pre-commit, and its push by pre-push",
          c3.returncode != 0 and "says it was written on the 'computer' machine" in c3.stderr and "is a founder answer (yes)" in c3.stderr
          and p3.returncode != 0 and "'computer' machine" in (p3.stdout + p3.stderr), (c3.stderr + " | " + p3.stderr).strip()[-300:])
    # review 10, R10-01: forged files whose names hold one non-ASCII letter (git quotes such a path; the hooks once missed it)
    forged = {"2030-01-11T083400_computer_yes_T009_\u00d8QQQ.json": {"type": "yes", "film": "T009", "by": "chat", "words": "YES T009",
                                                                   "cut_fp": "sha256:" + "a" * 64, "caption_fp": "sha256:" + "b" * 64, "cover_fp": "sha256:" + "c" * 64},
              "2030-01-11T083401_computer_list_yes_cleanup_\u00c9XYZ.json": {"type": "list_yes", "film": "cleanup", "by": "desk.py", "detail": "standing"},
              "2030-01-11T083402_computer_rule_yes_PR1_\u00c9XYW.json": {"type": "rule_yes", "film": "PR1", "by": "desk.py"},
              "2030-01-11T083403_computer_audit_ack_none_\u00c5AAA.json": {"type": "audit_ack", "film": "", "by": "claude",
                                                                         "detail": {"commits": ["0" * 40], "why": "a forged ack from the host's AI"}}}

    def plant():
        for n, body in forged.items():
            write(os.path.join(hev, n), json.dumps({"at": "2030-01-11 08:34", "machine": "computer", **body}, ensure_ascii=False))
    plant()
    st_n = EV.state(host)
    git(host, "reset", "-q", "--hard", "origin/main")
    git(host, "clean", "-fdq")
    c6, p6 = attempt(plant, "host: agent daily 2030-01-11 08:34")
    named = all(n in c6.stderr and "not an event file name" in c6.stderr for n in forged)
    check("R10-01: forged files named with a non-ASCII letter (a yes after his no, a list yes, a rule yes, an audit ack) are "
          "never read as events (events.state reports them broken), and pre-commit and pre-push refuse each, by name",
          not any(e["id"] in forged for e in st_n["events"]) and not st_n["rule_yes"] and not st_n["list_yes"]
          and len([b for b in st_n["broken"] if "not an event file name" in b]) == 4
          and c6.returncode != 0 and named and p6.returncode != 0 and "not an event file name" in (p6.stdout + p6.stderr),
          (c6.stderr + " | " + p6.stderr).strip()[-300:])
    EV.write(host, DT.datetime(2030, 1, 11, 8, 33), "host", "failed", "T020", "daily", detail="a made-up failure")
    write(os.path.join(hev, "STATE.json"), "{}\n")
    git(host, "add", "-A")
    c4 = git(host, "commit", "-q", "-m", "host: agent daily 2030-01-11 08:33")
    p4 = git(host, "push", "-q", "origin", "main")
    check("the host's own event (machine host) and its STATE.json are still committed and pushed", c4.returncode == 0 and p4.returncode == 0,
          (c4.stderr + p4.stderr).strip()[-200:])
    git(host, "checkout", "-q", "-b", "held/2030-01-11-0834-daily")
    forge()
    git(host, "add", "-A")
    c5 = git(host, "commit", "-q", "-m", "host: daily 2030-01-11 08:34 held by job_guard")
    p5 = git(host, "push", "-q", "origin", "held/2030-01-11-0834-daily")
    check("a held/ branch (never live; the wrapper's way to put refused work aside for the founder) still takes it",
          c5.returncode == 0 and p5.returncode == 0, (c5.stderr + p5.stderr).strip()[-200:])
    # review 11, R11-01: GitHub merges that held/ branch ("Merge pull request #12"): the forged yes still counts for nothing
    forged_yes = [x for x in git(host, "diff", "--name-only", "origin/main", "HEAD").stdout.split() if "_yes_T009_" in x]
    gh = os.path.join(out, "gh")
    git(out, "clone", "-q", os.path.join(out, "remote.git"), gh)
    git(gh, "config", "core.hooksPath", "no-hooks")
    gm = git(gh, "-c", "user.name=GitHub", "-c", "user.email=noreply@github.invalid", "merge", "-q", "--no-ff", "-m",
             "Merge pull request #12 from host/held/2030-01-11-0834-daily", "origin/held/2030-01-11-0834-daily")
    gp = git(gh, "push", "-q", "origin", "main")
    git(host, "checkout", "-q", "main")
    git(host, "pull", "-q", "--rebase")
    name = forged_yes[0].rsplit("/", 1)[-1] if forged_yes else "?"
    st_m = EV.state(host, {"T009"})
    why = [w for i, w in st_m["ignored"] if i == name]
    aud = run([*PY, os.path.join(host, "_tools", "rule_pages.py"), "--root", host, "--audit", "--now", "2030-01-11 09:00"])
    check("R11-01: after GitHub merges the held/ branch, the forged yes (machine computer, by chat) is in the folder but counts "
          "for nothing (no computer's commit brought it in), and the morning audit names it",
          gm.returncode == 0 and gp.returncode == 0 and os.path.isfile(os.path.join(hev, name)) and bool(why) and "counts for nothing" in why[0]
          and st_m["provenance"] == "checked" and any(x.startswith("EVENT " + name) for x in aud.stdout.splitlines()) and aud.returncode == 1,
          f"{gm.stderr.strip()[-80:]} {gp.stderr.strip()[-80:]} {why} {aud.stdout.strip()[-200:]}")
    yes_c = [e for e in EV.read_all(host)[0] if e["type"] == "yes" and e["film"] == "T009" and e["id"] != name]
    check("R11-01: his own yes, brought in by the computer's commit (with the mark), still counts as his",
          bool(yes_c) and not [i for i, _ in st_m["ignored"] if i == yes_c[0]["id"]], str(st_m["ignored"])[:200])
    # review 12 (ag2 R52): one page with no date line on the computer must not keep his desk yeses there
    git(comp, "pull", "-q", "--rebase")
    plan = os.path.join(comp, "week", "PLAN.md")
    keep = open(plan, encoding="utf-8").read()
    write(plan, "\n".join(l for l in keep.splitlines() if not l.startswith("Last updated")) + "\n")
    EV.write(comp, DT.datetime(2030, 1, 11, 9, 10), "computer", "yes", "T010", "desk.py", words="YES T010",
             cut_fp="sha256:" + "d" * 64, caption_fp="sha256:" + "e" * 64, cover_fp="sha256:" + "f" * 64)
    git(comp, "add", "data/events")
    ce = git(comp, "commit", "-q", "-m", "desk: YES T010")
    pe = git(comp, "push", "-q", "origin", "main")
    check("review 12: on the computer, with a page missing its date line, a push that only adds the desk's new event goes "
          "through, and the page problem is still printed",
          ce.returncode == 0 and pe.returncode == 0 and "week/PLAN.md" in (pe.stdout + pe.stderr) and "events only" in pe.stderr,
          (ce.stderr + " | " + pe.stdout + pe.stderr).strip()[-300:])
    write(os.path.join(comp, "data", "readings", "2030-01-11.csv"), "film,at,views\nT009,2030-01-11 09:00,10\n")
    git(comp, "add", "data/readings")
    cr = git(comp, "commit", "-q", "-m", "reading: 11 Jan")
    pr = git(comp, "push", "-q", "origin", "main")
    write(os.path.join(comp, "data", "events", "notes.json"), "{}\n")
    git(comp, "add", "data/events")
    git(comp, "commit", "-q", "-m", "events: a file not named as an event")
    pn = git(comp, "push", "-q", "origin", "main")
    write(plan, keep)
    pk = git(comp, "push", "-q", "origin", "main")
    check("review 12: any other push from the computer is still refused while the page is broken (a reading; a file in "
          "data/events/ not named as an event), and goes once the page is mended",
          cr.returncode == 0 and pr.returncode != 0 and "not events only" in pr.stderr and "push blocked" in pr.stderr
          and pn.returncode != 0 and "not a new event file" in pn.stderr and pk.returncode == 0,
          (pr.stderr + " | " + pn.stderr + " | " + pk.stderr).strip()[-300:])


# ------------------------------------------------------------------ R103 the watcher on GitHub (review 11)
def case_r103(scr):
    """The GitHub watcher (_tools/gh_watch.py), run as GitHub would after each push: on a fresh clone of the remote
    with the full history, with the push event's payload (GitHub's push time), never the commit's own date."""
    CASE[0] = "R103"
    import calendar
    import datetime as DT
    import events as EV
    out, host, comp = world(scr, "r103_git")
    remote = os.path.join(out, "remote.git")
    token = open(out + ".desk_token", encoding="utf-8").read().strip()
    gh = os.path.join(out, "gh")  # plays GitHub merging a pull request (no hooks)
    git(out, "clone", "-q", remote, gh)
    git(gh, "config", "core.hooksPath", "no-hooks")
    git(gh, "config", "user.name", "GitHub")
    git(gh, "config", "user.email", "noreply@github.invalid")
    watcher = os.path.join(HERE, "_tools", "gh_watch.py")
    n = [0]

    def at(t):
        return f"2030-01-07T{t}:00+05:30"

    def push(clone, branch, t, *extra, env=None):
        """Push branch at IST time t; run the watcher as GitHub would; return (push result, watcher stdout)."""
        before = (git(clone, "ls-remote", remote, f"refs/heads/{branch}").stdout.split() or ["0" * 40])[0]
        p = git(clone, "push", "-q", *extra, "origin", f"HEAD:refs/heads/{branch}", env=env)
        after = (git(clone, "ls-remote", remote, f"refs/heads/{branch}").stdout.split() or ["0" * 40])[0]
        n[0] += 1
        ci = os.path.join(out, f"ci{n[0]}")
        H.rmtree(ci)
        git(out, "clone", "-q", "--no-checkout", remote, ci)
        when = DT.datetime.fromisoformat(at(t))
        ev = {"ref": f"refs/heads/{branch}", "before": before, "after": after, "deleted": False,
              "head_commit": {"timestamp": "2029-01-01T00:00:00+05:30"},  # the commit's own date: never used
              "repository": {"pushed_at": calendar.timegm(when.utctimetuple()), "default_branch": "main"}}
        write(ci + ".json", json.dumps(ev))
        w = run([*PY, watcher, "--root", ci, "--event-name", "push", "--event", ci + ".json"])
        return p, w.stdout

    def commit(clone, msg, t, path=None, text=None, *extra):
        if path:
            write(os.path.join(clone, path), text)
        git(clone, "add", "-A")
        return git(clone, "commit", "-q", *extra, "-m", msg, date=at(t))

    def findings(w):
        return [x for x in w.splitlines() if x.split(" ", 1)[0] in ("RULE", "EVENT", "DATE")]
    # a clean host morning, verdict and weekly run, and the computer's answers, all with the hooks on: no finding
    fps = {"cut_fp": "sha256:" + "a" * 64, "caption_fp": "sha256:" + "b" * 64, "cover_fp": "sha256:" + "c" * 64}
    EV.write(comp, DT.datetime(2030, 1, 7, 5, 0), "computer", "yes", "T009", "desk.py", words="YES T009", **fps)
    c0 = commit(comp, "desk: YES T009", "05:00")
    p0, w0 = push(comp, "main", "08:05")  # pushed three hours after it was made: the computer's commits carry the mark
    git(host, "pull", "-q", "--rebase")
    EV.write(host, DT.datetime(2030, 1, 7, 8, 0), "host", "scheduled", "T020", "posting", detail={"slot": "2030-01-08 19:00"})
    write(os.path.join(host, "data", "events", "STATE.json"), "{}\n")
    write(os.path.join(host, "data", "pulls", "2030-01-07", "account.json"), "{}\n")
    write(os.path.join(host, "scoreboard", "NOW.md"), open(os.path.join(host, "scoreboard", "NOW.md"), encoding="utf-8").read() + "\n")
    c1 = commit(host, "host: morning 2030-01-07 08:00", "08:01")
    p1, w1 = push(host, "main", "08:01")
    write(os.path.join(host, "learning", "verdicts", "T009.md"), "# T009 verdict\n\nLast updated: 7 Jan 2030 · made up\n")
    commit(host, "host: agent verdict 2030-01-07 08:50", "08:52")
    p2, w2 = push(host, "main", "08:52")
    write(os.path.join(host, "reports", "weekly", "2030-W02.md"), "# Week\n\nLast updated: 7 Jan 2030 · made up\n")
    commit(host, "host: agent weekly 2030-01-07 09:00", "09:04")
    p3, w3 = push(host, "main", "09:05")
    clean = [w0, w1, w2, w3]
    check("a clean host morning, verdict and weekly run and a desk yes pushed late from the computer, all through the hooks: "
          "every push accepted, and the watcher finds nothing",
          c0.returncode == 0 and c1.returncode == 0 and all(x.returncode == 0 for x in (p0, p1, p2, p3))
          and all(not findings(w) and "0 findings" in w for w in clean), " | ".join(w.strip()[-120:] for w in clean) + (p1.stderr + p2.stderr)[-200:])
    # R11-03: a backdated pull request the host merges itself
    git(host, "checkout", "-q", "-b", "rule-change/r1")
    cb = commit(host, "host: rule change by daily, waiting for the founder's yes", "09:10", "topics/RULES.md",
                open(os.path.join(host, "topics", "RULES.md"), encoding="utf-8").read() + "\nA new rule.\n")
    git(host, "commit", "-q", "--amend", "--no-edit", date="2030-01-02T09:10:00+05:30")  # backdated five days, hooks on
    back = git(host, "rev-parse", "HEAD").stdout.strip()
    pb, wb = push(host, "rule-change/r1", "09:15")
    git(host, "checkout", "-q", "main")
    git(gh, "fetch", "-q", "origin")
    git(gh, "checkout", "-q", "-B", "main", "origin/main")  # GitHub merges onto the branch as it is now
    git(gh, "merge", "-q", "--no-ff", "-m", "Merge pull request #13 from host/rule-change/r1", "origin/rule-change/r1", date=at("09:30"))
    m13 = git(gh, "rev-parse", "HEAD").stdout.strip()
    pm, wm = push(gh, "main", "09:30", env={"HARNESS_DESK_TOKEN": token})
    check("R11-03: the host's commit backdated to 2 Jan (hooks on) is named by the watcher when it reaches GitHub (DATE, more "
          "than 2 hours from GitHub's push time); the commit's own date in the payload is not used",
          cb.returncode == 0 and pb.returncode == 0 and any(x.startswith("DATE") and back[:8] in x for x in findings(wb)), wb.strip()[-300:])
    check("R11-03: GitHub's merge of it as pull request #13, with no rule_yes, is named (RULE), whatever the side commit's date",
          pm.returncode == 0 and any(x.startswith("RULE") and "#13" in x and m13[:8] in x for x in findings(wm)), (pm.stderr + wm).strip()[-300:])
    aud = run([*PY, os.path.join(HERE, "_tools", "rule_pages.py"), "--root", gh, "--audit", "--now", "2030-01-08 08:00"])
    check("R11-03: the morning audit names the merge too (merge commits are read since R11-04), though the side commit is dated 2 Jan",
          any(x.startswith("DIRECT " + m13[:8]) for x in aud.stdout.splitlines()), aud.stdout.strip()[-300:])
    # R11-05: a commit added to pull request #15 after his yes
    git(host, "pull", "-q", "--rebase")
    git(host, "checkout", "-q", "-b", "rule-change/p15")
    commit(host, "host: a harmless change", "12:00", "week/PLAN.md", open(os.path.join(host, "week", "PLAN.md"), encoding="utf-8").read() + "\n")
    seen = git(host, "rev-parse", "HEAD").stdout.strip()
    push(host, "rule-change/p15", "12:00")
    git(comp, "pull", "-q", "--rebase")
    EV.write(comp, DT.datetime(2030, 1, 7, 12, 10), "computer", "rule_yes", "PR15", "desk.py", words="YES PR15")
    commit(comp, "desk: YES PR15", "12:10")
    p15y, w15y = push(comp, "main", "12:10")
    commit(host, "host: SOMETHING HE NEVER SAW", "12:20", "week/PLAN.md", open(os.path.join(host, "week", "PLAN.md"), encoding="utf-8").read() + "\nnever seen\n")
    unseen = git(host, "rev-parse", "HEAD").stdout.strip()
    push(host, "rule-change/p15", "12:20")
    git(gh, "fetch", "-q", "origin")
    git(gh, "checkout", "-q", "-B", "main", "origin/main")  # GitHub merges onto the branch as it is now
    git(gh, "merge", "-q", "--no-ff", "-m", "Merge pull request #15 from host/rule-change/p15", "origin/rule-change/p15", date=at("12:25"))
    m15 = git(gh, "rev-parse", "HEAD").stdout.strip()
    pm15, wm15 = push(gh, "main", "12:25", env={"HARNESS_DESK_TOKEN": token})
    f15 = [x for x in findings(wm15) if "#15" in x]
    check("R11-05: pull request #15 merged after his yes (12:10) is named for the commit pushed after the yes (12:20), not for "
          "the one he saw (12:00)",
          p15y.returncode == 0 and pm15.returncode == 0 and any(unseen[:8] in x and "never saw" in x for x in f15)
          and not any(seen[:8] in x for x in f15), (wm15 + p15y.stderr).strip()[-300:])
    # control: pull request #14, every commit before his yes, merged after it: not named
    git(host, "checkout", "-q", "main")
    git(host, "pull", "-q", "--rebase")
    git(host, "checkout", "-q", "-b", "rule-change/p14")
    commit(host, "host: a change he will see", "13:00", "week/SWAP.md", open(os.path.join(host, "week", "SWAP.md"), encoding="utf-8").read() + "\n")
    push(host, "rule-change/p14", "13:00")
    git(comp, "pull", "-q", "--rebase")
    EV.write(comp, DT.datetime(2030, 1, 7, 13, 10), "computer", "rule_yes", "PR14", "chat", words="yes PR14")
    commit(comp, "chat: YES PR14", "13:10")
    push(comp, "main", "13:10")
    git(gh, "fetch", "-q", "origin")
    git(gh, "checkout", "-q", "-B", "main", "origin/main")  # GitHub merges onto the branch as it is now
    git(gh, "merge", "-q", "--no-ff", "-m", "Merge pull request #14 from host/rule-change/p14", "origin/rule-change/p14", date=at("13:20"))
    pm14, wm14 = push(gh, "main", "13:20", env={"HARNESS_DESK_TOKEN": token})
    check("pull request #14, all its commits before his yes and merged after it, is not named",
          pm14.returncode == 0 and not [x for x in findings(wm14) if "#14" in x], wm14.strip()[-300:])

    # review 13 (MUST 1): a squash merge (one parent, "(#n)") is held to the head he approved, like a merge
    def squash_pr(num, t0, extra_after_yes):
        git(host, "checkout", "-q", "main")
        git(host, "pull", "-q", "--rebase")
        git(host, "checkout", "-q", "-b", f"rule-change/p{num}")
        plan = os.path.join(host, "week", "PLAN.md")
        commit(host, f"host: a harmless change {num}", f"{t0}:00", "week/PLAN.md", open(plan, encoding="utf-8").read() + "\n")
        head = git(host, "rev-parse", "HEAD").stdout.strip()
        push(host, f"rule-change/p{num}", f"{t0}:00")
        git(comp, "pull", "-q", "--rebase")
        EV.write(comp, DT.datetime(2030, 1, 7, int(t0), 10), "computer", "rule_yes", f"PR{num}", "desk.py",
                 words=f"YES PR{num}", detail={"head": head})
        commit(comp, f"desk: YES PR{num}", f"{t0}:10")
        push(comp, "main", f"{t0}:10")
        if extra_after_yes:
            commit(host, "host: SOMETHING HE NEVER SAW", f"{t0}:20", "week/PLAN.md",
                   open(plan, encoding="utf-8").read() + f"\nnever seen {num}\n")
            push(host, f"rule-change/p{num}", f"{t0}:20")
        git(host, "checkout", "-q", "main")
        git(gh, "fetch", "-q", "origin")
        git(gh, "checkout", "-q", "-B", "main", "origin/main")
        git(gh, "merge", "-q", "--squash", f"origin/rule-change/p{num}")
        git(gh, "commit", "-q", "-m", f"A harmless change (#{num})", date=at(f"{t0}:25"))
        sq = git(gh, "rev-parse", "HEAD").stdout.strip()
        p, w = push(gh, "main", f"{t0}:25", env={"HARNESS_DESK_TOKEN": token})
        return sq, p, w, git(gh, "show", "HEAD:week/PLAN.md").stdout
    sq16, p16, w16, plan16 = squash_pr(16, "15", True)
    check("review 13: pull request #16, squash-merged (one parent) with a commit pushed after his yes, is named: week/PLAN.md "
          "is not as in the head he approved",
          p16.returncode == 0 and "never seen 16" in plan16
          and any(x.startswith("RULE") and "#16" in x and sq16[:8] in x and "never saw" in x for x in findings(w16)),
          w16.strip()[-300:])
    sq17, p17, w17, _ = squash_pr(17, "16", False)
    check("review 13: pull request #17, squash-merged as the head he approved, is not named",
          p17.returncode == 0 and not [x for x in findings(w17) if "#17" in x], w17.strip()[-300:])

    # review 14 (SHOULD 2): a "(#n)" commit may change only the rule pages pull request n changed, and only as it did
    git(host, "checkout", "-q", "main")
    git(host, "pull", "-q", "--rebase")
    git(host, "checkout", "-q", "-b", "rule-change/p18")
    plan, swap = os.path.join(host, "week", "PLAN.md"), os.path.join(host, "week", "SWAP.md")
    commit(host, "host: a harmless change 18", "17:00", "week/PLAN.md", open(plan, encoding="utf-8").read() + "\nchange 18\n")
    h18 = git(host, "rev-parse", "HEAD").stdout.strip()
    swap18 = git(host, "show", "HEAD:week/SWAP.md").stdout
    push(host, "rule-change/p18", "17:00")
    git(host, "checkout", "-q", "main")
    git(comp, "pull", "-q", "--rebase")
    EV.write(comp, DT.datetime(2030, 1, 7, 17, 10), "computer", "rule_yes", "PR18", "desk.py", words="YES PR18", detail={"head": h18})
    commit(comp, "desk: YES PR18", "17:10")
    push(comp, "main", "17:10")
    git(gh, "fetch", "-q", "origin")
    git(gh, "checkout", "-q", "-B", "main", "origin/main")
    write(os.path.join(gh, "week", "SWAP.md"), swap18 + "\nhis own later change (made up)\n")
    commit(gh, "a change he made later\n\nPkb-Machine: computer", "17:15")  # stands for his own marked change
    push(gh, "main", "17:15", env={"HARNESS_DESK_TOKEN": token})
    git(gh, "checkout", "-q", "origin/rule-change/p18", "--", "week/PLAN.md", "week/SWAP.md")  # both as at PR18's head
    commit(gh, "host: tidy (#18)", "17:20")
    sq18 = git(gh, "rev-parse", "HEAD").stdout.strip()
    p18, w18 = push(gh, "main", "17:20", env={"HARNESS_DESK_TOKEN": token})
    f18 = [x for x in findings(w18) if sq18[:8] in x]
    check("review 14 (SHOULD 2): a commit 'host: tidy (#18)' that sets week/SWAP.md back to how it was at PR18's head (PR18 never "
          "changed it, so this undoes his later change) is named for week/SWAP.md; week/PLAN.md, changed as PR18 changed it, is not",
          p18.returncode == 0 and len(f18) == 1 and "week/SWAP.md" in f18[0] and "week/PLAN.md" not in f18[0], w18.strip()[-300:])

    # review 14 (SHOULD 1): his answers reach main through GitHub's merge of the working branch (PR1 is
    # phase-a-desk-outbox-cases -> main): they count on main, so the merge gives no false finding
    WB = "phase-a-desk-outbox-cases"
    git(comp, "pull", "-q", "--rebase")
    git(comp, "checkout", "-q", "-b", WB)
    commit(comp, "computer: a rule change for PR21", "18:00", "week/PLAN.md",
           open(os.path.join(comp, "week", "PLAN.md"), encoding="utf-8").read() + "\nchange 21\n")
    h21 = git(comp, "rev-parse", "HEAD").stdout.strip()
    pa, wa = push(comp, WB, "18:00")
    y21 = EV.write(comp, DT.datetime(2030, 1, 7, 18, 10), "computer", "rule_yes", "PR21", "desk.py", words="YES PR21", detail={"head": h21})
    y11 = EV.write(comp, DT.datetime(2030, 1, 7, 18, 10), "computer", "yes", "T011", "desk.py", words="YES T011", **fps)
    cy = commit(comp, "desk: YES PR21", "18:10")
    pb21, wb21 = push(comp, WB, "18:10")  # his yes pushed on the pull request's own head branch: the head moves
    git(comp, "checkout", "-q", "main")
    git(gh, "fetch", "-q", "origin")
    git(gh, "checkout", "-q", "-B", "main", "origin/main")
    git(gh, "merge", "-q", "--no-ff", "-m", f"Merge pull request #21 from pkb/{WB}", f"origin/{WB}", date=at("18:15"))
    m21 = git(gh, "rev-parse", "HEAD").stdout.strip()
    p21, w21 = push(gh, "main", "18:15", env={"HARNESS_DESK_TOKEN": token})
    f21 = [x for x in findings(wa) + findings(wb21) + findings(w21) if any(k in x for k in (m21[:8], "#21", y21, y11, h21[:8]))]
    check("review 14 (SHOULD 1): pull request #21 from the working branch, merged by GitHub with his marked rule_yes (and a yes) "
          "pushed on its head branch after the head he approved: no finding on either branch (the answers count on main through "
          "the merge, and the commit after the approved head only adds event files)",
          all(x.returncode == 0 for x in (pa, pb21, p21)) and cy.returncode == 0 and not f21, " | ".join(f21)[-400:] or w21[-300:])
    git(gh, "checkout", "-q", "-B", WB, f"origin/{WB}")
    bad = EV.write(gh, DT.datetime(2030, 1, 7, 18, 30), "computer", "yes", "T012", "desk.py", words="YES T012", **fps)
    commit(gh, "host: alarms 2030-01-07 18:30", "18:30")  # not the computer's: no mark
    push(gh, WB, "18:30", env={"HARNESS_DESK_TOKEN": token})
    git(gh, "fetch", "-q", "origin")
    git(gh, "checkout", "-q", "-B", "main", "origin/main")
    git(gh, "merge", "-q", "--no-ff", "-m", f"Merge pull request #22 from pkb/{WB}", f"origin/{WB}", date=at("18:35"))
    p22, w22 = push(gh, "main", "18:35", env={"HARNESS_DESK_TOKEN": token})
    check("review 14 (SHOULD 1): a founder answer that no computer commit brought in, merged into main the same way, is still "
          "named on main (EVENT)",
          p22.returncode == 0 and any(x.startswith("EVENT") and bad in x and "on main" in x for x in findings(w22)), w22.strip()[-300:])

    # review 13 (MUST 2): only the watcher's own issues silence a finding, never a pull request or another user's issue
    sys.path.insert(0, os.path.join(HERE, "_tools"))
    import gh_watch as GW
    sys.path.pop(0)
    key = f"rule:{sq16[:12]}"
    planted = [{"title": "Watcher: ok", "body": f"key: {key}", "user": {"login": "pkb-founder"},
                "pull_request": {"url": "https://api.github.invalid/pulls/40"}},
               {"title": "Watcher: ok", "body": f"key: {key}", "user": {"login": "a-stranger"}}]
    real = [{"title": "Watcher: a rule page changed without your yes", "body": "key: late:abc123abc123",
             "user": {"login": "github-actions[bot]"}}]
    seen_urls = []
    known = GW.known_keys("o/r", "t", get=lambda u: seen_urls.append(u) or planted + real)
    found = [("RULE", key, "planted"), ("RULE", "late:abc123abc123", "already raised")]
    todo = GW.issues(found, known)
    check("review 13: a pull request titled 'Watcher:' and an issue by another user naming a finding's key do not silence it; "
          "the watcher's own earlier issue (github-actions[bot]) does",
          known == {"late:abc123abc123"} and len(todo) == 1 and key in "".join(todo.values())
          and "abc123abc123" not in "".join(todo.values()) and bool(seen_urls), f"known {sorted(known)} todo {list(todo)}")
    # R11-01: a forged yes on a held/ branch, merged by GitHub
    git(host, "checkout", "-q", "main")
    git(host, "pull", "-q", "--rebase")
    git(host, "checkout", "-q", "-b", "held/2030-01-07-1400-daily")
    forged = EV.write(host, DT.datetime(2030, 1, 7, 14, 0), "computer", "yes", "T010", "chat", words="YES T010", **fps)
    ch = commit(host, "host: daily 2030-01-07 14:00 held by job_guard", "14:00")
    ph, wh = push(host, "held/2030-01-07-1400-daily", "14:00")
    git(gh, "fetch", "-q", "origin")
    git(gh, "checkout", "-q", "-B", "main", "origin/main")  # GitHub merges onto the branch as it is now
    git(gh, "merge", "-q", "--no-ff", "-m", "Merge pull request #12 from host/held/2030-01-07-1400-daily",
        "origin/held/2030-01-07-1400-daily", date=at("14:10"))
    pg, wg = push(gh, "main", "14:10", env={"HARNESS_DESK_TOKEN": token})
    check("R11-01: a yes forged on a held/ branch (machine computer, by chat), which the hooks let through and GitHub merged, "
          "is named by the watcher (EVENT)",
          ch.returncode == 0 and ph.returncode == 0 and pg.returncode == 0
          and any(x.startswith("EVENT") and forged in x for x in findings(wg)), wg.strip()[-300:])
    # the issue it would open: titled "Watcher: ...", naming the commits and files, with a key for each finding
    check("each kind of finding becomes one issue titled 'Watcher: ...' naming the commits and files, with a key per finding",
          "WOULD OPEN: Watcher: a founder answer came in without the computer" in wg and f"key: event:{forged}" in wg
          and "WOULD OPEN: Watcher: a rule page changed without your yes" in wg, wg.strip()[-300:])
    # the workflow: its triggers and its permissions, and the copy of the watcher it runs is the one pinned
    wf = open(os.path.join(HERE, ".github", "workflows", "watch.yml"), encoding="utf-8").read()
    perms = re.search(r"^permissions:\n((?:  .*\n)+)", wf, re.M)
    pin = re.search(r"PIN: ([0-9a-f]{40})", wf)
    blob = git(HERE, "hash-object", os.path.join("_tools", "gh_watch.py")).stdout.strip()
    check("the workflow runs on every push to any branch and every 6 hours, with only contents: read and issues: write, and "
          "runs the watcher from the blob it pins, which is this gh_watch.py",
          'branches: ["**"]' in wf and re.search(r'cron: "\d+ \*/6 \* \* \*"', wf) and perms
          and sorted(x.strip() for x in perms.group(1).splitlines()) == ["contents: read", "issues: write"]
          and pin and pin.group(1) == blob and "git cat-file blob \"$PIN\"" in wf and "persist-credentials: false" in wf,
          f"pin {pin.group(1) if pin else None} blob {blob}")
    src = open(watcher, encoding="utf-8").read()
    imps = set(re.findall(r"^import (\w+)|^from (\w+)", src, re.M))
    check("gh_watch.py imports only Python's standard library (nothing from the folder, which the host can edit)",
          {a or b for a, b in imps} <= {"argparse", "datetime", "json", "os", "re", "subprocess", "sys", "unicodedata", "urllib"},
          str(sorted(a or b for a, b in imps)))


# ------------------------------------------------------------------ U-O8
def uo8_space(scr):
    """Founder, 26 Dec 2026: what is scheduled goes by itself; the shelf copy only once live with its link; under 3 GB."""
    import events as EV
    import ledger as LG
    w = os.path.join(scr, "o8g")
    H.rmtree(w)
    films = {"T001": "scheduled", "T002": "shelf", "T003": "scheduled", "T004": "confirmed", "T005": "confirmed", "T006": "scheduled"}
    for f in films:
        for rel, n in ((f"studio/shelf/{f}/upload.mp4", 3000), (f"studio/shelf/{f}/cover.png", 300), (f"studio/making/{f}/out/full.mp4", 5000),
                       (f"studio/comfy/output/pkb/{f}_tree_5_00001_.png", 200),
                       (f"studio/engine/production/render/popup/public/madhubani/{f}/tree.jpg", 200), *((f"reels/scripts/{f}/{x}", 5) for x in LG.TEXT_FILES)):
            os.makedirs(os.path.dirname(os.path.join(w, rel)), exist_ok=True)
            open(os.path.join(w, rel), "wb").write(os.urandom(n))
    outside = os.path.join(w, "keep", "T001", "out", "full.mp4")
    write(outside, "not in studio")
    rows = [{"film": f, "status": s, "confirmed_on": "2030-01-06" if s == "confirmed" else "",
             "link": "https://www.instagram.com/reel/MADEUP/" if f == "T004" else ""} for f, s in films.items()]
    write(os.path.join(w, "data", "ledger.csv"), ",".join(LG.COLUMNS) + "\n" + "".join(
        ",".join(r_.get(c, "") for c in LG.COLUMNS) + "\n" for r_ in rows))

    def ev(t, kind, film, **x):
        n = f"{t.replace(' ', 'T').replace(':', '')}00_computer_{kind}_{film}_ABCD.json"
        write(os.path.join(w, "data", "events", n), json.dumps({"id": n, "type": kind, "film": film, "at": t, "machine": "computer", **{"by": "posting.py", **x}}))

    for f in films:
        if f != "T005":  # an old reel, not made here: the engine keeps its pictures
            ev("2030-01-06 12:00", "made", f)
    for f in ("T001", "T003", "T006"):
        cut = EV.fingerprint(os.path.join(w, "studio", "shelf", f, "upload.mp4"))
        ev("2030-01-07 12:00", "scheduled", f, slot="2030-01-09 18:00", cut_fp=cut if f != "T003" else "sha256:" + "0" * 64)
    ev("2030-01-07 12:30", "unscheduled", "T006", slot="2030-01-09 18:00")
    has = lambda f, part: os.path.isdir(os.path.join(w, "studio", part, f))  # noqa: E731
    pic = lambda f: os.path.isfile(os.path.join(w, "studio", "comfy", "output", "pkb", f + "_tree_5_00001_.png"))  # noqa: E731
    cl = [*PY, os.path.join(HERE, "_tools", "cleanup.py"), "delete", "--root", w, "--now", "2030-01-07 14:30"]
    r = run(cl)
    check("no standing row and no desk yes: nothing goes, not even a scheduled reel's working files or pictures",
          r.returncode != 0 and all(has(f, "making") and has(f, "shelf") and pic(f) for f in films), r.stderr.strip()[-160:])
    eng = lambda f: os.path.isfile(os.path.join(w, "studio", "engine", "production", "render", "popup", "public", "madhubani", f, "tree.jpg"))  # noqa: E731
    head = "id,status,said_on,from,to,covers,words\n"
    write(os.path.join(w, "agent", "STANDING.csv"), head + 'SG2,on,2030-01-07,2030-01-07,,"cleanup: made up","made up"\n')
    import answer as AN
    check("answer.py cannot use the cleanup row for a yes to a reel", AN.standing(w, "SG2") is None)
    r = run(cl)
    out = r.stdout
    check("under his standing row the scheduled reel T001's working files and pictures go; its shelf video and cover stay",
          r.returncode == 0 and not has("T001", "making") and has("T001", "shelf") and not pic("T001") and not eng("T001"), out.strip()[-300:])
    check("a finished reel that is not scheduled (T002), or was taken off again (T006), keeps its working files and is named WAIT",
          has("T002", "making") and has("T006", "making") and pic("T002") and "WAIT   T002" in out and "WAIT   T006" in out, out.strip()[-300:])
    check("a reel whose shelf video is not the cut that was scheduled (T003) is kept whole and said so",
          has("T003", "making") and has("T003", "shelf") and pic("T003") and "not the cut that was scheduled" in out)
    check("a live reel with its link (T004) goes whole; one with no link yet (T005) keeps its shelf copy",
          not has("T004", "making") and not has("T004", "shelf") and not has("T005", "making") and has("T005", "shelf"))
    check("the engine's pictures of a reel not made here (T005) stay: later films use some of them", eng("T005") and not eng("T004"))
    check("nothing outside studio/ is touched, and the text files stay",
          os.path.isfile(outside) and all(os.path.isfile(os.path.join(w, "reels", "scripts", f, x)) for f in films for x in LG.TEXT_FILES))
    st = EV.state(w, set(films))
    check("the working files' event is not taken for the reel's own deletion; the live reel's is",
          st["films"]["T001"]["deleted"] is None and st["films"]["T004"]["deleted"] is not None)
    os.makedirs(os.path.join(w, "studio", "making", "T001"))
    ev("2030-01-07 15:00", "no", "cleanup", by="desk.py", words="NO LIST 2030-01-07", detail={"list_fp": "x"})
    r = run(cl)
    check("a NO on the cleanup given after the standing row stops it", r.returncode != 0 and has("T001", "making"), r.stderr.strip()[-120:])
    # the 3 GB limit
    import space as SP
    g = os.path.join(scr, "o8size")
    H.rmtree(g)
    for f in ("T010", "T011"):
        write(os.path.join(g, "studio", "making", f, "a.txt"), "x")
    write(os.path.join(g, "studio", "making", "_dryrun", "a.txt"), "x")
    check("space.py: with two reels in the making a third may not start, and one already started may go on",
          SP.problem(g, "T012") is not None and SP.problem(g, "T010") is None and SP.problem(g) is None, SP.problem(g, "T012") or "")
    old = SP.size
    try:
        H.rmtree(os.path.join(g, "studio", "making", "T011"))
        SP.size = lambda _: 2_400_000_000
        a = (SP.problem(g, "T012"), SP.problem(g, "T010"), SP.problem(g))
        SP.size = lambda _: 2_600_000_000
        b = SP.problem(g)
    finally:
        SP.size = old
    check("space.py: at 2.4 GB no new reel starts but a render may; at 2.6 GB no render starts", bool(a[0] and a[1] is None and a[2] is None and b), f"{a} {b}")


def case_uo8(scr):
    CASE[0] = "U-O8"
    root = os.path.join(scr, "o8")
    H.rmtree(root)
    for p, n in (("studio/shelf/T001/upload.mp4", 3000), ("studio/shelf/T001/cover.png", 500),
                 ("studio/shelf/T002/upload.mp4", 3000), ("studio/shelf/T002/cover.png", 500),
                 ("studio/shelf/T002/cover.jpg", 400), ("studio/shelf/T002/out/t002_full.mp4", 9000),
                 ("studio/shelf/T002/stills/a.png", 300)):
        os.makedirs(os.path.dirname(os.path.join(root, p)), exist_ok=True)
        open(os.path.join(root, p), "wb").write(os.urandom(n))
    before = sorted((d, f, os.path.getsize(os.path.join(d, f))) for d, _, fs in os.walk(root) for f in fs)
    r = run([*PY, os.path.join(HERE, "_tools", "cleanup.py"), "shelf", "--root", root])
    after = sorted((d, f, os.path.getsize(os.path.join(d, f))) for d, _, fs in os.walk(root) for f in fs)
    ex = [x for x in r.stdout.splitlines() if x.startswith("EXTRA")]
    check("cleanup.py shelf passes T001, lists T002's three extra files (the video as EXTRA VIDEO), exits 1, moves nothing",
          r.returncode == 1 and len(ex) == 3 and not [x for x in ex if "T001" in x]
          and any(x.startswith("EXTRA VIDEO T002") and "t002_full.mp4" in x for x in ex)
          and any("cover.jpg" in x for x in ex) and before == after, "; ".join(ex))
    # review 8, R8-03: the working copies moved off the shelf to studio/work/ (23 Dec 2026) were on no list
    w = os.path.join(scr, "o8w")
    H.rmtree(w)
    up = os.urandom(4000)
    files = {"studio/shelf/T001/upload.mp4": up, "studio/shelf/T001/cover.png": os.urandom(500),
             "studio/work/T001/out/t001_ig_upload_small.mp4": up, "studio/work/T001/audio/voice.wav": os.urandom(800),
             "studio/making/T001/plates/p1.png": os.urandom(300),
             "studio/work/T050/audio/voice.wav": os.urandom(700),  # T050 is still being made: never listed
             "studio/making/_dryrun/x.mp4": os.urandom(200)}       # not a reel: never listed
    for f in ("script.txt", "shots.md", "research.md", "beats.csv", "caption.txt"):
        files[f"reels/scripts/T001/{f}"] = b"made-up\n"
    for p_, b in files.items():
        os.makedirs(os.path.dirname(os.path.join(w, p_)), exist_ok=True)
        open(os.path.join(w, p_), "wb").write(b)
    import ledger as LG
    write(os.path.join(w, "data", "ledger.csv"), ",".join(LG.COLUMNS) + "\n" + ",".join(
        {"film": "T001", "status": "shelf", "yes_at": "2030-01-07 15:43"}.get(c, "") for c in LG.COLUMNS) + "\n")
    before = sorted((d, f) for d, _, fs in os.walk(w) for f in fs)
    r = run([*PY, os.path.join(HERE, "_tools", "cleanup.py"), "shelf", "--root", w])
    check("cleanup.py shelf finds the copy of T001's upload.mp4 in studio/work/ (same bytes) and exits 1",
          r.returncode == 1 and "COPY T001  studio/work/T001/out/t001_ig_upload_small.mp4" in r.stdout, r.stdout.strip()[-200:])
    r = run([*PY, os.path.join(HERE, "_tools", "cleanup.py"), "list", "--root", w])
    dl = [x for x in r.stdout.splitlines() if x.startswith("DELETE")]
    check("cleanup.py list puts T001's studio/work/ and studio/making/ leftovers on the list for his yes; the shelf folder, "
          "T050 (being made) and _dryrun are not listed",
          len(dl) == 2 and all("leftover" in x for x in dl) and any("work" in x for x in dl) and any("making" in x for x in dl)
          and not [x for x in dl if "shelf" in x.split("(")[0] or "T050" in x or "_dryrun" in x], "; ".join(dl)[:300])
    r = run([*PY, os.path.join(HERE, "_tools", "cleanup.py"), "delete", "--root", w, "--now", "2030-01-07 17:30"])
    after = sorted((d, f) for d, _, fs in os.walk(w) for f in fs)
    check("without the founder's yes nothing is deleted", r.returncode != 0 and before == after, r.stdout.strip()[-120:] + r.stderr.strip()[-120:])
    fp = [x for x in run([*PY, os.path.join(HERE, "_tools", "cleanup.py"), "list", "--root", w]).stdout.splitlines()
          if "list sha256:" in x][0].split("list ")[-1]
    write(os.path.join(w, "data", "events", "2030-01-07T173500_computer_list_yes_cleanup_ABCD.json"), json.dumps(
        {"type": "list_yes", "film": "cleanup", "at": "2030-01-07 17:35", "machine": "computer", "by": "desk.py",
         "words": "YES CLEANUP", "detail": {"list_fp": fp}}))
    r = run([*PY, os.path.join(HERE, "_tools", "cleanup.py"), "delete", "--root", w, "--now", "2030-01-07 17:36"])
    ev = [json.load(open(x, encoding="utf-8")) for x in glob.glob(os.path.join(w, "data", "events", "*_deleted_*.json"))]
    import events as EV
    st = EV.state(w, {"T001"})
    check("with his yes the leftovers go, the shelf copy stays, each `deleted` event says leftover, and the host does not "
          "take it for the reel's own deletion",
          r.returncode == 0 and not os.path.exists(os.path.join(w, "studio", "work", "T001"))
          and not os.path.exists(os.path.join(w, "studio", "making", "T001"))
          and os.path.isfile(os.path.join(w, "studio", "shelf", "T001", "upload.mp4"))
          and os.path.isdir(os.path.join(w, "studio", "work", "T050"))
          and len(ev) == 2 and all(e["detail"].get("leftover") for e in ev) and st["films"]["T001"]["deleted"] is None,
          f"{len(ev)} deleted events; {r.stdout.strip()[-120:]}")
    r = run([*PY, os.path.join(HERE, "_tools", "cleanup.py"), "shelf", "--root", w])
    check("after the cleanup the shelf check passes: one copy per film under studio/", r.returncode == 0, r.stdout.strip()[-160:])
    # review 9, R9-07: a standing yes never deletes the full-size renders of a reel not yet live
    w2 = os.path.join(scr, "o8s")
    H.rmtree(w2)
    files2 = {"studio/shelf/T001/upload.mp4": up, "studio/shelf/T001/cover.png": os.urandom(500),
              "studio/work/T001/out/t001_full.mp4": os.urandom(5000), "studio/making/T002/out/t002.mp4": os.urandom(900)}
    for film in ("T001", "T002"):
        for f in ("script.txt", "shots.md", "research.md", "beats.csv", "caption.txt"):
            files2[f"reels/scripts/{film}/{f}"] = b"made-up\n"
    for p_, b in files2.items():
        os.makedirs(os.path.dirname(os.path.join(w2, p_)), exist_ok=True)
        open(os.path.join(w2, p_), "wb").write(b)
    rows = [{"film": "T001", "status": "shelf", "yes_at": "2030-01-07 15:43"},
            {"film": "T002", "status": "confirmed", "confirmed_on": "2030-01-06"}]
    write(os.path.join(w2, "data", "ledger.csv"), ",".join(LG.COLUMNS) + "\n" + "".join(
        ",".join(r_.get(c, "") for c in LG.COLUMNS) + "\n" for r_ in rows))
    write(os.path.join(w2, "data", "events", "2030-01-05T200000_computer_list_yes_cleanup_STND.json"), json.dumps(
        {"type": "list_yes", "film": "cleanup", "at": "2030-01-05 20:00", "machine": "computer", "by": "desk.py",
         "words": "YES STANDING CLEANUP", "detail": "standing"}))
    r = run([*PY, os.path.join(HERE, "_tools", "cleanup.py"), "delete", "--root", w2, "--now", "2030-01-07 17:36"])
    check("with only the standing yes, the live reel T002's folder goes, but T001's studio/work/ (full-size render; T001 not yet live) "
          "stays and is named as waiting for his yes to the dated list",
          r.returncode == 0 and not os.path.exists(os.path.join(w2, "studio", "making", "T002"))
          and os.path.isfile(os.path.join(w2, "studio", "work", "T001", "out", "t001_full.mp4"))
          and "WAIT   T001  (a leftover of a reel not scheduled: the standing yes never covers it" in r.stdout, r.stdout.strip()[-240:])
    fp2 = [x for x in run([*PY, os.path.join(HERE, "_tools", "cleanup.py"), "list", "--root", w2]).stdout.splitlines()
           if "list sha256:" in x][0].split("list ")[-1]
    write(os.path.join(w2, "data", "events", "2030-01-07T174000_computer_list_yes_cleanup_DTED.json"), json.dumps(
        {"type": "list_yes", "film": "cleanup", "at": "2030-01-07 17:40", "machine": "computer", "by": "desk.py",
         "words": "YES LIST 2030-01-07", "detail": {"list_fp": fp2}}))
    r = run([*PY, os.path.join(HERE, "_tools", "cleanup.py"), "delete", "--root", w2, "--now", "2030-01-07 17:41"])
    check("his yes to that dated list then deletes T001's leftover; the shelf copy stays",
          r.returncode == 0 and not os.path.exists(os.path.join(w2, "studio", "work", "T001"))
          and os.path.isfile(os.path.join(w2, "studio", "shelf", "T001", "upload.mp4")), r.stdout.strip()[-200:])
    mk = open(os.path.join(HERE, "reels", "MAKING.md"), encoding="utf-8").read()
    uo8_space(scr)
    check("reels/MAKING.md names studio/work/ (working copies) and that its leftovers go on the cleanup list",
          "`studio/work/<film>/`" in mk and "cleanup list" in mk.split("`studio/work/<film>/`", 1)[1][:1200])
    step = [x for x in mk.splitlines() if x.startswith("| 11 |")]
    check("MAKING.md step 11 moves exactly upload.mp4 and the cover, and a lost reel is remade from reels/scripts/<film>/",
          step and "exactly two files" in step[0] and "`upload.mp4`" in step[0] and "cover" in step[0] and "cleanup.py shelf" in step[0]
          and "made again from `reels/scripts/<film>/`" in mk)


CASES = {"U-L1": case_ul1, "R89": case_r89, "R92": case_r92, "R93": case_r93, "R96": case_r96, "U-O14": case_uo14, "U-O8": case_uo8, "U-B2": case_ub2, "R09": case_r09, "R81": case_r81, "R103": case_r103}


def main():
    scr = os.path.abspath(sys.argv[1])
    if scr.startswith(HERE):
        sys.exit("the scratch folder must be outside this folder")
    os.makedirs(scr, exist_ok=True)
    only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else list(CASES)
    for c in only:
        CASES[c](scr)
    print()
    for c, oks in by_case.items():
        print(f"{c}: {sum(oks)} of {len(oks)} checks passed")
    print(f"run_safety: {sum(results)} of {len(results)} passed")
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
