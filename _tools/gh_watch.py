"""The watcher on GitHub's own machines (review 11; story S12, case R103). It only reads the repo and opens issues.

Why it exists: every check inside the repo (the hooks, the morning audit) runs on the host, whose key is the founder's
full GitHub key. A check that runs on GitHub, from a workflow file the host's key may not change (the key has no
"Workflows" permission: agent/HOSTING.md), is the backstop. `.github/workflows/watch.yml` runs this file on every push
to any branch and every 6 hours, on a checkout with the full history. The workflow runs the exact copy of this file it
pins by its git blob id, never the copy in the pushed commit, so the host cannot change what runs; for the same reason
this file uses Python's standard library only and imports nothing from the folder.

What it names (one finding per commit or file):
  RULE  a rule page (agent/SYNC.md section 3, read at the commit's first parent, plus a fixed floor) changed on a
        working branch's first-parent line, each commit read against its first parent (merges too), in a commit that
        does not carry the computer's exact mark (or, made before the mark existed, is labelled the host's), unless it
        is a merge of pull request #<n> with a counted rule_yes for PR<n> dated before GitHub's push time of that merge,
        every commit of the pull request dated no later than his yes (and inside the head he approved, if the yes names
        one, or after it only commits that add event files: his yes pushed on that branch, review 14), and nothing
        changed inside the merge itself; a squash merge (one parent, subject ending "(#n)") only if each rule page it
        changes is one the pull request itself changed, changed the same way (from the merge-base to a head his yes
        names; review 14). A counted audit_ack's commit is not named.
  EVENT a founder answer (or audit_ack) on a working branch whose file was last changed by a commit that is not the
        computer's on that branch's first-parent line (a host commit, or GitHub's merge of a held/ branch). Since
        review 14 an answer that came in through a merge counts if the merge took it unchanged from another working
        branch's first-parent line, where the computer's commit brought it in (merging PR1 into main).
  DATE  a commit in this push, without the mark, whose committer date is more than 2 hours from GitHub's push time
        (a backdated commit). The commits of a pull request merged in this push were checked at their own push.
GitHub's push time is `repository.pushed_at` in the push event (GitHub's own clock). With no push event (the
schedule) it is the run's own clock. Never the commit's own date: `head_commit.timestamp` in the payload is the
commit's date, which the committer sets, so it is not used.

Usage: python -I gh_watch.py --root <checkout> [--event <event.json>] [--event-name push|schedule|workflow_dispatch]
                             [--now 2030-01-07T12:00:00+05:30] [--branch <working branch> ...] [--issue]
  Prints every finding; exits 1 if there is any. With --issue (the workflow) it opens one issue per kind, titled
  "Watcher: <what>", naming the commits and files, through GitHub's API with GITHUB_TOKEN (issues: write), and leaves
  out a finding an earlier "Watcher:" issue already names; then exits 0, or 1 if an issue could not be opened.
  Without --issue it also prints the issues it would open. It never changes a file, a branch or a setting.
"""
import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
import unicodedata
import urllib.request

MARK_LINE = "Pkb-Machine: computer"
TRAILER_FROM = dt.datetime(2026, 12, 24, 0, 0)  # IST: before this, commits were made before the mark existed
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
WORKING = ("main", "phase-a-desk-outbox-cases")  # the branches the host and the computer work on (agent/HOSTING.md)
PROPOSALS = ("rule-change/", "held/")
SLACK = dt.timedelta(hours=2)
PR_MERGE = re.compile(r"Merge pull request #?(\d+)")
SQUASH = re.compile(r"\(#(\d+)\)$")
NAME_RE = re.compile(r"^\d{4}-\d\d-\d\dT\d{6}_(computer|host)_[a-z_]+_[A-Za-z0-9]+_[A-Z0-9]{4}\.json$", re.ASCII)
FOUNDER_TYPES = {"yes", "no", "change", "away", "founder_note", "rule_yes", "list_yes", "look_pick", "draft_yes", "audit_ack"}
# the floor: always rule pages, whatever a changed agent/SYNC.md says (a change to it is itself a rule-page change)
FLOOR_PATHS, FLOOR_ANYWHERE = ["AGENTS.md", "agent/", "_tools/", ".github/"], {"CONTEXT.md", "SKILL.md"}
ZERO = "0" * 40


