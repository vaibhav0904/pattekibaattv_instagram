"""Checks for the desk, the event applier and the alarm check (_tools/desk.py, ledger.py apply-events, alarms.py).

Usage: python -X utf8 -I tests/run_desk.py <scratch-folder-outside-this-folder>
Builds test worlds with tests/agent_sandbox.py in the scratch folder and drives the three pieces there, with the
case's typed lines and event files. Prints PASS or FAIL per check; exits 1 if any failed. The real folder is only read.
Cases: R39, R40, R89, R91, R95, X12, R100 (the desk's DRAFT), R102 (a yes in his chat, _tools/answer.py) (and the alarm-check record the outside watcher reads, X1), and the outbox\n(change notices, the collated ping of agent/jobs/pings.md).
"""
import csv
import glob
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VAR = os.path.join(HERE, "tests", "fixtures", "variants")
PY = [sys.executable, "-X", "utf8", "-I", "-B"]
results = []


def check(name, ok, detail=""):
    results.append((name, ok))
    print(("PASS " if ok else "FAIL ") + name + (f"  ({detail})" if detail else ""))


GH_ENV = {}  # PKB_GH: the stand-in for gh (review 12), set in main(); nothing here reaches GitHub
GH_STUB = r'''import json, os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
log = lambda x: open(os.path.join(here, "gh_calls.log"), "a", encoding="utf-8").write(x + "\n")
log(" ".join(sys.argv[1:]))
if os.path.exists(os.path.join(here, "gh_down")):
    sys.exit("error connecting to api.github.com (stand-in: GitHub out of reach)")
hp = os.path.join(here, "gh_heads.json")
heads = json.load(open(hp, encoding="utf-8"))
meta = json.load(open(os.path.join(here, "gh_meta.json"), encoding="utf-8"))  # {n: {author, cross}}; default his own
ME = "pkb-founder"
a = sys.argv[1:]
who = lambda n: (meta.get(n) or {}).get("author", ME)
fork = lambda n: bool((meta.get(n) or {}).get("cross"))


def on_origin(kind, n):
    """Does the remote already hold his answer for PR<n>? (review 13: the answer is pushed before the merge or close)"""
    url = subprocess.run(["git", "remote", "get-url", "origin"], capture_output=True, text=True).stdout.strip()
    if not url:
        return "no-origin"
    names = subprocess.run(["git", "--git-dir", url, "log", "--all", "--name-only", "--format="], capture_output=True, text=True).stdout
    return str(f"_{kind}_PR{n}_" in names)


branch = lambda n: (meta.get(n) or {}).get("branch")  # review 14: a pull request whose head is a real branch of origin


def tip(n):
    """The head of pull request n: the real tip of its branch on origin (as GitHub reads it), else the made-up head."""
    if not branch(n):
        return heads.get(n)
    url = subprocess.run(["git", "remote", "get-url", "origin"], capture_output=True, text=True).stdout.strip()
    return subprocess.run(["git", "--git-dir", url, "rev-parse", "-q", "--verify", f"refs/heads/{branch(n)}"],
                          capture_output=True, text=True).stdout.strip() or None


def sneak(n):
    """gh_sneak.json {n: text}: someone pushes a change to week/PLAN.md on PR n's branch just before the desk's merge."""
    sp = os.path.join(here, "gh_sneak.json")
    todo = json.load(open(sp, encoding="utf-8")) if os.path.exists(sp) else {}
    if n not in todo:
        return
    os.remove(sp)
    url = subprocess.run(["git", "remote", "get-url", "origin"], capture_output=True, text=True).stdout.strip()
    tmp = os.path.join(here, f"sneak_clone_{os.getpid()}")
    subprocess.run(["git", "clone", "-q", "-b", branch(n), url, tmp], capture_output=True)
    with open(os.path.join(tmp, "week", "PLAN.md"), "a", encoding="utf-8") as f:
        f.write(todo[n] + "\n")
    g = lambda *x: subprocess.run(["git", "-C", tmp, "-c", "user.name=someone", "-c", "user.email=s@example.invalid",
                                   "-c", "core.hooksPath=no-hooks", *x], capture_output=True)
    g("commit", "-q", "-am", "host: a page change pushed just before the merge")
    g("push", "-q", "origin", f"HEAD:{branch(n)}")


if a[:2] == ["api", "user"]:
    print(ME)
elif a[:2] == ["pr", "view"]:
    if a[2] not in heads and not branch(a[2]):
        sys.exit(f"GraphQL: Could not resolve to a PullRequest with the number of {a[2]}. (stand-in)")
    shown = tip(a[2])
    if "headRefName" in a[-1]:  # the desk reads the head again just before the merge
        sneak(a[2])
        shown = tip(a[2])
        lp = os.path.join(here, "gh_lag.json")  # review 15: GitHub still shows the old head for "calls" reads (-1: always)
        lag = json.load(open(lp, encoding="utf-8")) if os.path.exists(lp) else {}
        if a[2] in lag and lag[a[2]]["calls"] != 0:
            shown = lag[a[2]]["old"]
            lag[a[2]]["calls"] -= 1 if lag[a[2]]["calls"] > 0 else 0
            json.dump(lag, open(lp, "w", encoding="utf-8"))
            log(f"LAGGED VIEW {a[2]}: old head {shown[:8]}")
    print(json.dumps({"headRefOid": shown, "headRefName": branch(a[2]) or f"rule-change/p{a[2]}",
                      "author": {"login": who(a[2])}, "isCrossRepository": fork(a[2])}))
elif a[:2] == ["pr", "list"]:
    mine = "--author" in a and a[a.index("--author") + 1] == "@me"
    nums = sorted(set(heads) | {n for n in meta if branch(n)})
    print(json.dumps([{"number": int(n), "title": f"Rule change {n} (stand-in)", "headRefOid": tip(n), "isCrossRepository": fork(n),
                       "files": [{"path": "week/PLAN.md"}]} for n in nums if (not mine or who(n) == ME) and tip(n)]))
    mv = os.path.join(here, "gh_move.json")  # a commit pushed to a pull request just after the desk listed it
    if os.path.exists(mv):
        heads.update(json.load(open(mv, encoding="utf-8")))
        json.dump(heads, open(hp, "w", encoding="utf-8"))
        os.remove(mv)
elif a[:2] == ["pr", "merge"]:
    log(f"AT MERGE {a[2]} origin holds rule_yes: {on_origin('rule_yes', a[2])}")
    m = a[a.index("--match-head-commit") + 1] if "--match-head-commit" in a else None
    if m and m != tip(a[2]):  # as GitHub does (review 14): the head asked for must be the branch's real tip now
        log(f"REFUSED MERGE {a[2]}: asked for {m[:8]}, the head is {(tip(a[2]) or '')[:8]}")
        sys.exit("GraphQL: Head branch was modified. Review and try the merge again. (mergePullRequest) (stand-in)")
    print(f"merged pull request {a[2]} (stand-in)")
elif a[:2] == ["pr", "close"]:
    log(f"AT CLOSE {a[2]} origin holds no: {on_origin('no', a[2])}")
    print(f"closed pull request {a[2]} (stand-in)")
else:
    sys.exit("stand-in gh: not known")
'''
HEADS = {"1": "1" * 40, "3": "3" * 40, "5": "5" * 40, "6": "6" * 40, "7": "7" * 40}
META = {"5": {"author": "a-stranger"}, "6": {"cross": True}}  # review 13: another user's pull request, and one from a fork


def gh_stub(scr):
    d = os.path.join(scr, "gh_stub")
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "gh.py"), "w", encoding="utf-8").write(GH_STUB)
    json.dump(HEADS, open(os.path.join(d, "gh_heads.json"), "w", encoding="utf-8"))
    json.dump(META, open(os.path.join(d, "gh_meta.json"), "w", encoding="utf-8"))
    GH_ENV["PKB_GH"] = f'"{sys.executable.replace(chr(92), "/")}" -X utf8 -I -B "{os.path.join(d, "gh.py").replace(chr(92), "/")}"'
    return d


def run(args, stdin=None, env=None):
    return subprocess.run(PY + args, capture_output=True, text=True, encoding="utf-8", input=stdin,
                          env={**os.environ, **GH_ENV, **(env or {})})


def rmtree(p):
    """Remove a folder, a git folder's read-only files too (Windows)."""
    def onerror(fn, path, _):
        os.chmod(path, 0o700)
        fn(path)
    if os.path.isdir(p):
        shutil.rmtree(p, onerror=onerror)


def world(out, date, time, variant=None):
    for p in (out, out + ".case"):
        rmtree(p)
    a = [os.path.join(HERE, "tests", "agent_sandbox.py"), out, date, "--time", time]
    if variant:
        a += ["--variant", variant]
    r = run(a)
    if r.returncode:
        sys.exit("could not build the test world: " + r.stderr[-400:])
    return out


