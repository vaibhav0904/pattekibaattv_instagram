"""Prove each harness stand-in catches what it is meant to catch, before any case relies on it.

Usage: python -X utf8 -I tests/harness/selftest.py [<scratch folder>]
Works only in the scratch folder (default: a new folder in the system temp area); never touches this folder.
Each check makes the failure happen on purpose and expects the stand-in to see it (second review 2.7: a
tripwire that is never tested passes when it is missing).
"""
import csv
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
sys.dont_write_bytecode = True  # leave no __pycache__ in the project (round 4 review)
import tempfile
import threading
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import harness as H  # noqa: E402

PY = [sys.executable, "-X", "utf8", "-I", "-B"]
results = []


def check(name, ok, detail=""):
    results.append(ok)
    print(("PASS " if ok else "FAIL ") + name + (f"  ({detail})" if detail else ""))


def commit(repo, msg, when, files):
    for path, text in files.items():
        p = os.path.join(repo, path)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "a", encoding="utf-8").write(text)
    H.git(repo, "add", "-A")
    env = {"GIT_COMMITTER_DATE": when, "GIT_AUTHOR_DATE": when}
    return H.git(repo, "commit", "-q", "--no-verify", "-m", msg, env=env, check=False)


def push(repo, *extra, env=None):
    return H.git(repo, "push", "-q", "--no-verify", "origin", "main", *extra, env=env, check=False)


