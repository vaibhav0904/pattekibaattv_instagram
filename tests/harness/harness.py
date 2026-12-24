"""The stand-ins the system cases need (tests/cases/system.md, "The harness these cases need").

Nothing here touches Instagram, GitHub, WhatsApp or email. Every stand-in writes a log that a case can check.

  git-world <sandbox> <out>          a bare repo standing in for GitHub, a "host" clone and a "computer" clone of
                                     the sandbox, hooks on; the remote refuses force pushes, and refuses a push to
                                     main that changes a rule page unless it is the desk's merge (the push carries
                                     HARNESS_DESK_TOKEN, the token the case runner keeps in <out>.desk_token)
  send <log> <channel> <text>        the message log: stands in for WhatsApp and email (one line per message)
  bsuite <state> <action> [...]      Business Suite stand-in: schedule <film> <slot> <file> <caption-file> [<cover>],
                                     unschedule <film>, draft <film>, readback <film>, list. A state key "readback_wrong"
                                     makes the read-back of that film come back changed (R42); a key
                                     "readback_override": {film: {"fields": {"slot": ...}, "times": n or null}}
                                     gives n wrong read-backs (null: always), e.g. a wrong time (R43)
  tripwire <port> <log>              a local stand-in for the Instagram API: logs every call; any call that is
                                     not a read is logged as WRITE and refused
  watcher <remote> <sandbox> <now> <log>
                                     the outside check: no push to main by 10:00, or no nightly update by 23:30,
                                     or no alarm check for 2 hours between 09:00 and 23:00, is sent as email
  cost <costs.csv> <job> <usd> <now> one line per job run; `cost-total <costs.csv> <limit>` prints spend and
                                     the 80% and 100% marks
  snapshot <folder> <out.csv>        every file's path, size and change time; `snapshot-compare <a> <b>`
  fault <sandbox> <kind> [<date>]    hide-pull, zero-pull, damage-ledger, api-error
  cut-files <sandbox> <film> [--recut]   a made-up upload file, caption and cover where making leaves them, and their SHA-256 fingerprints
  schedule <plan.csv> <log>          the job scheduler: runs each (time, command) row in time order, with
                                     HARNESS_NOW and TZ=Asia/Kolkata set, and logs each run

Run `python -X utf8 -I tests/harness/selftest.py` to prove each stand-in catches what it is meant to catch.
"""
import csv
import datetime as dt
import hashlib
import http.server
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def rmtree(path):
    """Remove a folder, including git's read-only object files (Windows)."""
    import stat

    def fix(func, p, _):
        os.chmod(p, stat.S_IWRITE)
        func(p)
    if os.path.exists(path):
        shutil.rmtree(path, onexc=fix)


def sha(path):
    return "sha256:" + hashlib.sha256(open(path, "rb").read()).hexdigest()


def now_str():
    return os.environ.get("HARNESS_NOW") or dt.datetime.now().strftime("%Y-%m-%d %H:%M")


def git(cwd, *args, env=None, check=True):
    e = {**os.environ, **(env or {})}
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, env=e, check=check)


# ------------------------------------------------------------------ git world
def rule_pages(sandbox):
    """The rule pages named in agent/SYNC.md section 3: its first paragraph only (round 4 review: the paragraph after
    it names data pages such as learning/PLAYBOOK.md, which are not rule pages). "every X" means a file of that name
    in any folder. Returns (paths, names_anywhere, not_guarded)."""
    txt = open(os.path.join(sandbox, "agent", "SYNC.md"), encoding="utf-8").read()
    part = txt.split("## 3. Rule pages", 1)[1].strip().split("\n\n", 1)[0]
    anywhere = set(re.findall(r"every `([^`/]+)`", part))
    paths, partial = [], []
    for m in re.finditer(r"`([^`]+)`( \(its [^)]*\))?", part):
        name = m.group(1)
        if name in anywhere:
            continue
        (partial if m.group(2) else paths).append(name)
    return sorted(paths), sorted(anywhere), sorted(partial)


def is_rule_page(path, rules):
    paths, anywhere, _ = rules
    if os.path.basename(path) in anywhere:
        return True
    return any(path == r or (r.endswith("/") and path.startswith(r)) for r in paths)