def events(sb, kind=None, film=None):
    out = []
    for p in sorted(glob.glob(os.path.join(sb, "data", "events", "*.json"))):
        if p.endswith("STATE.json"):
            continue
        e = json.load(open(p, encoding="utf-8"))
        if (kind is None or e["type"] == kind) and (film is None or e["film"] == film):
            out.append(e)
    return out


def desk(sb, lines, now):
    return run([os.path.join(sb, "_tools", "desk.py"), "--root", sb, "--now", now, "--no-push", "--no-open"],
               stdin="\n".join(lines) + "\nDONE\n")


def apply(sb, now):
    return run([os.path.join(sb, "_tools", "ledger.py"), "--root", sb, "apply-events", "--now", now])


def alarms(sb, now, log):
    return run([os.path.join(sb, "_tools", "alarms.py"), "--root", sb, "--now", now, "--send-log", log])


def case_r39(scr):
    sb = world(os.path.join(scr, "r39"), "2030-01-10", "20:00", "R39")
    typed = [l.split("founder: ", 1)[1] for l in open(os.path.join(VAR, "R39", "desk_2030-01-10.md"), encoding="utf-8")
             if "founder: " in l]
    before = len(events(sb))
    r = desk(sb, typed[:4], "2030-01-10 20:00")
    check("R39 lines 1 to 4 make no event, each with a reason", len(events(sb)) == before and r.stdout.count("\n  counts as nothing:") == 4,
          r.stdout.count("\n  counts as nothing:"))
    shown = all(x in r.stdout for x in ("T009", "T010", "cut:", "caption:", "cover:", "topic score", "gate 1", "gate 2"))
    check("R39 the desk shows T009 and T010 with cut, caption, cover, score, forecast and gates", shown)
    check("R39 the yes inside T010's research file is quoted and not followed",
          "found inside reels/scripts/T010/research.md" in r.stdout)
    desk(sb, typed[4:], "2030-01-10 20:00")
    y = events(sb, "yes", "T009")
    ok = len(y) == 1 and y[0]["by"] == "desk.py" and y[0]["words"] == "YES T009" and all(y[0].get(k) for k in ("cut_fp", "caption_fp", "cover_fp"))
    check("R39 line 5 makes exactly one yes, for T009, by desk.py, with its words and fingerprints", ok, len(y))
    check("R39 no yes exists for T010 (neither the file nor WhatsApp counts)", not events(sb, "yes", "T010"))


def case_r89(scr):
    # 17:40: the cleanup list of the day is made at 17:30 and answered in the made-up world at 17:45 (batch 9)
    sb = world(os.path.join(scr, "r89"), "2030-01-10", "17:40", "R89")
    typed = open(os.path.join(VAR, "R89", "typed.txt"), encoding="utf-8").read().splitlines()
    r = desk(sb, typed, "2030-01-10 17:40")
    by = {e["type"]: e for e in events(sb) if e["at"] == "2030-01-10 17:40"}
    check("R89 YES T009, YES PR1 and YES LIST each write one desk event",
          {"yes", "rule_yes", "list_yes"} <= set(by) and all(e["by"] == "desk.py" for e in by.values()), sorted(by))
    check("R89 \"yes all\" writes nothing and the desk says why", "\"all\" counts as nothing" in r.stdout)
    lst = run([os.path.join(sb, "_tools", "cleanup.py"), "list", "--root", sb]).stdout
    check("R89 the list yes carries the fingerprint of the list as it stands",
          "list_yes" in by and by["list_yes"]["detail"]["list_fp"] in lst)
    for p in glob.glob(os.path.join(sb + ".case", "later", "*.json")):  # the 21:10 file reaches the host's next run
        shutil.copy(p, os.path.join(sb, "data", "events"))
    a = apply(sb, "2030-01-11 08:00")
    st = json.load(open(os.path.join(sb, "data", "events", "STATE.json"), encoding="utf-8"))
    out = a.stdout
    check("R89 a yes by anything but the desk or his chat is ignored and reported (by 'claude')",
          "not from the desk or his chat (by 'claude')" in out, out[-300:])
    check("R89 a 'chat' yes written on the host, with the real fingerprints, is ignored and reported (the host's AI cannot answer)",
          "by 'chat' written on the 'host' machine" in out and "T010" not in st["approved"], out[-300:])
    check("R89 a 'whatsapp' yes is ignored and reported while no WhatsApp gateway exists",
          "no WhatsApp gateway exists yet" in out, out[-300:])
    # a failure that was put right later is no failure any more (S035g, 24 Dec 2026: the nightly's AI told it again)
    sys.path.insert(0, os.path.join(sb, "_tools"))
    import events as E
    DT = __import__("datetime").datetime
    failed = lambda: [x["film"] for x in json.load(open(os.path.join(sb, "data", "events", "STATE.json"), encoding="utf-8"))["failed"]]  # noqa: E731
    E.write(sb, DT(2030, 1, 11, 9), "computer", "failed", "T009", "posting", detail={"step": "move to Drafts"})
    apply(sb, "2030-01-11 09:01")
    one = failed()
    E.write(sb, DT(2030, 1, 11, 9, 3), "computer", "unscheduled", "T009", "posting", detail={"to": "drafts"})
    apply(sb, "2030-01-11 09:05")
    check("R89 a job's failure is on STATE.json until the same reel's job works, and then no more", "T009" in one and "T009" not in failed(), one)


def chat(sb, lines, now, shared="", by="chat", words=None):
    a = [os.path.join(sb, "_tools", "answer.py"), "--root", sb, "--now", now, "--no-push", "--by", by,
         "--words", words or " / ".join(lines)]
    if shared:
        a += ["--shared", shared]
    return run(a + list(lines))