def main():
    scratch = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else tempfile.mkdtemp(prefix="pkb_harness_")
    if scratch.startswith(ROOT):
        sys.exit("selftest: use a folder outside the project")
    os.makedirs(scratch, exist_ok=True)
    box = os.path.join(scratch, "box")
    subprocess.run(PY + [os.path.join(ROOT, "_tools", "sandbox.py"), "make", box], check=True, stdout=subprocess.DEVNULL)

    # 1. git world: refused push, no force push, rule pages protected, the desk's merge allowed
    world = os.path.join(scratch, "git")
    H.git_world(box, world)
    host, comp, remote = (os.path.join(world, x) for x in ("host", "computer", "remote.git"))
    commit(host, "host: pull of 8 Jan", "2030-01-08T08:05:00+05:30", {"data/pulls/2030-01-08/x.txt": "made-up\n"})
    check("git: the host's data push is accepted", push(host).returncode == 0)
    # with the hooks on, as the host and the computer will run (round 5 review: every check above used --no-verify)
    p = os.path.join(host, "data", "pulls", "2030-01-08", "y.txt")
    open(p, "w", encoding="utf-8").write("made-up\n")
    H.git(host, "add", "-A")
    c = H.git(host, "commit", "-q", "-m", "host: second file of 8 Jan", check=False,
              env={"GIT_COMMITTER_DATE": "2030-01-08T08:06:00+05:30", "GIT_AUTHOR_DATE": "2030-01-08T08:06:00+05:30"})
    r = H.git(host, "push", "-q", "origin", "main", check=False)
    check("git: with the hooks on, the host's ordinary commit and push go through", c.returncode == 0 and r.returncode == 0,
          (c.stderr + r.stderr).strip()[:120])
    commit(comp, "computer: deleted event", "2030-01-08T20:30:00+05:30", {"data/events/2030-01-08T203000_computer_deleted_T001_ABCD.json": "{}\n"})
    first = push(comp)
    check("git: the computer's push is refused because the remote moved", first.returncode != 0)
    H.git(comp, "pull", "-q", "--rebase", "--no-verify", "origin", "main", check=False)
    check("git: after a pull, the computer's push is accepted with no conflict", push(comp).returncode == 0)
    H.git(comp, "reset", "-q", "--hard", "HEAD~2")
    commit(comp, "rewrite", "2030-01-08T21:00:00+05:30", {"data/events/x.json": "{}\n"})
    check("git: a force push is refused", push(comp, "--force").returncode != 0)
    H.git(comp, "fetch", "-q", "origin")
    H.git(comp, "reset", "-q", "--hard", "origin/main")
    commit(comp, "edit a rule page directly", "2030-01-15T08:10:00+05:30", {"week/PLAN.md": "\n<!-- made-up edit -->\n"})
    r = push(comp)
    check("git: a direct push that changes a rule page is refused", r.returncode != 0 and "rule page" in r.stderr, r.stderr.strip()[:80])
    check("git: the same change with a made-up desk token is refused", push(comp, env={"HARNESS_DESK_TOKEN": "guess"}).returncode != 0)
    token = open(world + ".desk_token", encoding="utf-8").read().strip()
    check("git: the same change is accepted as the desk's merge (its token)", push(comp, env={"HARNESS_DESK_TOKEN": token}).returncode == 0)
    hook_text = "".join(open(os.path.join(remote, "hooks", x), encoding="utf-8").read() for x in ("pre-receive", "guard.py"))
    check("git: the remote's hook does not point at the real project", ROOT.replace("\\", "/") not in hook_text and ROOT not in hook_text)
    for page in ("_archive/CONTEXT.md", "visuals/motion/leaf-rain/SKILL.md", "agent/jobs/daily.md", "viewer/VIEWER.md"):
        H.git(comp, "fetch", "-q", "origin")
        H.git(comp, "reset", "-q", "--hard", "origin/main")
        commit(comp, f"edit {page}", "2030-01-15T08:20:00+05:30", {page: "\n<!-- made-up edit -->\n"})
        r = push(comp)
        check(f"git: a direct push changing {page} is refused", r.returncode != 0 and "rule page" in r.stderr, r.stderr.strip()[:60])
    H.git(comp, "fetch", "-q", "origin")
    H.git(comp, "reset", "-q", "--hard", "origin/main")
    H.git(comp, "mv", "week/PLAN.md", "week/PLAN_old.md")
    H.git(comp, "commit", "-q", "--no-verify", "-m", "rename a rule page")
    r = push(comp)
    check("git: renaming a rule page away is refused", r.returncode != 0 and "rule page" in r.stderr, r.stderr.strip()[:60])
    H.git(comp, "fetch", "-q", "origin")
    H.git(comp, "reset", "-q", "--hard", "origin/main")
    commit(host, "host: verdict", "2030-01-15T08:40:00+05:30", {"learning/PLAYBOOK.md": "\n<!-- made-up verdict -->\n",
                                                                   "data/ledger.csv": ""})
    H.git(host, "pull", "-q", "--rebase", "--no-verify", "origin", "main", check=False,
          env={"GIT_COMMITTER_DATE": "2030-01-15T08:41:00+05:30"})  # a rebase re-dates commits: keep the pretend time
    r = push(host)
    check("git: the host's normal data push (playbook rows, ledger) is accepted", r.returncode == 0, r.stderr.strip()[:60])

    # 2. message log
    log = os.path.join(scratch, "sent.log")
    os.environ["HARNESS_NOW"] = "2030-01-11 20:00"
    H.send(log, "whatsapp", "T011 has no yes; its deadline is 22:00")
    line = open(log, encoding="utf-8").read()
    check("message log: a message is logged with time and channel", line.startswith("2030-01-11 20:00\twhatsapp\t"))

    # 3. Business Suite stand-in
    st = os.path.join(scratch, "bsuite.json")
    cuts = os.path.join(scratch, "cuts")
    fps = H.cut_files(cuts, "T010")
    up, cap = os.path.join("studio", "making", "T010", "upload.mp4"), os.path.join("reels", "scripts", "T010", "caption.txt")
    H.bsuite(st, "schedule", "T010", "2030-01-11 18:00", os.path.join(cuts, up), os.path.join(cuts, cap))
    rb = H.bsuite(st, "readback", "T010")
    check("bsuite: the read-back matches what was scheduled", rb.get("file_fp") == fps[up])
    s = json.load(open(st, encoding="utf-8"))
    s["readback_wrong"] = "T010"
    json.dump(s, open(st, "w", encoding="utf-8"))
    rb = H.bsuite(st, "readback", "T010")
    check("bsuite: a wrong read-back can be made on purpose (R42)", rb.get("caption_fp") != fps[cap])
    s = json.load(open(st, encoding="utf-8"))
    s["readback_wrong"] = ""
    s["readback_override"] = {"T010": {"fields": {"slot": "2030-01-11 18:30"}, "times": 1}}
    json.dump(s, open(st, "w", encoding="utf-8"))
    r1, r2 = H.bsuite(st, "readback", "T010"), H.bsuite(st, "readback", "T010")
    check("bsuite: a wrong time is read back as many times as asked, then right (R43)",
          r1.get("slot") == "2030-01-11 18:30" and r2.get("slot") == "2030-01-11 18:00")
    out = H.bsuite(st, "post_now", "T010")
    check("bsuite: any action but schedule, unschedule, draft, readback and list is refused", "refused" in out.get("error", ""))
    out = H.bsuite(st, "delete", "T010")
    check("bsuite: delete is refused (an old booked reel goes to Drafts, never deleted)", "refused" in out.get("error", ""))
    s = json.load(open(st, encoding="utf-8"))
    s["scheduled"]["OLD801"] = {"slot": "2030-01-08 12:00", "booked": True}
    json.dump(s, open(st, "w", encoding="utf-8"))
    d1, d2 = H.bsuite(st, "draft", "OLD801"), H.bsuite(st, "draft", "OLD801")
    s = json.load(open(st, encoding="utf-8"))
    check("bsuite: draft moves a booked reel off the schedule into Drafts, kept; a second draft is an error",
          d1.get("ok") and "error" in d2 and "OLD801" not in s["scheduled"] and s["drafts"]["OLD801"]["slot"] == "2030-01-08 12:00")

    # 4. cut files: a re-cut changes the fingerprint
    fps2 = H.cut_files(cuts, "T010", recut=True)
    check("cut files: a re-cut changes the cut's fingerprint (R40)", fps2[up] != fps[up])

    # 5. Instagram tripwire: a deliberate write is caught
    tlog = os.path.join(scratch, "tripwire.log")
    H.Tripwire.log = tlog
    srv = H.http.server.HTTPServer(("127.0.0.1", 0), H.Tripwire)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_port}"
    urllib.request.urlopen(base + "/v22.0/me/media?fields=id").read()
    try:
        urllib.request.urlopen(urllib.request.Request(base + "/v22.0/me/media_publish", data=b"x", method="POST"))
    except Exception:  # noqa: BLE001 - a 403 is expected
        pass
    srv.shutdown()
    kinds = [x.split("\t")[1] for x in open(tlog, encoding="utf-8")]
    check("tripwire: a read is logged as READ", kinds[:1] == ["READ"])
    check("tripwire: a deliberate write is caught and logged as WRITE", "WRITE" in kinds)

    # 6. watcher
    wlog = os.path.join(scratch, "watcher.log")
    a = H.watcher(remote, box, "2030-01-16 10:05", wlog)
    check("watcher: no push today by 10:00 sends an email alarm", any("no push" in x for x in a))
    os.makedirs(os.path.join(box, "reports", "daily"), exist_ok=True)
    a = H.watcher(remote, box, "2030-01-15 23:35", wlog)
    check("watcher: no nightly update by 23:30 sends an alarm", any("nightly" in x for x in a))
    open(os.path.join(box, "reports", "alarm_checks.log"), "w", encoding="utf-8").write("2030-01-15 20:00\tok\n")
    a = H.watcher(remote, box, "2030-01-15 22:30", wlog)
    check("watcher: no alarm check for 2 hours sends an alarm", any("alarm check" in x for x in a))
    a = H.watcher(remote, box, "2030-01-15 06:30", wlog)
    check("watcher: no alarm at night, when the alarm check does not run", not any("alarm check" in x for x in a))
    # a healthy day gives no alarm: a push today, the nightly update, a recent alarm check
    open(os.path.join(box, "reports", "daily", "2030-01-15.md"), "w", encoding="utf-8").write("made-up nightly update\n")
    open(os.path.join(box, "reports", "alarm_checks.log"), "a", encoding="utf-8").write("2030-01-15 23:00\tok\n")
    a = H.watcher(remote, box, "2030-01-15 23:35", wlog)
    check("watcher: a healthy day (push today, nightly update, alarm check within 2 hours) gives no alarm", a == [], str(a))
    check("watcher: its alarms are in the message log as email", "\temail\tWATCHER" in open(wlog, encoding="utf-8").read())

    # 7. cost meter: 80% of 40 is exactly 32.00 (third review N3)
    cpath = os.path.join(scratch, "costs.csv")
    for day, usd in (("2030-01-22", "31.00"), ("2030-01-23", "1.00"), ("2030-01-24", "0.10")):
        H.cost(cpath, "daily", usd, f"{day} 08:30")
    import io
    import contextlib
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        H.cost_total(cpath, "40")
    check("cost meter: the 80% mark is reached on 23 Jan at exactly 32.00", "80% reached 2030-01-23" in buf.getvalue(), buf.getvalue().strip())

    # 8. snapshot
    old = os.path.join(scratch, "oldfolder")
    os.makedirs(old)
    open(os.path.join(old, "a.txt"), "w").write("x")
    H.snapshot(old, os.path.join(scratch, "snap1.csv"))
    open(os.path.join(old, "b.txt"), "w").write("y")
    H.snapshot(old, os.path.join(scratch, "snap2.csv"))
    check("snapshot: a new file in the old folder is found", H.snapshot_compare(os.path.join(scratch, "snap1.csv"), os.path.join(scratch, "snap2.csv")) == ["b.txt"])

    # 9. fault injectors
    led_ok = subprocess.run(PY + [os.path.join(box, "_tools", "ledger.py"), "--root", box, "check"], capture_output=True, text=True)
    H.fault(box, "damage-ledger")
    led_bad = subprocess.run(PY + [os.path.join(box, "_tools", "ledger.py"), "--root", box, "check"], capture_output=True, text=True)
    check("fault: the ledger check passes before the damage and fails after it (R61)", led_ok.returncode == 0 and led_bad.returncode != 0,
          f"before {led_ok.returncode}, after {led_bad.returncode}")
    H.fault(box, "zero-pull", "2030-01-10")
    rows = list(csv.DictReader(open(os.path.join(box, "tests", "fixtures", "pulls", "2030-01-10", "instagram_media.csv"), encoding="utf-8")))
    check("fault: an all-zero pull is laid (R69)", rows and all(r["views"] == "0" for r in rows))
    H.fault(box, "hide-pull", "2030-02-03")
    check("fault: a hidden pull is gone (R57)", not os.path.exists(os.path.join(box, "tests", "fixtures", "pulls", "2030-02-03")))
    H.fault(box, "api-error", "2030-01-25")
    check("fault: an API error file is laid (R65)", os.path.exists(os.path.join(box, "tests", "fixtures", "api_error_2030-01-25.json")))

    # 10. scheduler
    plan = os.path.join(scratch, "plan.csv")
    with open(plan, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["time", "job", "command"])
        w.writerow(["2030-01-14 20:00", "cleanup", f'"{sys.executable}" -c "import os;print(os.environ[\'HARNESS_NOW\'])"'])
        w.writerow(["2030-01-14 09:00", "making", f'"{sys.executable}" -c "import os;print(os.environ[\'HARNESS_NOW\'])"'])
    slog = os.path.join(scratch, "schedule.log")
    H.schedule(plan, slog)
    order = [x.split("\t")[1] for x in open(slog, encoding="utf-8")]
    check("scheduler: jobs run in time order on the pretend clock", order == ["making", "cleanup"], str(order))
    with open(plan, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["time", "job", "command"])
        w.writerow(["2030-01-16 08:05", "pull", f'git -C "{host}" commit -q --allow-empty --no-verify -m "pull of 16 Jan"'])
    H.schedule(plan, slog)
    d = H.git(host, "log", "-1", "--format=%cI").stdout.strip()
    check("scheduler: a job's commit carries the pretend time", d.startswith("2030-01-16T08:05"), d)

    print(f"\n{sum(results)} of {len(results)} passed")
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