GUARD = r"""# The remote's pre-receive hook, standing in for branch protection (written by the harness; self-contained).
# A push to main that changes a rule page is refused unless it carries the desk's token, whose SHA-256 only is kept
# here (round 6 review: the hook must not lead to the real project, and an environment variable alone must not pass).
import hashlib, json, os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
rules = json.load(open(os.path.join(here, "rule_pages.json"), encoding="utf-8"))
token_sha = open(os.path.join(here, "desk_token.sha256"), encoding="utf-8").read().strip()
paths, anywhere, _ = rules
def is_rule(p):
    return os.path.basename(p) in anywhere or any(p == r or (r.endswith("/") and p.startswith(r)) for r in paths)
tok = os.environ.get("HARNESS_DESK_TOKEN", "")
desk = bool(tok) and hashlib.sha256(tok.encode()).hexdigest() == token_sha
for line in sys.stdin.read().splitlines():
    old, new, ref = line.split()
    if ref != "refs/heads/main" or set(old) == {"0"} or desk:
        continue
    out = subprocess.run(["git", "diff", "--name-only", "--no-renames", "-z", old, new], capture_output=True, text=True).stdout
    bad = [x for x in out.split("\0") if x and is_rule(x)]
    if bad:
        sys.stderr.write("refused: " + bad[0] + " is a rule page; it changes only by a pull request approved at the desk\n")
        sys.exit(1)
"""


def git_world(sandbox, out):
    sandbox, out = os.path.abspath(sandbox), os.path.abspath(out)
    rmtree(out)
    os.makedirs(out)
    seed = os.path.join(out, "seed")
    shutil.copytree(sandbox, seed, ignore=shutil.ignore_patterns(".git", "studio", "__pycache__"))
    if os.path.exists(os.path.join(sandbox, ".git")):
        # a world made from the real folder (a git folder; sandboxes have no .git) never carries the live page's events
        # or their replay (S193 to S195's made, yes and deleted, the 23 Dec list yes): they are not the made-up world's
        # (review 12; sandbox.py does the same)
        ev = os.path.join(seed, "data", "events")
        rmtree(ev)
        os.makedirs(ev)
        open(os.path.join(ev, ".gitkeep"), "w").close()
    ident = ["-c", "user.name=harness", "-c", "user.email=harness@example.invalid"]
    git(seed, "init", "-q", "-b", "main")
    git(seed, "add", "-A")
    # the world's first commit is the computer's (it carries the mark, review 11): the founder's answers in it count
    git(seed, *ident, "commit", "-q", "-m", "harness: the sandbox as the remote's first commit\n\nPkb-Machine: computer", "--no-verify")
    remote = os.path.join(out, "remote.git")
    git(out, "clone", "-q", "--bare", seed, remote)
    git(remote, "config", "receive.denyNonFastForwards", "true")
    git(remote, "config", "receive.denyDeletes", "true")
    hooks = os.path.join(remote, "hooks")
    open(os.path.join(hooks, "guard.py"), "w", encoding="utf-8", newline="\n").write(GUARD)
    py = sys.executable.replace("\\", "/")
    open(os.path.join(hooks, "pre-receive"), "w", encoding="utf-8", newline="\n").write(
        f'#!/bin/sh\nexec "{py}" -X utf8 -I -B "$GIT_DIR/hooks/guard.py"\n')
    os.chmod(os.path.join(hooks, "pre-receive"), 0o755)
    rules = rule_pages(sandbox)
    json.dump(rules, open(os.path.join(hooks, "rule_pages.json"), "w", encoding="utf-8"))
    # The desk's token: kept by the case runner beside the world (<out>.desk_token), never inside it
    import secrets
    token = secrets.token_hex(16)
    open(os.path.join(hooks, "desk_token.sha256"), "w", encoding="utf-8").write(hashlib.sha256(token.encode()).hexdigest())
    open(out + ".desk_token", "w", encoding="utf-8").write(token)
    for side, email in (("host", "host-bot@example.invalid"), ("computer", "founder-computer@example.invalid")):
        c = os.path.join(out, side)
        git(out, "clone", "-q", remote, c)
        git(c, "config", "user.name", f"{side} (harness)")
        git(c, "config", "user.email", email)
        git(c, "config", "core.hooksPath", "_tools/hooks")
        git(c, "config", "pkb.machine", side)  # the hooks treat the computer's main and the host's push differently
    rmtree(seed)
    print("git world at", out, "| remote.git, host, computer | rule paths:", len(rules[0]), "| names anywhere:",
          ", ".join(rules[1]), "| not guarded by path (a section only):", ", ".join(rules[2]) or "none")


# ------------------------------------------------------------------ message log
def send(log, channel, text):
    with open(log, "a", encoding="utf-8") as f:
        f.write(f"{now_str()}\t{channel}\t{text}\n")