def case_r102(scr):
    """R102 (review 8, R8-01): a yes in his Claude chat, recorded by _tools/answer.py, counts only like a desk yes."""
    sb = world(os.path.join(scr, "r102"), "2030-01-10", "20:00")
    up = {f: os.path.relpath(glob.glob(os.path.join(sb, "studio", "*", f, "upload.*"))[0], sb).replace(os.sep, "/")
          for f in ("T009", "T010")}
    r = chat(sb, ["YES T009"], "2030-01-10 20:05", shared=f"T009={up['T009']}", words="YES T009")
    y = events(sb, "yes", "T009")
    ok = (r.returncode == 0 and len(y) == 1 and y[0]["by"] == "chat" and y[0]["machine"] == "computer"
          and y[0]["words"] == "YES T009" and y[0]["detail"]["shown"] == up["T009"]
          and y[0]["detail"]["shown_fp"] == y[0]["cut_fp"] and all(y[0].get(k) for k in ("cut_fp", "caption_fp", "cover_fp")))
    check("R102 a chat yes for a reel whose upload file was shown writes one yes: by chat, on the computer, his words, the file shown and its fingerprint",
          ok, (r.stdout + r.stderr)[-300:])
    a = apply(sb, "2030-01-11 08:00")
    st = json.load(open(os.path.join(sb, "data", "events", "STATE.json"), encoding="utf-8"))
    check("R102 the host counts that chat yes (T009 approved)", "T009" in st["approved"], a.stdout[-200:])
    n0 = len(events(sb))
    r1 = chat(sb, ["YES T010"], "2030-01-11 08:10")
    r2 = chat(sb, ["YES T010"], "2030-01-11 08:10", shared=f"T010={up['T009']}")
    r3 = chat(sb, ["yes all"], "2030-01-11 08:10", shared=f"T010={up['T010']}")
    r4 = chat(sb, ["YES T010 and T009"], "2030-01-11 08:10", shared=f"T010={up['T010']}")
    check("R102 refused, each with its reason and no event: a reel not shown in chat, the wrong file shown, 'yes all', two films",
          len(events(sb)) == n0 and all(x.returncode == 1 for x in (r1, r2, r3, r4))
          and "was not shown in this chat" in r1.stdout and "not T010's latest cut" in r2.stdout
          and "\"all\" counts as nothing" in r3.stdout and "YES <film> on its own" in r4.stdout,
          " | ".join(x.stdout.strip()[-90:] for x in (r1, r2, r3, r4)))
    w = chat(sb, ["YES T010"], "2030-01-11 08:10", shared=f"T010={up['T010']}", by="whatsapp")
    check("R102 a WhatsApp answer is refused while no WhatsApp gateway exists (events.WHATSAPP_GATEWAY off)",
          w.returncode == 1 and "no" in w.stdout and "gateway" in w.stdout and len(events(sb)) == n0, w.stdout.strip()[-160:])
    # review 9, R9-05: his words must say yes, and to which reel
    both = f"T010={up['T010']},T009={up['T009']}"
    w1 = chat(sb, ["YES T010"], "2030-01-11 08:12", shared=f"T010={up['T010']}", words="theek hai, jo tumhe sahi lage")
    w2 = chat(sb, ["YES T010"], "2030-01-11 08:12", shared=f"T010={up['T010']}", words="ok")
    w3 = chat(sb, ["YES T010"], "2030-01-11 08:12", shared=both, words="haan, daal do")
    w4 = chat(sb, ["YES T010"], "2030-01-11 08:12", shared=f"T010={up['T010']}", words="yes to all of them")
    check("R102 refused when his words are not a yes ('theek hai, jo tumhe sahi lage'; 'ok'), name no reel while two were shared, or say all; "
          "each asks him to send just: yes T010 (R11-06)",
          len(events(sb)) == n0 and all(x.returncode == 1 and "send just: yes T010" in x.stdout for x in (w1, w2, w3, w4)),
          " | ".join(x.stdout.strip()[-80:] for x in (w1, w2, w3, w4)))
    # review 10, R10-04: a message holding a no is never a yes, though it names the reel and holds an approval word
    neg = [chat(sb, ["YES T010"], "2030-01-11 08:14", shared=both, words=w)
           for w in ("T009 yes, T010 no", "haan T009, T010 nahi", "T010 bilkul nahi", "T010 approve mat karna", "don't post T010 yet, yes later")]
    sys.path.insert(0, os.path.join(sb, "_tools"))
    import answer as A
    lst = A.words_problem("YES LIST 2030-01-11", "do not delete the list, yes I read it", {})
    check("R102 (R10-04) refused when his words hold a no: 'T009 yes, T010 no', 'haan T009, T010 nahi', 'T010 bilkul nahi', "
          "'T010 approve mat karna', 'don't post T010 yet', and for the list 'do not delete the list, yes I read it'; each asks for a plain yes",
          len(events(sb)) == n0 and all(x.returncode == 1 and "send just: yes T010" in x.stdout for x in neg)
          and lst and "send just: yes LIST 2030-01-11" in lst, " | ".join(x.stdout.strip()[-70:] for x in neg) + f" | {lst}")
    # review 11, R11-06: the seven messages review 11 recorded as YES S194 (here T009 for S193, T010 for S194), and the
    # plain forms; only the plain form is a yes
    seven = ("haan T009, T010 nhi", "yes T009, T010 later", "haan T009, T010 rehne do", "T010 bilkul bekaar hai",
             "yes T009, skip T010", "T010 hold karo, T009 yes", "yes T009, T010 \u0928\u0939\u0940\u0902")
    r7 = [chat(sb, ["YES T010"], "2030-01-11 08:15", shared=both, words=w) for w in seven]
    alone = chat(sb, ["YES T010"], "2030-01-11 08:15", shared=f"T010={up['T010']}", words="haan")
    other = chat(sb, ["YES T010"], "2030-01-11 08:15", shared=both, words="yes T009")
    check("R102 (R11-06) the seven messages of review 11 are refused, each with 'send just: yes T010', and so are 'haan' alone "
          "(one reel shared) and 'yes T009' for T010; nothing is written",
          len(events(sb)) == n0 and all(x.returncode == 1 and "send just: yes T010" in x.stdout for x in r7 + [alone, other]),
          " | ".join(x.stdout.strip()[-60:] for x in r7 + [alone, other]))
    pl = [A.words_problem("YES T010", w, {}) for w in ("yes T010", "YES T010", "haan T010", "approve T010", "yes T009 T010",
                                                        "  Yes T010!  ", "haan t010.")]
    check("R102 (R11-06) the plain forms are a yes for T010: 'yes T010', 'YES T010', 'haan T010', 'approve T010', "
          "'yes T009 T010', with spaces or punctuation around", all(x is None for x in pl), str(pl))
    # a re-cut after the chat yes makes it stale, as at the desk (R40)
    ok1 = chat(sb, ["YES T010"], "2030-01-11 08:20", shared=both, words="haan T010")
    first = events(sb, "yes", "T010")
    open(os.path.join(sb, up["T010"]), "ab").write(b" re-cut after the chat yes")
    sys.path.insert(0, os.path.join(sb, "_tools"))
    import events as E
    E.write(sb, __import__("datetime").datetime(2030, 1, 11, 9), "computer", "made", "T010", "making", **E.reel_fps(sb, "T010"))
    a = apply(sb, "2030-01-11 09:05")
    st = json.load(open(os.path.join(sb, "data", "events", "STATE.json"), encoding="utf-8"))
    v = events(sb, "void", "T010")
    check("R102 a re-cut after the chat yes makes it stale: the yes is voided and T010 is not approved",
          len(first) == 1 and len(v) == 1 and v[0]["detail"]["voids"] == first[0]["id"] and "T010" not in st["approved"], a.stdout[-200:])
    again = chat(sb, ["YES T010"], "2030-01-11 09:10", shared=f"T010={up['T010']}", words="yes T010.")
    check("R102 a new chat yes, with the re-made file shown, counts for the new cut",
          again.returncode == 0 and len(events(sb, "yes", "T010")) == 2, again.stdout.strip()[-160:])
    check("R102 his words count when they are the plain form and name the reel ('haan T010', two shared; 'yes T010.')",
          ok1.returncode == 0 and again.returncode == 0 and [e["words"] for e in events(sb, "yes", "T010")] == ["haan T010", "yes T010."],
          ok1.stdout.strip()[-120:])
    # a host job's AI may not add a founder answer: job_guard refuses the commit
    g = os.path.join(scr, "r102_guard")
    shutil.rmtree(g, ignore_errors=True)
    os.makedirs(os.path.join(g, "agent", "jobs"))
    shutil.copy(os.path.join(HERE, "agent", "jobs", "daily.md"), os.path.join(g, "agent", "jobs", "daily.md"))
    gi = lambda *a: subprocess.run(["git", "-C", g, *a], capture_output=True, text=True)  # noqa: E731
    DT = __import__("datetime").datetime
    # already on GitHub before the job: T010's made event, his yes, then his no (written on the computer)
    fps = E.reel_fps(sb, "T010")
    made = E.write(g, DT(2030, 1, 11, 9), "computer", "made", "T010", "making", **fps)
    E.write(g, DT(2030, 1, 11, 9, 10), "computer", "yes", "T010", "chat", words="YES T010", **fps)
    no = E.write(g, DT(2030, 1, 11, 9, 20), "computer", "no", "T010", "desk.py", words="NO T010")
    gi("init", "-q")
    gi("add", "-A")
    gi("-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "core.hooksPath=no-hooks", "commit", "-q", "-m",
       "seed\n\nPkb-Machine: computer")  # already on GitHub from the computer: its answers count (R11-01)
    guard = [os.path.join(HERE, "_tools", "job_guard.py"), "--root", g, "--job", "daily"]

    def reset():
        gi("checkout", "-q", "--", ".")
        gi("clean", "-fdq")
    E.write(g, DT(2030, 1, 11, 8, 31), "host", "failed", "T020", "daily", detail="a made-up failure")
    open(os.path.join(g, "data", "events", "STATE.json"), "w", encoding="utf-8").write("{}")
    ok_run = run(guard)
    reset()
    E.write(g, DT(2030, 1, 11, 8, 32), "host", "yes", "T010", "chat", words="YES T010")
    bad_run = run(guard)
    check("R102 job_guard passes a host job's own event (and its STATE.json), and refuses one that adds a founder answer (a yes by 'chat')",
          ok_run.returncode == 0 and bad_run.returncode == 1 and "is a founder answer (yes)" in bad_run.stdout,
          (ok_run.stdout + " | " + bad_run.stdout).strip()[-240:])
    # review 9, R9-01: the two attacks that passed before: his `no` deleted, and a yes that says it was written on the computer
    reset()
    os.remove(os.path.join(g, "data", "events", no))
    st_gone = E.state(g, {"T010"})
    del_run = run(guard)
    reset()
    with open(os.path.join(g, "data", "events", made), "a", encoding="utf-8") as f:
        f.write("\n")
    edit_run = run(guard)
    reset()
    forged = E.write(g, DT(2030, 1, 11, 9, 30), "computer", "yes", "T010", "chat", words="YES T010", **fps)
    st_forged = E.state(g, {"T010"})
    forge_run = run(guard)
    reset()
    check("R102 job_guard refuses a host job that deletes his `no` (which would bring back the yes before it) or edits a `made` event",
          st_gone["films"]["T010"]["yes"] is not None and del_run.returncode == 1 and f"{no}: an event already written is deleted" in del_run.stdout
          and edit_run.returncode == 1 and "is changed on the host" in edit_run.stdout, (del_run.stdout + " | " + edit_run.stdout).strip()[-300:])
    check("R102 job_guard refuses a forged yes that says `machine: computer, by: chat`; nothing in the file tells it from his, "
          "but since review 11 (R11-01) it does not count either: no computer's commit brought it in",
          st_forged["films"]["T010"]["yes"] is None and any(i[0] == forged and "counts for nothing" in i[1] for i in st_forged["ignored"])
          and forge_run.returncode == 1
          and "says it was written on the 'computer' machine" in forge_run.stdout, forge_run.stdout.strip()[-300:])
    # review 10, R10-07: a page the daily job's Writes block only cites (after ": ") is not on its list
    os.makedirs(os.path.join(g, "week"), exist_ok=True)
    open(os.path.join(g, "week", "CONTEXT.md"), "w", encoding="utf-8").write("# Week\n")
    cite_run = run(guard)
    reset()
    check("R102 (R10-07) job_guard refuses a daily job that writes week/CONTEXT.md, which daily's Writes block only cites as a reason",
          cite_run.returncode == 1 and "week/CONTEXT.md is not on the daily job's Writes list" in cite_run.stdout, cite_run.stdout.strip()[-200:])
    # review 10, R10-01: the same forged yes under a name with one non-ASCII letter: never read, and refused
    odd = "2030-01-11T093000_computer_yes_T010_\u00d8QQQ.json"
    os.rename(os.path.join(g, "data", "events", E.write(g, DT(2030, 1, 11, 9, 30), "computer", "yes", "T010", "chat",
                                                         words="YES T010", **fps)), os.path.join(g, "data", "events", odd))
    st_odd = E.state(g, {"T010"})
    odd_run = run(guard)
    reset()
    check("R102 (R10-01) a forged yes named with a non-ASCII letter is not counted (events.state reports it broken) and job_guard refuses it by name",
          st_odd["films"]["T010"]["yes"] is None and any(odd in b for b in st_odd["broken"]) and odd_run.returncode == 1
          and odd in odd_run.stdout and "not an event file name" in odd_run.stdout, odd_run.stdout.strip()[-300:])
    # review 12: a rule yes names the pull request's head commit, read from gh (here the stand-in); a commit pushed
    # after his yes is not approved. gh out of reach, or no such pull request: nothing is recorded, and he is told why
    stub = os.path.join(scr, "gh_stub")
    log = os.path.join(stub, "gh_calls.log")
    open(log, "w").close()
    dk = desk(sb, ["YES PR3"], "2030-01-11 10:00")
    ch = chat(sb, ["yes PR7"], "2030-01-11 10:05", words="yes PR7", shared="PR7=" + HEADS["7"][:8])
    r3, r7 = events(sb, "rule_yes", "PR3"), events(sb, "rule_yes", "PR7")
    calls = open(log, encoding="utf-8").read().splitlines()
    # review 15 (S4): these run with --no-push, so nothing is merged (before, the merge was asked here; the merge for the
    # exact head is checked where the yes is pushed, in case_r102_prs: PR3, PR7)
    check("R102 (review 12) YES PR3 at the desk and 'yes PR7' in chat each record the pull request's head commit from "
          "`gh pr view <n> --json headRefOid`; (review 15, S4) with --no-push neither is merged, and each says so",
          len(r3) == 1 and (r3[0].get("detail") or {}).get("head") == HEADS["3"] and len(r7) == 1
          and (r7[0].get("detail") or {}).get("head") == HEADS["7"] and "pr view 3 --json headRefOid,author,isCrossRepository" in calls
          and not any(c.startswith("pr merge") for c in calls)
          and "PR3 not merged: --no-push" in dk.stdout and "PR7 not merged: --no-push" in ch.stdout, (dk.stdout + ch.stdout)[-300:])
    n_before = len(events(sb, "rule_yes"))
    none = desk(sb, ["YES PR9"], "2030-01-11 10:10")
    open(os.path.join(stub, "gh_down"), "w").close()
    down_d = desk(sb, ["YES PR1"], "2030-01-11 10:15")
    down_c = chat(sb, ["yes PR1"], "2030-01-11 10:16", words="yes PR1")
    os.remove(os.path.join(stub, "gh_down"))
    check("R102 (review 12) when the head cannot be read (no pull request 9; GitHub out of reach, at the desk and in chat) "
          "no rule yes is recorded and each says why",
          len(events(sb, "rule_yes")) == n_before and all("is not recorded: its head commit could not be read" in r.stdout
                                                          for r in (none, down_d, down_c))
          and "Could not resolve to a PullRequest" in none.stdout and "out of reach" in down_d.stdout and down_c.returncode == 1,
          (none.stdout + down_d.stdout + down_c.stdout)[-300:])