def has_mark(body):
    return any(line.rstrip("\r") == MARK_LINE for line in (body or "").split("\n"))


def git(root, *a, ok=False):
    r = subprocess.run(["git", "-c", "core.quotePath=false", *a], cwd=root, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return r if ok else r.stdout


def as_ist(t):
    return t.astimezone(IST).replace(tzinfo=None)


def parse_iso(s):
    try:
        return dt.datetime.fromisoformat(s.strip().replace("Z", "+00:00"))
    except ValueError:
        return None


def is_computer(when, who, subject, body):
    if has_mark(body):
        return True
    t = parse_iso(when)
    return bool(t and as_ist(t) < TRAILER_FROM) and not (subject.startswith("host:") or PR_MERGE.match(subject))


# ------------------------------------------------------------------ the rule pages, as of a commit
_RULES = {}


def rules_at(root, rev):
    """(paths, names anywhere) from agent/SYNC.md section 3 at rev, plus the fixed floor."""
    blob = git(root, "rev-parse", "--verify", "--quiet", f"{rev}:agent/SYNC.md").strip()
    if blob in _RULES:
        return _RULES[blob]
    paths, anywhere = list(FLOOR_PATHS), set(FLOOR_ANYWHERE)
    txt = git(root, "cat-file", "-p", blob) if blob else ""
    if "## 3. Rule pages" in txt:
        part = txt.split("## 3. Rule pages", 1)[1].strip().split("\n\n", 1)[0]
        anywhere |= set(re.findall(r"every `([^`/]+)`", part))
        for m in re.finditer(r"`([^`]+)`( \(its [^)]*\))?", part):
            if m.group(1) not in anywhere and not m.group(2):
                paths.append(m.group(1))
    _RULES[blob] = (paths, anywhere)
    return _RULES[blob]


def is_rule(path, rules):
    paths, anywhere = rules
    return path.rsplit("/", 1)[-1] in anywhere or any(path == r or (r.endswith("/") and path.startswith(r)) for r in paths)


# ------------------------------------------------------------------ one branch's first-parent line
def line_of(root, ref):
    """[{sha, parents, when, who, subject, body, files}] of ref's first-parent line, oldest first; files are the
    commit's changes against its first parent (a merge's too)."""
    rows = {}
    order = []
    out = git(root, "log", "--first-parent", "--format=%H%x1f%P%x1f%cI%x1f%an%x1f%s%x1f%B%x1e", ref)
    for rec in out.split("\x1e"):
        rec = rec.strip("\n")
        if rec:
            p = (rec.split("\x1f", 5) + [""] * 6)[:6]
            rows[p[0]] = {"sha": p[0], "parents": p[1].split(), "when": p[2], "who": p[3], "subject": p[4], "body": p[5],
                          "files": []}
            order.append(p[0])
    cur = None
    for line in git(root, "log", "--first-parent", "--diff-merges=first-parent", "--no-renames", "--name-status",
                    "--format=@%H", ref).splitlines():
        if line.startswith("@"):
            cur = line[1:].strip()
        elif cur in rows and "\t" in line:
            st, _, path = line.partition("\t")
            rows[cur]["files"].append((st[:1], path.strip()))
    return [rows[s] for s in reversed(order)]


def events_at(root, ref, line):
    """[(event, origin row)] for every event file in ref's tree, with the first-parent commit that last changed it."""
    last = {}
    for c in line:
        for st, path in c["files"]:
            if path.startswith("data/events/"):
                if st == "D":
                    last.pop(path, None)
                else:
                    last[path] = c
    names = [p for p in git(root, "ls-tree", "-r", "--name-only", ref, "--", "data/events/").splitlines()
             if NAME_RE.match(p.rsplit("/", 1)[-1])]
    out = []
    if not names:
        return out
    raw = subprocess.run(["git", "cat-file", "--batch"], cwd=root, input="".join(f"{ref}:{p}\n" for p in names).encode(),
                         capture_output=True).stdout
    pos = 0
    for p in names:
        nl = raw.index(b"\n", pos)
        head = raw[pos:nl].split()
        pos = nl + 1
        if len(head) < 3 or head[1] != b"blob":
            continue
        size = int(head[2])
        body, pos = raw[pos:pos + size].decode("utf-8", errors="replace"), pos + size + 1
        try:
            e = json.loads(body)
        except ValueError:
            continue
        if isinstance(e, dict):
            e["id"], e["_path"] = p.rsplit("/", 1)[-1], p
            out.append((e, last.get(p)))
    return out


def counted(e, origin):
    """A founder answer counts only from the desk or his chat, written on the computer, brought in by its commit."""
    return (e.get("machine") == "computer" and origin is not None
            and is_computer(origin["when"], origin["who"], origin["subject"], origin["body"]))


_LINES = {}


def cached_line(root, rev):
    if rev not in _LINES:
        _LINES[rev] = line_of(root, rev)
    return _LINES[rev]


_SHAS = {}


def _shas(root, ref):
    if ref not in _SHAS:
        _SHAS[ref] = {c["sha"] for c in cached_line(root, ref)}
    return _SHAS[ref]


def branch_ref(root, b):
    ref = f"refs/remotes/origin/{b}"
    if git(root, "rev-parse", "--verify", "--quiet", ref).strip():
        return ref
    return b if git(root, "rev-parse", "--verify", "--quiet", f"refs/heads/{b}").strip() else None


def side_origin(root, path, merge, b, depth=0):
    """Review 14 (SHOULD 1): an answer that reached branch b through a merge (GitHub's merge of pull request #1, say)
    counts if the merge took the file unchanged from its second parent, that parent is on another working branch's
    first-parent line, and there the computer's own commit brought the file in. Returns that commit's row, or None."""
    ps = merge["parents"] if merge else []
    if len(ps) < 2 or depth > 3:
        return None
    side = ps[1]
    blob = lambda rev: git(root, "rev-parse", "--verify", "--quiet", f"{rev}:{path}").strip()  # noqa: E731
    if not blob(side) or blob(merge["sha"]) != blob(side):
        return None
    for w in WORKING:
        ref = branch_ref(root, w) if w != b else None
        if not ref or side not in _shas(root, ref):
            continue
        o = None
        for c in cached_line(root, side):
            if any(p == path and st != "D" for st, p in c["files"]):
                o = c
        if o and is_computer(o["when"], o["who"], o["subject"], o["body"]):
            return o
        deeper = side_origin(root, path, o, w, depth + 1)
        if deeper:
            return deeper
    return None


def events_only(root, sha):
    """True if the commit has one parent and only adds event files (his yes pushed after the head, host events)."""
    ps = git(root, "rev-list", "--parents", "-n", "1", sha).split()[1:]
    if len(ps) != 1:
        return False
    f = git(root, "diff-tree", "-r", "-z", "--no-commit-id", "--no-renames", "--name-status", sha).split("\0")
    pairs = list(zip(f[0::2], f[1::2]))
    return bool(pairs) and all(st == "A" and p.startswith("data/events/") and p.count("/") == 2
                               and NAME_RE.match(p.rsplit("/", 1)[-1]) for st, p in pairs)


def pr_made(root, head, parent, sha, path):
    """Review 14 (SHOULD 2): the squash commit sha changed path exactly as pull request's own change did: the page is
    one the pull request changed (from its merge-base with the base branch to the approved head), and the squash's
    change to it (parent to sha) is the same change (git patch-id). A page the pull request never touched is never
    accepted, so a "(#n)" commit cannot put another rule page back."""
    mb = git(root, "merge-base", head, parent).strip()
    if not mb or git(root, "diff", "--quiet", mb, head, "--", path, ok=True).returncode == 0:
        return False
    if git(root, "rev-parse", "--verify", "--quiet", f"{sha}:{path}").strip() == \
            git(root, "rev-parse", "--verify", "--quiet", f"{head}:{path}").strip() and \
            git(root, "rev-parse", "--verify", "--quiet", f"{parent}:{path}").strip() == \
            git(root, "rev-parse", "--verify", "--quiet", f"{mb}:{path}").strip():
        return True
    a, b = patch_id(root, parent, sha, path), patch_id(root, mb, head, path)
    return bool(a) and a == b


def patch_id(root, a, b, path):
    d = subprocess.run(["git", "diff", "--no-renames", a, b, "--", path], cwd=root, capture_output=True).stdout
    if not d:
        return None
    r = subprocess.run(["git", "patch-id", "--stable"], cwd=root, input=d, capture_output=True).stdout.split()
    return r[0] if r else None


# ------------------------------------------------------------------ the watch
def watch(root, branches, push, push_time):
    """[(kind, key, text)] of every finding. push: {"ref": branch, "before": sha, "after": sha} or None."""
    found = []
    new = set()
    if push and push.get("after") and push["after"] != ZERO:
        others = [r for r in git(root, "for-each-ref", "--format=%(refname)", "refs/remotes/").split()
                  if r != f"refs/remotes/origin/{push['ref']}" and not r.endswith("/HEAD")]
        rng = [push["after"], "--not"] + ([push["before"]] if push.get("before") and push["before"] != ZERO else []) + others
        new = set(git(root, "rev-list", *rng).split())
        sides = set()
        for c in new:
            info = git(root, "show", "-s", "--format=%P%x1f%s", c).strip().split("\x1f")
            ps = info[0].split()
            if len(ps) >= 2 and (PR_MERGE.match(info[1] if len(info) > 1 else "")):
                sides.update(git(root, "rev-list", ps[1], "--not", ps[0]).split())
        for c in sorted(new - sides):
            when, body = (git(root, "show", "-s", "--format=%cI%x1f%B", c).split("\x1f", 1) + [""])[:2]
            t = parse_iso(when)
            if has_mark(body) or not t:
                continue
            if abs(t - push_time) > SLACK:
                found.append(("DATE", f"date:{c[:12]}",
                              f"commit {c[:8]} on {push['ref']} is dated {as_ist(t):%Y-%m-%d %H:%M} IST, but GitHub received "
                              f"it at {as_ist(push_time):%Y-%m-%d %H:%M} IST: more than 2 hours apart (a backdated commit "
                              f"can slip past the morning audit's day)"))
    for b in branches:
        ref = f"refs/remotes/origin/{b}"
        if not git(root, "rev-parse", "--verify", "--quiet", ref).strip():
            ref = b if git(root, "rev-parse", "--verify", "--quiet", b).strip() else None
        if not ref:
            continue
        line = line_of(root, ref)
        evs = events_at(root, ref, line)
        yes, acked = {}, set()
        for e, origin in evs:
            kind = e.get("type")
            if kind not in FOUNDER_TYPES or e.get("machine") != "computer":
                continue
            if not counted(e, origin) and origin is not None and len(origin["parents"]) >= 2:
                origin = side_origin(root, e["_path"], origin, b) or origin  # through a merge from a working branch
            if not counted(e, origin):
                why = (f"last changed by {origin['sha'][:8]} ({origin['subject'][:60]!r}), not the computer's commit"
                       if origin else "not brought in on this branch's own line")
                found.append(("EVENT", f"event:{e['id']}", f"{e['id']} ({kind}) on {b}: {why}; it counts for nothing"))
                continue
            m = re.fullmatch(r"PR(\d+)", str(e.get("film") or "").upper())
            if kind == "rule_yes" and m and e.get("by") in ("desk.py", "chat"):
                try:
                    t = dt.datetime.strptime(e["at"], "%Y-%m-%d %H:%M")
                except (KeyError, ValueError):
                    continue
                d = e.get("detail") if isinstance(e.get("detail"), dict) else {}
                yes.setdefault(m.group(1), []).append((t, d.get("head")))
            if kind == "audit_ack":
                d = e.get("detail") if isinstance(e.get("detail"), dict) else {}
                acked |= {str(c).lower() for c in d.get("commits") or [] if len(str(c)) >= 7}
        for c in line:
            parent = c["parents"][0] if c["parents"] else None
            rules = rules_at(root, parent) if parent else rules_at(root, c["sha"])
            pages = [p for st, p in c["files"] if is_rule(p, rules)]
            if not pages or is_computer(c["when"], c["who"], c["subject"], c["body"]):
                continue
            if any(c["sha"].lower().startswith(a) or a.startswith(c["sha"].lower()) for a in acked):
                continue
            n = (PR_MERGE.match(c["subject"]) or SQUASH.search(c["subject"]) or [None, None])[1]
            t = push_time if c["sha"] in new else parse_iso(c["when"])
            if not n:
                found.append(("RULE", f"rule:{c['sha'][:12]}",
                              f"commit {c['sha'][:8]} ({c['subject'][:60]!r}) on {b} changed {', '.join(pages)} without the "
                              f"computer's mark and not through a pull request he said yes to"))
                continue
            ok = [y for y in yes.get(n, []) if t and y[0] <= as_ist(t)]
            if not ok:
                found.append(("RULE", f"rule:{c['sha'][:12]}",
                              f"pull request #{n} was merged into {b} by {c['sha'][:8]} at {as_ist(t):%Y-%m-%d %H:%M} IST "
                              f"(GitHub's time) with no yes from him before it (no counted rule_yes for PR{n}); it changed "
                              f"{', '.join(pages)}" if t else f"pull request #{n} merged with no yes; it changed {', '.join(pages)}"))
                continue
            first = min(ok)
            if len(c["parents"]) < 2:  # a squash merge (review 13): each rule page as at a head he approved
                heads = [h for _, h in ok if h]
                off = [p for p in pages if not any(pr_made(root, h, parent, c["sha"], p) for h in heads)]
                if off:
                    found.append(("RULE", f"late:{c['sha'][:12]}",
                                  f"pull request #{n}, squash-merged into {b} by {c['sha'][:8]}, holds text he never saw: "
                                  f"{', '.join(off)} " + ("not changed as the head he approved changed it" if heads else
                                                          "(his yes names no head to compare)")))
                continue
            if len(c["parents"]) >= 2:
                evil = [p for p in git(root, "diff-tree", "-r", "--cc", "--no-commit-id", "--name-only", c["sha"]).splitlines()
                        if p.strip() and is_rule(p.strip(), rules)]
                if evil:
                    found.append(("RULE", f"rule:{c['sha'][:12]}",
                                  f"the merge {c['sha'][:8]} of pull request #{n} changed {', '.join(evil)} itself, beyond its "
                                  f"pull request's commits"))
                late = []
                p0, p1 = c["parents"][0], c["parents"][1]
                heads = [h for _, h in ok if h]
                inside, after = set(), set()
                for h in heads:
                    inside |= set(git(root, "rev-list", h, "--not", p0).split())
                    after |= set(git(root, "rev-list", "--ancestry-path", f"{h}..{p1}").split())
                for rec in git(root, "log", "--format=%H %cI", p1, "--not", p0).splitlines():
                    s, _, when = rec.partition(" ")
                    st = parse_iso(when)
                    if heads and s not in inside:
                        if s in after and events_only(root, s):
                            continue  # after the head he approved, only event files (his yes pushed on that branch: review 14)
                        late.append(f"{s[:8]} (not in the head he approved)")
                    elif st and as_ist(st) > first[0]:
                        late.append(f"{s[:8]} (dated {as_ist(st):%Y-%m-%d %H:%M}, after his yes at {first[0]:%Y-%m-%d %H:%M})")
                if late:
                    found.append(("RULE", f"late:{c['sha'][:12]}",
                                  f"pull request #{n}, merged into {b} by {c['sha'][:8]}, holds commits he never saw: "
                                  f"{', '.join(late)}; it changed {', '.join(pages)}"))
    return found


TITLES = {"RULE": "Watcher: a rule page changed without your yes",
          "EVENT": "Watcher: a founder answer came in without the computer",
          "DATE": "Watcher: a commit's date is not when GitHub received it"}
WHAT = {"RULE": "Rules change only with your yes (agent/SYNC.md section 3).",
        "EVENT": "Such an answer counts for nothing on the host (events.provenance), but something wrote it.",
        "DATE": "The morning audit picks commits by their own date, so a backdated commit can slip past it."}


def issues(found, known):
    """{title: body} of the issues to open: one per kind, the findings no earlier issue names."""
    out = {}
    for kind in TITLES:
        items = [(k, t) for kk, k, t in found if kk == kind and k not in known]
        if items:
            out[f"{TITLES[kind]} ({', '.join(k.split(':', 1)[1][:8] for k, _ in items[:3])}{', ...' if len(items) > 3 else ''})"] = (
                "Found by the GitHub watcher (`_tools/gh_watch.py`), which runs on GitHub's own machines.\n\n"
                + "\n".join(f"- {t}" for _, t in items) + f"\n\n{WHAT[kind]}\n\nWhat you need to do: tell Claude in the "
                "project chat on your computer whether to keep each change. Nothing was changed by the watcher.\n\n"
                + "\n".join(f"key: {k}" for k, _ in items))
    return out


def api(method, url, token, data=None):
    req = urllib.request.Request(url, method=method, data=json.dumps(data).encode() if data is not None else None,
                                 headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
                                          "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "pkb-watcher"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode() or "null")


BOT = "github-actions[bot]"  # the author of the issues this watcher opens with GITHUB_TOKEN


def keys_in(items):
    """The finding keys earlier Watcher issues name: only real issues (no pull_request field) opened by the watcher
    itself, never a pull request or an issue by anyone else, which could silence a finding in advance (review 13)."""
    keys = set()
    for i in items or []:
        if (isinstance(i, dict) and "pull_request" not in i and (i.get("user") or {}).get("login") == BOT
                and str(i.get("title", "")).startswith("Watcher:")):
            keys |= set(re.findall(r"^key: (\S+)", i.get("body") or "", re.M))
    return keys


def known_keys(repo, token, get=None):
    get = get or (lambda url: api("GET", url, token))
    keys = set()
    for page in range(1, 11):
        got = get(f"https://api.github.com/repos/{repo}/issues?state=all&per_page=100&page={page}")
        keys |= keys_in(got)
        if not got or len(got) < 100:
            break
    return keys


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--event", default=os.environ.get("GITHUB_EVENT_PATH", ""))
    ap.add_argument("--event-name", default=os.environ.get("GITHUB_EVENT_NAME", "schedule"))
    ap.add_argument("--now")
    ap.add_argument("--branch", action="append")
    ap.add_argument("--issue", action="store_true")
    a = ap.parse_args(argv)
    ev = json.load(open(a.event, encoding="utf-8")) if a.event and os.path.isfile(a.event) else {}
    now = parse_iso(a.now) if a.now else dt.datetime.now(dt.timezone.utc)
    push, push_time = None, now
    if a.event_name == "push" and ev:
        pushed = (ev.get("repository") or {}).get("pushed_at")
        if isinstance(pushed, (int, float)):
            push_time = dt.datetime.fromtimestamp(pushed, dt.timezone.utc)
        push = {"ref": str(ev.get("ref", "")).replace("refs/heads/", "", 1), "before": ev.get("before"), "after": ev.get("after")}
    branches = a.branch or list(dict.fromkeys(list(WORKING) + [b for b in [(ev.get("repository") or {}).get("default_branch")] if b]))
    found = watch(a.root, branches, push, push_time)
    print(f"watcher: {len(found)} findings ({a.event_name}, GitHub's time {as_ist(push_time):%Y-%m-%d %H:%M} IST, branches "
          f"{', '.join(branches)})")
    for kind, key, text in found:
        print(f"{kind} {text}")
    if not a.issue:
        for title, body in issues(found, set()).items():
            print(f"\nWOULD OPEN: {title}\n{body}")
        return 1 if found else 0
    if not found:
        return 0
    repo, token = os.environ.get("GITHUB_REPOSITORY", ""), os.environ.get("GITHUB_TOKEN", "")
    try:
        todo = issues(found, known_keys(repo, token))
        for title, body in todo.items():
            got = api("POST", f"https://api.github.com/repos/{repo}/issues", token, {"title": title, "body": body})
            print("opened issue", (got or {}).get("number"), title)
        if not todo:
            print("every finding is already in an earlier Watcher issue")
        return 0
    except Exception as x:  # the run fails, so GitHub's own failure email still reaches him
        print("could not open the issue:", type(x).__name__, str(x)[:200])
        return 1


if __name__ == "__main__":
    sys.exit(main())