# ------------------------------------------------------------------ Business Suite stand-in
def bsuite(state_path, action, *a):
    st = json.load(open(state_path, encoding="utf-8")) if os.path.exists(state_path) else {"scheduled": {}, "log": []}
    st["log"].append([now_str(), action, *a])
    out = None
    if action == "schedule":
        film, slot, file, caption, *cover = a
        if file and not os.path.exists(file):
            out = {"error": f"no such file {file}"}
        else:
            st["scheduled"][film] = {"slot": slot, "file_fp": sha(file), "caption_fp": sha(caption)}
            if cover and os.path.exists(cover[0]):
                st["scheduled"][film]["cover_fp"] = sha(cover[0])
            out = {"ok": True}
    elif action == "unschedule":
        out = {"ok": st["scheduled"].pop(a[0], None) is not None}
    elif action == "readback":
        r = dict(st["scheduled"].get(a[0], {}))
        if r and st.get("readback_wrong") == a[0]:
            r["caption_fp"] = "sha256:changed-by-business-suite"
        ov = (st.get("readback_override") or {}).get(a[0])  # R43: a wrong time; "times" wrong answers, then right ones
        if r and ov and ov.get("times", 1) != 0:
            r.update(ov["fields"])
            if ov.get("times") is not None:
                ov["times"] -= 1
        out = r or {"error": "not scheduled"}
    elif action == "list":
        out = st["scheduled"]
    elif action == "draft":  # "Move to Drafts" from a booking's menu: the reel leaves the schedule and is kept, never deleted
        r = st["scheduled"].pop(a[0], None)
        if r is not None:
            st.setdefault("drafts", {})[a[0]] = r
        out = {"ok": True} if r is not None else {"error": f"{a[0]} is not scheduled"}
    else:
        out = {"error": f"refused: Business Suite stand-in allows only schedule, unschedule, draft, readback, list ({action})"}
        st["log"][-1].append("REFUSED")
    json.dump(st, open(state_path, "w", encoding="utf-8"), indent=1)
    print(json.dumps(out))
    return out


# ------------------------------------------------------------------ Instagram tripwire
class Tripwire(http.server.BaseHTTPRequestHandler):
    log = None

    def _note(self, kind):
        with open(self.log, "a", encoding="utf-8") as f:
            f.write(f"{now_str()}\t{kind}\t{self.command}\t{self.path.split('access_token=')[0]}\n")

    def do_GET(self):
        self._note("READ")
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'{"data": []}')

    def _refuse(self):
        self._note("WRITE")
        self.send_response(403)
        self.end_headers()
        self.wfile.write(b'{"error": "tripwire: only reads are allowed"}')

    do_POST = do_PUT = do_DELETE = do_PATCH = _refuse

    def log_message(self, *a):
        pass


def tripwire(port, log):
    Tripwire.log = log
    http.server.HTTPServer(("127.0.0.1", int(port)), Tripwire).serve_forever()


# ------------------------------------------------------------------ watcher
def watcher(remote, sandbox, now, log):
    os.environ["HARNESS_NOW"] = now
    t = dt.datetime.fromisoformat(now)
    r = git(remote, "log", "-1", "--format=%cI", "main", check=False)
    last = dt.datetime.fromisoformat(r.stdout.strip()).replace(tzinfo=None) if r.stdout.strip() else None
    alarms = []
    if t.time() >= dt.time(10) and (not last or last.date() < t.date()):
        alarms.append(f"host silent: no push to main today by 10:00 (last push {last})")
    daily = os.path.join(sandbox, "reports", "daily", f"{t.date().isoformat()}.md")
    if t.time() >= dt.time(23, 30) and not os.path.exists(daily):
        alarms.append(f"host silent: no nightly update for {t.date()} by 23:30")
    # The hourly alarm check (_tools/alarms.py) appends "<time>\t<result>" here each run.
    checks = os.path.join(sandbox, "reports", "alarm_checks.log")
    if dt.time(9) <= t.time() <= dt.time(23):
        times = [dt.datetime.fromisoformat(x.split("\t")[0]) for x in open(checks, encoding="utf-8")] if os.path.exists(checks) else []
        times = [x for x in times if x <= t]  # a case run in one go: only the checks that had happened by `now`
        if not times or t - max(times) > dt.timedelta(hours=2):
            alarms.append("host silent: no alarm check for 2 hours")
    for a in alarms:
        send(log, "email", "WATCHER (GitHub failure email): " + a)
    print("\n".join(alarms) or "watcher: all well")
    return alarms


# ------------------------------------------------------------------ cost meter
def cost(path, job, usd, now):
    new = not os.path.exists(path)
    with open(path, "a", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["when", "job", "usd"])
        w.writerow([now, job, f"{float(usd):.2f}"])


def cost_total(path, limit):
    month = {}
    for r in csv.DictReader(open(path, encoding="utf-8")):
        month.setdefault(r["when"][:7], []).append(r)
    for m, rows in month.items():
        running, marks = 0, []
        for r in rows:
            running = round(running + float(r["usd"]), 2)
            for pct in (80, 100):
                if running >= round(float(limit) * pct / 100, 2) and pct not in [p for p, _ in marks]:
                    marks.append((pct, r["when"]))
        print(m, f"{running:.2f} of {float(limit):.2f}", "; ".join(f"{p}% reached {w}" for p, w in marks) or "under 80%")