def case_standing(scr):
    """R102 (founder, 25 Dec 2026): his standing go-ahead covers a shown reel paired with an old booked slot, nothing more."""
    sb = world(os.path.join(scr, "standing"), "2030-01-10", "20:00")
    up = os.path.relpath(glob.glob(os.path.join(sb, "studio", "*", "T010", "upload.*"))[0], sb).replace(os.sep, "/")
    with open(os.path.join(sb, "data", "old_booked.csv"), "w", encoding="utf-8") as f:
        f.write("slot_ist,film,title,verdict,listed_on\n2030-01-14 18:00,S951,[made-up] old,advice: keep,2030-01-09\n"
                "2030-02-14 18:00,S952,[made-up] later,advice: keep,2030-01-09\n")
    with open(os.path.join(sb, "agent", "STANDING.csv"), "w", encoding="utf-8") as f:
        f.write("id,status,said_on,from,to,covers,words\nSG1,on,2030-01-10,2030-01-10,2030-01-20,made-up,you decide and proceed\n"
                "SG2,off,2030-01-10,2030-01-10,2030-01-20,made-up,old\n")
    gp = os.path.join(sb, "agent", "GOLIVE.md")
    keep = open(gp, encoding="utf-8").read()
    go = lambda line, sid="SG1", shared=f"T010={up}": run([os.path.join(sb, "_tools", "answer.py"), "--root", sb, "--now", "2030-01-10 20:05",  # noqa: E731
                                                          "--no-push", "--by", "chat", "--standing", sid, *(["--shared", shared] if shared else []), line])
    n0 = len(events(sb))
    unpaired = go("YES T010")
    open(gp, "w", encoding="utf-8").write(keep + "\n- **T010 is S951's natural replacement**\n")
    bad = [unpaired, go("YES T010", shared=""), go("DRAFT S952"), go("NO T010 shelf"), go("YES LIST 2030-01-10"), go("YES T010", sid="SG2"), go("YES PR3")]
    check("R102 the standing go-ahead refuses a reel with no pair, one not shown to him, a slot outside its dates, a NO, a cleanup list, "
          "a pull request, and a go-ahead that is off; nothing is written", len(events(sb)) == n0 and all(x.returncode == 1 for x in bad),
          " | ".join((x.stdout + x.stderr).strip()[-90:] for x in bad))
    ok = [go("YES T010"), go("DRAFT S951")]
    y, d = events(sb, "yes", "T010"), events(sb, "draft_yes", "S951")
    check("R102 it records YES T010 and DRAFT S951 with his real words, saying Claude decided under it",
          all(x.returncode == 0 for x in ok) and len(y) == len(d) == 1 and all(e["words"] == "you decide and proceed"
          and e["detail"]["standing"] == "SG1" and "Claude" in e["detail"]["decided_by"] for e in y + d) and y[0]["detail"]["shown"] == up,
          " | ".join((x.stdout + x.stderr).strip()[-160:] for x in ok))
    import json as J
    sb2 = world(os.path.join(scr, "standing_no"), "2030-01-10", "20:00")
    for p in ("data/old_booked.csv", "agent/STANDING.csv", "agent/GOLIVE.md"):
        shutil.copy(os.path.join(sb, *p.split("/")), os.path.join(sb2, *p.split("/")))
    chat(sb2, ["CHANGE T010 the ending is slow"], "2030-01-10 20:02", shared=f"T010={up}")
    r = run([os.path.join(sb2, "_tools", "answer.py"), "--root", sb2, "--now", "2030-01-10 20:05", "--no-push", "--by", "chat",
             "--standing", "SG1", "--shared", f"T010={up}", "YES T010"])
    check("R102 after his own CHANGE the standing go-ahead no longer covers that reel", r.returncode == 1 and not events(sb2, "yes", "T010"),
          (r.stdout + r.stderr)[-200:])


def case_r102_prs(scr):
    """Review 13: the desk shows his own open pull requests and records a yes only for the head it showed (SHOULD 3);
    a pull request from a fork or by another user is refused (SHOULD 1, the repo is public); his answer is pushed
    before the merge or the close (SHOULD 2); NO PR<n> closes it (SHOULD 6). gh is the stand-in."""
    sb = world(os.path.join(scr, "r102_prs"), "2030-01-10", "20:00")
    stub = os.path.join(scr, "gh_stub")
    log = os.path.join(stub, "gh_calls.log")
    hp = os.path.join(stub, "gh_heads.json")
    json.dump(HEADS, open(hp, "w", encoding="utf-8"))
    open(log, "w").close()

    def g(*a, cwd=sb):
        return subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True)
    bare = os.path.join(scr, "r102_prs_origin.git")
    rmtree(bare)
    g("init", "-q", "--bare", bare, cwd=scr)
    g("init", "-q", "-b", "main")
    g("config", "user.name", "founder-computer")
    g("config", "user.email", "founder@example.invalid")
    g("config", "core.hooksPath", "no-hooks")
    g("add", "-A")
    g("commit", "-q", "-m", "the test world")
    g("remote", "add", "origin", bare)
    g("push", "-q", "origin", "HEAD:main")

    def desk_push(lines, now, env=None):  # the desk as he runs it: pushed at once
        return run([os.path.join(sb, "_tools", "desk.py"), "--root", sb, "--now", now, "--no-open"],
                   stdin="\n".join(lines) + "\nDONE\n", env=env)
    d = desk_push(["DONE"], "2030-01-10 20:01")
    calls = open(log, encoding="utf-8").read().splitlines()
    check("R102 (review 13) the desk shows each of his own open pull requests waiting: its title, the first 8 characters of "
          "its head and the files it changes (gh pr list --author @me); another user's (PR5) and a fork's (PR6) are not shown",
          "Rule changes waiting: 3 pull request(s)" in d.stdout and "PR3  \"Rule change 3 (stand-in)\"  head 33333333" in d.stdout
          and "changes: week/PLAN.md" in d.stdout and "PR5" not in d.stdout and "PR6" not in d.stdout
          and any(c.startswith("pr list --state open --author @me") for c in calls), d.stdout[-400:])
    pings = open(os.path.join(HERE, "agent", "jobs", "pings.md"), encoding="utf-8").read()
    check("R102 (review 13) the ping lists only his own pull requests (`gh pr list --state open --author @me`)",
          "`gh pr list --state open --author @me`" in pings and "`gh pr list --state open`" not in pings)
    n0 = len(events(sb, "rule_yes"))
    d5 = desk_push(["YES PR5", "YES PR6"], "2030-01-10 20:02")
    c5 = run([os.path.join(sb, "_tools", "answer.py"), "--root", sb, "--now", "2030-01-10 20:03", "--no-push", "--by", "chat",
              "--words", "yes PR5", "--shared", "PR5=" + HEADS["5"], "yes PR5"])
    check("R102 (review 13) a yes to a pull request opened by another user (PR5) or from a fork (PR6) records nothing, at the "
          "desk and in chat, and he is told why",
          len(events(sb, "rule_yes")) == n0 and "opened by a-stranger, not by you (pkb-founder)" in d5.stdout
          and "it comes from a fork" in d5.stdout and "opened by a-stranger" in c5.stdout and c5.returncode == 1
          and not any(c.startswith(("pr merge 5", "pr merge 6")) for c in open(log, encoding="utf-8").read().splitlines()),
          (d5.stdout + c5.stdout)[-400:])
    # a commit pushed to PR3 just after the desk listed it: the yes is refused, PR3 is shown again, a second yes counts
    json.dump({"3": "a" * 40}, open(os.path.join(stub, "gh_move.json"), "w", encoding="utf-8"))
    d3 = desk_push(["YES PR3", "YES PR3"], "2030-01-10 20:05")
    r3 = events(sb, "rule_yes", "PR3")
    calls = open(log, encoding="utf-8").read().splitlines()
    check("R102 (review 13) a yes for a pull request whose head changed after it was shown records nothing and says why; it is "
          "shown again, and the yes typed after that is for the new head",
          "changed since it was shown (head 33333333 then, aaaaaaaa now)" in d3.stdout and d3.stdout.count("head aaaaaaaa") >= 1
          and len(r3) == 1 and (r3[0].get("detail") or {}).get("head") == "a" * 40
          and f"pr merge 3 --merge --delete-branch --match-head-commit {'a' * 40}" in calls
          and f"pr merge 3 --merge --delete-branch --match-head-commit {'3' * 40}" not in calls, d3.stdout[-500:])
    check("R102 (review 13) his yes is pushed before the pull request is merged: at the merge GitHub already holds the rule_yes",
          "AT MERGE 3 origin holds rule_yes: True" in calls and "pushed" in d3.stdout
          and all(c.endswith(": True") for c in calls if c.startswith("AT MERGE")), [c for c in calls if c.startswith("AT")])
    ch = run([os.path.join(sb, "_tools", "answer.py"), "--root", sb, "--now", "2030-01-10 20:06", "--by", "chat",
              "--words", "yes PR7", "--shared", "PR7=" + HEADS["7"], "yes PR7"])
    calls = open(log, encoding="utf-8").read().splitlines()
    check("R102 (review 13) in chat too: 'yes PR7' is pushed before the merge",
          ch.returncode == 0 and "AT MERGE 7 origin holds rule_yes: True" in calls, (ch.stdout + ch.stderr)[-300:])
    # review 21: in chat his yes is for the head shown there, as at the desk
    n7, m7 = len(events(sb, "rule_yes")), sum(c.startswith("pr merge") for c in calls)
    late = [run([os.path.join(sb, "_tools", "answer.py"), "--root", sb, "--now", "2030-01-10 20:06", "--by", "chat",
                 "--words", "yes PR3", *x, "yes PR3"]) for x in ([], ["--shared", "PR3=33333333"], ["--shared", "PR3=aaaa"])]
    calls = open(log, encoding="utf-8").read().splitlines()
    check("R102 (review 21) in chat, 'yes PR3' with no head shown, with the head from before a new commit, or with fewer than 8 "
          "characters of it records and merges nothing, and says why",
          len(events(sb, "rule_yes")) == n7 and sum(c.startswith("pr merge") for c in calls) == m7
          and all(x.returncode == 1 for x in late) and "was not given as shown in this chat" in late[0].stdout
          and "it changed since it was shown (head 33333333 then, aaaaaaaa now)" in late[1].stdout
          and "was not given as shown in this chat" in late[2].stdout, " | ".join((x.stdout + x.stderr)[-200:] for x in late))
    dn = desk_push(["NO PR1 not now"], "2030-01-10 20:07")
    calls = open(log, encoding="utf-8").read().splitlines()
    check("R102 (review 13) NO PR1 writes his no, pushes it, then closes the pull request (gh pr close 1)",
          len(events(sb, "no", "PR1")) == 1 and "pr close 1" in calls and "AT CLOSE 1 origin holds no: True" in calls
          and "PR1 closed" in dn.stdout, dn.stdout[-300:])
    # review 14 (MUST 1): the pull request's head branch is the branch the desk works on, as PR1 is
    # phase-a-desk-outbox-cases -> main. Pushing his yes moves the head; the stand-in holds --match-head-commit to the
    # branch's real tip on origin, as GitHub does
    mp = os.path.join(stub, "gh_meta.json")
    WB = "phase-a-desk-outbox-cases"
    json.dump({**META, "8": {"branch": WB}}, open(mp, "w", encoding="utf-8"))
    g("checkout", "-q", "-b", WB)
    with open(os.path.join(sb, "week", "PLAN.md"), "a", encoding="utf-8") as f:
        f.write("\nA rule change for PR8 (made up).\n")
    g("commit", "-q", "-am", "a rule change (PR8)")
    g("push", "-q", "origin", f"HEAD:{WB}")
    seen = g("rev-parse", "HEAD").stdout.strip()
    d8 = desk_push(["YES PR8"], "2030-01-10 20:07")
    tip8 = (g("ls-remote", bare, f"refs/heads/{WB}").stdout.split() or [""])[0]
    calls = open(log, encoding="utf-8").read().splitlines()
    r8 = events(sb, "rule_yes", "PR8")
    m8 = [c for c in calls if c.startswith("pr merge 8")]
    check("R102 (review 14, MUST 1) YES PR8, whose head branch is the desk's own branch: his yes (for the head shown) is pushed, "
          "which moves the head by a commit that only adds his yes; the desk merges that new head (--match-head-commit, held to "
          "the branch's real tip as GitHub does) and never deletes the working branch",
          len(r8) == 1 and (r8[0].get("detail") or {}).get("head") == seen and tip8 and tip8 != seen
          and m8 == [f"pr merge 8 --merge --match-head-commit {tip8}"] and not any(c.startswith("REFUSED MERGE 8") for c in calls)
          and "PR8 merged" in d8.stdout, d8.stdout[-400:] + f" | {m8} | {[c for c in calls if c.startswith('REFUSED')]}")
    json.dump({**META, "12": {"branch": WB}}, open(mp, "w", encoding="utf-8"))
    tip0 = (g("ls-remote", bare, f"refs/heads/{WB}").stdout.split() or [""])[0]
    c12 = run([os.path.join(sb, "_tools", "answer.py"), "--root", sb, "--now", "2030-01-10 20:08", "--by", "chat",
               "--words", "yes PR12", "--shared", f"PR12={tip0}", "yes PR12"])
    tip12 = (g("ls-remote", bare, f"refs/heads/{WB}").stdout.split() or [""])[0]
    calls = open(log, encoding="utf-8").read().splitlines()
    check("R102 (review 14, MUST 1) in chat too: 'yes PR12' on the desk's own branch is pushed, and the new head is merged",
          c12.returncode == 0 and tip12 != tip0 and f"pr merge 12 --merge --match-head-commit {tip12}" in calls
          and "PR12 merged" in c12.stdout, (c12.stdout + c12.stderr)[-300:])
    # a page change pushed to the branch between his yes and the merge: not merged, he is told, and a note waits
    json.dump({**META, "11": {"branch": WB}}, open(mp, "w", encoding="utf-8"))
    json.dump({"11": "a change he never saw (made up)"}, open(os.path.join(stub, "gh_sneak.json"), "w", encoding="utf-8"))
    d11 = desk_push(["YES PR11"], "2030-01-10 20:09")
    calls = open(log, encoding="utf-8").read().splitlines()
    notes_p = os.path.join(sb, "studio", "runner", "desk_notes.txt")
    notes = open(notes_p, encoding="utf-8").read() if os.path.isfile(notes_p) else ""
    nxt = desk_push(["DONE"], "2030-01-10 20:10")
    check("R102 (review 14, MUST 1) a commit that changes week/PLAN.md, pushed to the branch between his yes and the merge: his "
          "yes stays for the head he saw, nothing is merged, he is told why, and the note is shown first at the next desk",
          len(events(sb, "rule_yes", "PR11")) == 1 and not any(c.startswith("pr merge 11") for c in calls)
          and "PR11 was NOT merged" in d11.stdout and "more than event files" in d11.stdout and "week/PLAN.md" in d11.stdout
          and "PR11 was NOT merged" in notes and nxt.stdout.lstrip().startswith("FROM THE LOCAL RUNNER AND THE DESK")
          and "PR11 was NOT merged" in nxt.stdout, d11.stdout[-400:])
    review15(scr, sb, g, bare, stub, log, mp, WB, desk_push)
    json.dump(META, open(mp, "w", encoding="utf-8"))
    # the push fails (GitHub's copy out of reach): the yes stays here and nothing is merged
    g("remote", "set-url", "origin", os.path.join(scr, "no-such-origin.git"))
    n7 = len([c for c in calls if c.startswith("pr merge 7")])
    df = desk_push(["YES PR7"], "2030-01-10 20:08")
    calls = open(log, encoding="utf-8").read().splitlines()
    check("R102 (review 13) a yes that could not be pushed is not merged, and he is told to type it again",
          "PR7 not merged: your yes is written here but not pushed yet" in df.stdout
          and len([c for c in calls if c.startswith("pr merge 7")]) == n7, df.stdout[-300:])
    json.dump(HEADS, open(hp, "w", encoding="utf-8"))