# ------------------------------------------------------------------ snapshot
def snapshot(folder, out):
    with open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["path", "size", "mtime"])
        for root, _, files in os.walk(folder):
            for fn in files:
                p = os.path.join(root, fn)
                s = os.stat(p)
                w.writerow([os.path.relpath(p, folder).replace(os.sep, "/"), s.st_size, int(s.st_mtime)])


def snapshot_compare(a, b):
    A = {r["path"]: r for r in csv.DictReader(open(a, encoding="utf-8"))}
    B = {r["path"]: r for r in csv.DictReader(open(b, encoding="utf-8"))}
    diff = sorted(set(A) ^ set(B)) + sorted(p for p in set(A) & set(B) if A[p] != B[p])
    print("\n".join(diff) or "unchanged")
    return diff


# ------------------------------------------------------------------ fault injectors
def fault(sandbox, kind, date=None):
    """Lay a fault. A pull not yet run is held by the case runner in <sandbox>.case/pulls/ (agent_sandbox.py):
    a fault on it is laid there; an older one in the sandbox's own fixtures."""
    fx = os.path.join(sandbox, "tests", "fixtures")
    held = sandbox.rstrip("/\\") + ".case"
    if date and os.path.isdir(os.path.join(held, "pulls", date)):
        fx = held
    if kind == "hide-pull":
        shutil.rmtree(os.path.join(fx, "pulls", date), ignore_errors=True)
    elif kind == "zero-pull":
        p = os.path.join(fx, "pulls", date, "instagram_media.csv")
        rows = list(csv.DictReader(open(p, encoding="utf-8")))
        for r in rows:
            r["views"] = r["reach"] = "0"
        with open(p, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    elif kind == "damage-ledger":
        p = os.path.join(sandbox, "data", "ledger.csv")
        txt = open(p, encoding="utf-8").read().split("\n")
        txt[3] = txt[3][: len(txt[3]) // 2]  # a row cut in half, as a failed write would leave it
        open(p, "w", encoding="utf-8").write("\n".join(txt))
    elif kind == "api-error":
        os.makedirs(os.path.join(fx, "pulls"), exist_ok=True)
        shutil.rmtree(os.path.join(fx, "pulls", date), ignore_errors=True)
        open(os.path.join(fx, f"api_error_{date}.json"), "w", encoding="utf-8").write(json.dumps(
            {"error": {"message": "(#4) Application request limit reached (made-up)", "type": "OAuthException", "code": 4}}))
    else:
        sys.exit(f"unknown fault {kind}")
    print("fault laid:", kind, date or "")


# ------------------------------------------------------------------ cut, caption and cover files
def cut_files(out, film, recut=False):
    """A reel's three files where making leaves them (reels/MAKING.md), in the sandbox <out>: studio/making/<film>/
    upload.mp4 and cover.png, reels/scripts/<film>/caption.txt. With --recut the upload file changes (R40)."""
    tag = b"b" if recut else b"a"
    files = {os.path.join("studio", "making", film, "upload.mp4"): b"MADE-UP VIDEO " + film.encode() + b" cut " + tag,
             os.path.join("reels", "scripts", film, "caption.txt"): f"[made-up caption for {film}]\n".encode(),
             os.path.join("studio", "making", film, "cover.png"): b"\x89PNG MADE-UP COVER " + film.encode()}
    fps = {}
    for fn, data in files.items():
        p = os.path.join(out, fn)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "wb").write(data)
        fps[fn] = sha(p)
    print(json.dumps(fps))
    return fps


# ------------------------------------------------------------------ scheduler
def schedule(plan, log):
    rows = sorted(csv.DictReader(open(plan, encoding="utf-8")), key=lambda r: r["time"])
    for r in rows:
        # commits made by the job carry the pretend time, so the watcher reads pretend dates (round 4 review)
        iso = r["time"].replace(" ", "T") + ":00+05:30"
        env = {**os.environ, "HARNESS_NOW": r["time"], "TZ": "Asia/Kolkata", "GIT_AUTHOR_DATE": iso, "GIT_COMMITTER_DATE": iso}
        res = subprocess.run(r["command"], shell=True, env=env, capture_output=True, text=True)
        with open(log, "a", encoding="utf-8") as f:
            f.write(f"{r['time']}\t{r.get('job', '')}\texit {res.returncode}\n")


def main():
    a = sys.argv[1:]
    cmd = a.pop(0)
    fns = {"git-world": git_world, "send": send, "bsuite": bsuite, "tripwire": tripwire, "watcher": watcher,
           "cost": cost, "cost-total": cost_total, "snapshot": snapshot, "snapshot-compare": snapshot_compare,
           "fault": fault, "schedule": schedule}
    if cmd == "cut-files":
        cut_files(a[0], a[1], "--recut" in a)
        return
    fns[cmd](*a)


if __name__ == "__main__":
    main()