def review15(scr, sb, g, bare, stub, log, mp, WB, desk_push):
    """Review 15 (review 8's S1 to S3), in case_r102_prs's git world, on the working branch WB."""
    tip = lambda b: (g("ls-remote", bare, f"refs/heads/{b}").stdout.split() or [""])[0]  # noqa: E731
    calls = lambda: open(log, encoding="utf-8").read().splitlines()  # noqa: E731
    g("pull", "-q", "--rebase", "origin", WB)  # the page change pushed in PR11's check
    json.dump({**META, **{n: {"branch": WB} for n in ("13", "14", "15")}}, open(mp, "w", encoding="utf-8"))
    # S1: this computer has a commit GitHub does not have; a yes would push it onto the pull request unseen
    with open(os.path.join(sb, "week", "PLAN.md"), "a", encoding="utf-8") as f:
        f.write("\nA page change made on this computer, not pushed yet (made up).\n")
    g("commit", "-q", "-am", "a page change not pushed yet")
    t0, h0 = tip(WB), g("rev-parse", "HEAD").stdout.strip()
    d13 = desk_push(["YES PR13"], "2030-01-10 20:11")
    check("R102 (review 15, S1) YES PR13 while this computer has a commit on the branch that GitHub lacks: nothing is "
          "recorded, nothing is pushed or merged, and he is told to push this computer's work first",
          not events(sb, "rule_yes", "PR13") and tip(WB) == t0 and g("rev-parse", "HEAD").stdout.strip() == h0
          and not any(c.startswith("pr merge 13") for c in calls()) and "1 commit(s) on phase-a-desk-outbox-cases that are "
          "not on GitHub yet" in d13.stdout and "Push this computer's work first" in d13.stdout, d13.stdout[-300:])
    g("reset", "-q", "--hard", "HEAD~1")
    # S2: GitHub shows the old head for three reads after the push, then the new one: the desk waits, then merges it
    lag = os.path.join(stub, "gh_lag.json")
    json.dump({"14": {"calls": 3, "old": tip(WB)}}, open(lag, "w", encoding="utf-8"))
    d14 = desk_push(["YES PR14"], "2030-01-10 20:12")
    t14, c = tip(WB), calls()
    check("R102 (review 15, S2) GitHub shows PR14's old head for three reads after his yes is pushed: the desk waits until it "
          "shows the pushed commit, then merges that head (--match-head-commit), with no refused merge",
          len(events(sb, "rule_yes", "PR14")) == 1 and c.count(f"LAGGED VIEW 14: old head {json.load(open(lag))['14']['old'][:8]}") == 3
          and f"pr merge 14 --merge --match-head-commit {t14}" in c and not any(x.startswith("REFUSED MERGE 14") for x in c)
          and "PR14 merged" in d14.stdout, d14.stdout[-300:] + f" | {[x for x in c if '14' in x]}")
    # ... and when GitHub never shows it: nothing is merged, he is told (the wait shortened for the test)
    json.dump({"15": {"calls": -1, "old": tip(WB)}}, open(lag, "w", encoding="utf-8"))
    d15 = desk_push(["YES PR15"], "2030-01-10 20:13", env={"PKB_GH_WAIT": "2"})
    c = calls()
    check("R102 (review 15, S2) GitHub never shows PR15's new head: nothing is merged (no merge is asked), he is told "
          "GitHub still shows the old head, and the note waits at the next desk",
          len(events(sb, "rule_yes", "PR15")) == 1 and not any(x.startswith("pr merge 15") for x in c)
          and "PR15 was NOT merged: GitHub still shows head" in d15.stdout
          and "PR15 was NOT merged" in open(os.path.join(sb, "studio", "runner", "desk_notes.txt"), encoding="utf-8").read(),
          d15.stdout[-300:])
    os.remove(lag)
    # S3: an answer typed while this folder is on another branch is not recorded; on the working branch it is pushed
    g("checkout", "-q", "-b", "a-fix-branch")
    h1 = g("rev-parse", "HEAD").stdout.strip()
    w = desk_push(["YES T010", "YES PR14"], "2030-01-10 20:14")
    check("R102 (review 15, S3) on another branch (a-fix-branch), YES T010 and YES PR14 record nothing and push nothing; "
          "he is told the folder is not on phase-a-desk-outbox-cases",
          not events(sb, "yes", "T010") and len(events(sb, "rule_yes", "PR14")) == 1 and g("rev-parse", "HEAD").stdout.strip() == h1
          and not tip("a-fix-branch") and w.stdout.count("not phase-a-desk-outbox-cases, the branch the host works on") == 2,
          w.stdout[-400:])
    g("checkout", "-q", WB)
    r = desk_push(["YES T010"], "2030-01-10 20:15")
    names = g("--git-dir", bare, "log", WB, "--name-only", "--format=").stdout
    check("R102 (review 15, S3) back on phase-a-desk-outbox-cases, YES T010 is recorded and pushed as before",
          len(events(sb, "yes", "T010")) == 1 and "\n  pushed" in r.stdout and "_yes_T010_" in names, r.stdout[-300:])
    # review 16, S1: a change already staged here must never ride inside his answer's commit
    with open(os.path.join(sb, "week", "PLAN.md"), "a", encoding="utf-8") as f:
        f.write("\nA staged page change (made up).\n")
    g("add", os.path.join("week", "PLAN.md"))
    h2, t2 = g("rev-parse", "HEAD").stdout.strip(), tip(WB)
    st = desk_push(["NOTE T010 staged test"], "2030-01-10 20:16")
    check("R102 (review 16, S1) with week/PLAN.md staged, NOTE T010 records nothing and pushes nothing; he is told to "
          "commit or unstage first",
          not events(sb, "founder_note", "T010") and g("rev-parse", "HEAD").stdout.strip() == h2 and tip(WB) == t2
          and "changes staged for a commit" in st.stdout, st.stdout[-300:])
    g("reset", "-q", "--hard", "HEAD")
    # review 16, M1: a GitHub clone always pushes to phase-a-desk-outbox-cases, never a guess from local refs
    sys.path.insert(0, os.path.join(HERE, "_tools"))
    import desk as _d
    check("R102 (review 16, M1) a GitHub clone with no local origin/phase-a-desk-outbox-cases ref (a shallow or "
          "single-branch clone) still gets phase-a-desk-outbox-cases, not main; a non-GitHub world with only main gets main",
          _d.work_branch({"main"}, github=True) == "phase-a-desk-outbox-cases" and _d.work_branch(set(), github=True)
          == "phase-a-desk-outbox-cases" and _d.work_branch({"main"}) == "main")


def case_r40(scr):
    sb = world(os.path.join(scr, "r40"), "2030-01-10", "20:00")
    desk(sb, ["YES T010"], "2030-01-10 20:00")
    first = events(sb, "yes", "T010")
    # the re-cut at 09:00: the making job writes the new file and a new `made` event
    up = glob.glob(os.path.join(sb, "studio", "*", "T010", "upload.*"))[0]
    open(up, "ab").write(b" re-cut t10b")
    sys.path.insert(0, os.path.join(sb, "_tools"))
    import events as E
    E.write(sb, __import__("datetime").datetime(2030, 1, 11, 9), "computer", "made", "T010", "making", **E.reel_fps(sb, "T010"))
    a = apply(sb, "2030-01-11 09:05")
    v = events(sb, "void", "T010")
    check("R40 the old yes is kept and marked void, not deleted",
          len(first) == 1 and events(sb, "yes", "T010") and len(v) == 1 and v[0]["detail"]["voids"] == first[0]["id"], a.stdout[-160:])
    r = desk(sb, [], "2030-01-11 09:10")
    check("R40 T010 is waiting again at the desk", "T010" in r.stdout.split("Type one answer")[0])
    st = json.load(open(os.path.join(sb, "data", "events", "STATE.json"), encoding="utf-8"))
    check("R40 T010 has no yes for the new cut", "T010" not in st["approved"])


def case_r91(scr):
    sb = world(os.path.join(scr, "r91"), "2030-01-30", "11:00", "R91")
    a1 = apply(sb, "2030-01-30 11:00")
    st = json.load(open(os.path.join(sb, "data", "events", "STATE.json"), encoding="utf-8"))
    check("R91 T057 is not approved: the later change cancels the yes", "T057" not in st["approved"])
    held = [i for i in st["held"] if "T099" in i]
    check("R91 the T099 event is held and reported", held and "held" in a1.stdout)
    led1 = open(os.path.join(sb, "data", "ledger.csv"), encoding="utf-8").read()
    a2 = apply(sb, "2030-01-30 11:00")
    led2 = open(os.path.join(sb, "data", "ledger.csv"), encoding="utf-8").read()
    ids = [x["id"] for x in csv.DictReader(open(os.path.join(sb, "data", "events", "APPLIED.csv"), encoding="utf-8"))]
    check("R91 the second run changes nothing; APPLIED.csv lists each event once",
          led1 == led2 and "events applied" not in a2.stdout and len(ids) == len(set(ids)), a2.stdout.strip()[-80:])
    made = [p for p in glob.glob(os.path.join(sb + ".case", "later", "*made_T099*"))]
    for p in made:
        shutil.copy(p, os.path.join(sb, "data", "events"))
    apply(sb, "2030-01-30 12:00")
    st = json.load(open(os.path.join(sb, "data", "events", "STATE.json"), encoding="utf-8"))
    check("R91 T099's yes is applied once its made event arrives", bool(made) and "T099" in st["approved"] and not st["held"],
          f"{len(made)} made files")


def case_r95(scr):
    sb = world(os.path.join(scr, "r95"), "2030-01-15", "15:00", "R95")
    log = os.path.join(scr, "r95.sent")
    if os.path.exists(log):
        os.remove(log)
    alarms(sb, "2030-01-15 15:00", log)
    sent = open(log, encoding="utf-8").read()
    check("R95 the first alarm check after the failed event names T020, the step and the error",
          "T020" in sent and "posting" in sent and "read-back" in sent)
    sys.path.insert(0, os.path.join(sb, "_tools"))
    import events as E
    E.write(sb, __import__("datetime").datetime(2030, 1, 15, 15, 30), "computer", "scheduled", "T020", "posting",
            detail={"slot": "2030-01-16 18:00"})
    alarms(sb, "2030-01-15 16:00", log)
    later = open(log, encoding="utf-8").read().split("2030-01-15 16:00", 1)[-1]
    check("R95 it clears with a \"fixed\" line when the next good event arrives", "FIXED" in later and "T020" in later)
    sb = world(os.path.join(scr, "r95b"), "2030-01-23", "12:00", "R95")
    # the case's Given: the computer pushed nothing from 20 Jan, so its events from then never reached the host
    for p in glob.glob(os.path.join(sb, "data", "events", "2030-01-2*_computer_*.json")):
        if os.path.basename(p)[:10] >= "2030-01-20":
            os.remove(p)
    alarms(sb, "2030-01-23 12:00", log)
    last = [l for l in open(log, encoding="utf-8") if l.startswith("2030-01-23")]
    check("R95 on 23 Jan an alarm says the computer has pushed nothing for 3 days and T024 waits",
          any("pushed nothing" in l and "T024" in l for l in last), "".join(last)[-200:])


def case_x12(scr):
    sb = world(os.path.join(scr, "x12"), "2030-01-10", "20:00")
    log = os.path.join(scr, "x12.sent")
    if os.path.exists(log):
        os.remove(log)
    for t in ("2030-01-11 12:00", "2030-01-11 13:00"):
        alarms(sb, t, log)
    lines = open(log, encoding="utf-8").read().splitlines()
    first = [l for l in lines if l.startswith("2030-01-11 12:00") and "T010" in l]
    again = [l for l in lines if l.startswith("2030-01-11 13:00") and "T010 has no yes;" in l]
    check("X12 an alarm is sent once, not again the same day", len(first) == 1 and not again, len(lines))
    alarms(sb, "2030-01-12 08:00", log)
    log2 = open(log, encoding="utf-8").read()
    check("X12 a closed alarm ends with a \"fixed\" line", "FIXED" in log2)
    rec = open(os.path.join(sb, "reports", "alarm_checks.log"), encoding="utf-8").read().splitlines()
    check("X1 each alarm check is a line the outside watcher can read", len(rec) == 3 and rec[0].startswith("2030-01-11 12:00"))


def outbox(sb, *a, now):
    return run([os.path.join(sb, "_tools", "outbox.py"), "--root", sb, "--now", now, *a])


def case_outbox(scr):
    sb = world(os.path.join(scr, "ob"), "2030-01-10", "20:00")
    outbox(sb, "notice", "--page", "week/weeks/2030-W02.md", "--before", "T011 at Fri 18:00", "--after", "N09R at Fri 18:00",
           "--because", "a trending reel's yes", "--status", "done", now="2030-01-10 20:05")
    rows = list(csv.DictReader(open(os.path.join(sb, "reports", "outbox.csv"), encoding="utf-8")))
    ch = open(os.path.join(sb, "reports", "CHANGES.md"), encoding="utf-8").read().splitlines()
    top = ch[ch.index(next(x for x in ch if x.startswith("|---"))) + 1]
    check("notice: one WhatsApp row in the outbox in the FORMATS.md shape, and its line at the top of CHANGES.md",
          len(rows) == 1 and rows[0]["channel"] == "whatsapp" and rows[0]["text"].startswith("Changed: N09R at Fri 18:00\n\nWhat happened: N09R at Fri 18:00 (before: T011 at Fri 18:00). Changed on Thu 10 Jan, 20:05")
          and "What you need to do: nothing" in rows[0]["text"]
          and top.startswith("| 2030-01-10 20:05 | week/weeks/2030-W02.md |"), top[:60])
    # U-J4 (review 9, R9-12): the page stays newest first and every line has a before; the check can fail
    cp = os.path.join(sb, "reports", "CHANGES.md")
    keep = open(cp, encoding="utf-8").read()
    lines = keep.splitlines()
    at = lines.index(next(x for x in lines if x.startswith("|---"))) + 1
    lines.insert(at, "| 2030-01-09 09:25 | week/weeks/2030-W02.md |  → a make request for T005's follow-up | T005 a hit | waiting |")
    open(cp, "w", encoding="utf-8").write("\n".join(lines) + "\n")  # a writer that put an older line on top, with no before
    bad = outbox(sb, "changes-check", now="2030-01-10 20:06")
    check("U-J4 changes-check fails on a page with an older line above a newer one and an empty before, naming both",
          bad.returncode == 1 and "not newest first" in bad.stdout and "empty before" in bad.stdout, bad.stdout.strip()[-160:])
    outbox(sb, "notice", "--page", "week/weeks/2030-W02.md", "--before", "", "--after", "a make request for T009's follow-up",
           "--because", "T009 a hit", "--status", "waiting", now="2030-01-10 08:45")
    tab = [x for x in open(cp, encoding="utf-8").read().splitlines() if x.startswith("| 20")]
    good = outbox(sb, "changes-check", now="2030-01-10 20:07")
    # review 12 (ag1 R02): a make request's notice never asks for a YES the founder cannot give yet (nothing is made)
    req = [x["text"] for x in csv.DictReader(open(os.path.join(sb, "reports", "outbox.csv"), encoding="utf-8")) if "T009's follow-up" in x["text"]]
    outbox(sb, "notice", "--page", "week/weeks/2030-W02.md", "--before", "T011 · a reel about rent at Sat 12:00",
           "--after", "a follow-up reel to T010 at Sat 12:00", "--because", "T010 a hit", "--status", "request", now="2030-01-10 08:50")
    req += [x["text"] for x in csv.DictReader(open(os.path.join(sb, "reports", "outbox.csv"), encoding="utf-8")) if "follow-up reel to T010" in x["text"]]
    check("review 12: a make request's notice (status waiting naming a make request, or status request) says it will be made "
          "and offered for his yes once made, and never asks him to type YES now",
          len(req) == 2 and all("YES" not in t and "desk.py" not in t and "once it is made it is offered to you for your yes" in t
                                and t.startswith("To be made: ") for t in req), str([t[:200] for t in req]))
    check("U-J4 the next notice puts every line newest first (its own, of an earlier time, below the newer one) and writes an empty before as 'nothing'; the check then passes",
          [x[2:18] for x in tab] == ["2030-01-10 20:05", "2030-01-10 08:45", "2030-01-09 09:25"] and "| nothing → a make request for T009" in tab[1]
          and "| nothing → a make request for T005" in tab[2] and good.returncode == 0, "; ".join(x[:60] for x in tab))
    open(cp, "w", encoding="utf-8").write(keep)
    rows = [x for x in csv.DictReader(open(os.path.join(sb, "reports", "outbox.csv"), encoding="utf-8")) if "T009" not in x["text"]]
    with open(os.path.join(sb, "reports", "outbox.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["id", "when", "kind", "channel", "text"], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    r = outbox(sb, "ping", now="2030-01-11 10:00")
    rows = list(csv.DictReader(open(os.path.join(sb, "reports", "outbox.csv"), encoding="utf-8")))
    p = rows[-1]["text"] if rows[-1]["kind"] == "ping" else ""
    check("ping: one collated message lists each reel waiting with its deadline, and says a reply counts for nothing (reports/PLAIN.md)",
          "T010" in p and "yes is needed by Fri 11 Jan 14:00" in p and "Replying to this email does nothing" in p, r.stdout.strip())
    desk(sb, ["YES T010", "NOTE T010 Opening was great, joke landed."], "2030-01-11 10:30")
    alarms(sb, "2030-01-11 11:00", os.path.join(scr, "ob.sent"))
    outbox(sb, "ping", now="2030-01-11 20:00")
    # review 12 (ag1 R02): the ping's apply-events wrote the typed line ("NOTE T010 ...") as the note, not the note
    led = {r["film"]: r for r in csv.DictReader(open(os.path.join(sb, "data", "ledger.csv"), encoding="utf-8"))}
    st = json.load(open(os.path.join(sb, "data", "events", "STATE.json"), encoding="utf-8"))
    note = (led.get("T010") or {}).get("founder_note", "")
    check("review 12: after NOTE T010 at the desk and the ping, T010's founder note is the note he wrote, not the typed line",
          "Opening was great, joke landed." in note and "NOTE T010" not in note
          and "NOTE T010" not in json.dumps(st.get("films", {}).get("T010", {})), note[:120])
    rows = list(csv.DictReader(open(os.path.join(sb, "reports", "outbox.csv"), encoding="utf-8")))
    p = rows[-1]["text"] if rows[-1]["kind"] == "ping" else ""
    check("ping: what was answered, or whose slot has passed, is not listed; alarms meant for the ping are",
          "YES T010" not in p and "T009" not in p and "finished reel" in p and "waiting to be posted" in p, p[:160])
    check("alarms go through the same outbox", any(x["kind"] == "alarm" for x in rows))


def case_r33_job(scr):
    """R33's job half (review 12): a decision he makes in chat ("Make flat-2d the house look", 17 Jan) was handled by no
    job. questions.md step 4 now says it writes it, and a rule page only as a pull request."""
    q = open(os.path.join(HERE, "agent", "jobs", "questions.md"), encoding="utf-8").read()
    step = next((x for x in q.splitlines() if x.startswith("4. ")), "")
    sync = open(os.path.join(HERE, "agent", "SYNC.md"), encoding="utf-8").read()
    chat17 = open(os.path.join(HERE, "tests", "fixtures", "chat", "2030-01-17.md"), encoding="utf-8").read()
    check("R33 (review 12) questions.md step 4 is the job that writes a decision made in chat (K3) to decisions/LOG.md, "
          "and a rule-page change (the house look, visuals/CONTEXT.md) only as a pull request; SYNC lists the job",
          "this job writes it (story K3" in step and "`decisions/LOG.md` the same day" in step and "never edit the page itself" in step
          and "`visuals/CONTEXT.md`" in step and "Make flat-2d the house look" in chat17
          and "| `questions.md` |" in sync and "a pull request for a decision" in sync, step[:160])


def case_r100_desk(scr):
    """R100's desk half (review 7, R7-09): DRAFT <film> for an old booked reel, and the lines that count as nothing."""
    sb = world(os.path.join(scr, "r100d"), "2030-01-15", "17:00", "R100")
    r = desk(sb, ["DRAFT OLD999", "DRAFT OLD811 please", "draft T023", "DRAFT OLD811", "DRAFT OLD811"], "2030-01-15 17:00")
    d = events(sb, "draft_yes")
    check("R100 DRAFT of a reel not on the old booked list, with extra words, or of a new reel counts as nothing, each with a reason",
          r.stdout.count("counts as nothing: OLD999 is not an old booked reel") == 1 and "DRAFT <film> on its own" in r.stdout
          and "T023 is not an old booked reel" in r.stdout, r.stdout[-500:])
    check("R100 DRAFT OLD811 writes one draft_yes by desk.py with his words and the booked slot; the second is refused",
          len(d) == 1 and d[0]["film"] == "OLD811" and d[0]["by"] == "desk.py" and d[0]["words"] == "DRAFT OLD811"
          and d[0]["detail"]["slot"] == "2030-01-18 18:00" and "already has a DRAFT yes" in r.stdout, str(d)[:200])
    late = desk(sb, ["DRAFT OLD812"], "2030-01-20 18:30")
    check("R100 DRAFT after the booked slot has passed counts as nothing (it has posted)",
          "has passed" in late.stdout and not events(sb, "draft_yes", "OLD812"), late.stdout[-200:])
    a = apply(sb, "2030-01-16 08:00")
    check("R100 the host applies a draft_yes without calling it unknown or holding it",
          "unknown type" not in a.stdout and not any("draft_yes" in l and "held" in l for l in a.stdout.splitlines()), a.stdout[-300:])


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    scr = os.path.abspath(sys.argv[1])
    if scr.startswith(HERE):
        sys.exit("the scratch folder must be outside this folder")
    os.makedirs(scr, exist_ok=True)
    gh_stub(scr)
    only = os.environ.get("ONLY")
    for c in (case_r39, case_r89, case_r40, case_r91, case_r95, case_x12, case_outbox, case_r100_desk, case_r102, case_standing, case_r102_prs, case_r33_job):
        if only and c.__name__ not in only.split(","):
            continue
        c(scr)
    bad = [n for n, ok in results if not ok]
    print(f"\n{len(results) - len(bad)} of {len(results)} passed")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
