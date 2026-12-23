"""Hold a job to its own files and to the size limits (REQ-102; case R78, batch 15).

Usage (from the folder root, after the job ran and before the wrapper commits):
  python -I _tools/job_guard.py --job weekly [--root <folder>]
  python -I _tools/job_guard.py --staged-events <branch> [--root <folder>]   the host's pre-commit hook
  python -I _tools/job_guard.py --push-events [--root <folder>]              the host's pre-push hook (git's lines on stdin)
  python -I _tools/job_guard.py --events-only-push [--root <folder>]         the computer's pre-push: exit 0 if the push only
                                                                             adds new event files (git's lines on stdin)

It compares the folder with the last commit (git) and refuses (exit 1) if:
  - a changed file is not on the job's "Writes" list (`agent/jobs/<job>.md`: every path in backticks; a few
    shared files every job may write are listed in SHARED), or
  - more than 10 rows of learning/PLAYBOOK.md changed, or
  - more than 5 change notices were added to reports/CHANGES.md, or
  - an event in data/events/ is broken on the host (event_problems; review 9, R9-01): an event already written is
    changed or deleted (events are never edited: deleting his `no` would bring back the yes before it); or a new event
    is a founder answer (events.FOUNDER_TYPES: yes, no, change, away, ...) or says it was written on the computer
    (`machine` or its name). Only the founder answers, at the desk or in his chat on the computer; a host job's AI reads
    outside pages, so an answer it writes is never his (founder, 23 Dec 2026; review 8, R8-01). The host's own replay
    files (STATE.json, APPLIED.csv) are rewritten each run and are not events.
  - a new or changed file in data/events/ is an `audit_ack` (only Claude on the computer acknowledges a commit the
    morning rule audit names; review 9, R9-09). rule_pages.py --audit ignores a host-written one anyway.
  - a path in data/events/ is not named as events.py names an event (NAME_RE: ASCII only; review 10, R10-01): git
    quotes a path with a non-ASCII letter, and a quoted path once slipped past this check while events.state() read it.
    Every path is read NUL-separated (`-z`), never in git's quoted form.
On the host's pre-push, a commit carrying the computer's mark (the trailer "Pkb-Machine: computer", added only by the
computer's commit-msg hook), or any line folded to look like it, is refused too, on every branch, held/ included: the
morning rule audit trusts that mark (review 10, R10-03; review 11, R11-02, `_tools/mark.py`).
The same event check runs in the host's pre-commit and pre-push hooks (`git config pkb.machine host`), so a commit or
push the host's AI makes itself, outside this wrapper, is refused too. A `held/` branch is exempt from the event check:
it is never live, and it is how the wrapper puts refused work aside for the founder; a founder answer on it counts for
nothing even if it is merged (events.provenance, review 11, R11-01). (A `--no-verify` commit and push skips every hook: that
gap is the founder's GitHub protection, R9-10.)
It prints what it found, one problem per line, naming the file and the limit. It only reads.
"""
import argparse
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from events import FOUNDER_TYPES, NAME_RE  # noqa: E402

# Every job writes these through its own scripts: the outbox and its sent log, the change log, the event state.
# scoreboard/NOW.md: host_run.sh rebuilds it after every agent job (U-A1), before this check runs.
SHARED = ["reports/outbox.csv", "reports/sent.csv", "reports/CHANGES.md", "data/events/", "data/ledger.csv", "data/pulls/",
          "data/readings/", "scoreboard/NOW.md"]
# Words the Writes list uses for a place without a path.
WORDS = {"the ledger": ["data/ledger.csv"], "change notices": ["reports/CHANGES.md", "reports/outbox.csv"],
         "the verdict": ["learning/verdicts/"], "the outbox": ["reports/outbox.csv"],
         "the week page": ["week/weeks/"], "week page": ["week/weeks/"]}
PLAYBOOK_LIMIT, NOTICE_LIMIT = 10, 5
EVENTS = "data/events/"
REPLAY = {"data/events/STATE.json", "data/events/APPLIED.csv"}  # the host's own replay of the events, not events
HELD = "held/"


def allowed_for(root, job):
    """The paths the job's Writes block names. A path cited as a reason, after "(" or ": " (daily's `week/CONTEXT.md`),
    or a script (`_tools/...`, `.py`) is not a page the job writes (review 10, R10-07; as tests/check_sync.py reads it)."""
    text = open(os.path.join(root, "agent", "jobs", job + ".md"), encoding="utf-8").read()
    m = re.search(r"^## Writes\s*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    block = m.group(1) if m else ""
    paths = []
    for part in re.split(r"(?<=[,;)])\s+|\.\s+", block):
        for mm in re.finditer(r"`([^`\s]+)`", part):
            p = mm.group(1)
            if part[:mm.start()].endswith(("(", ": ")) or p.startswith("_tools/") or ".py" in p:
                continue
            if "/" in p or p.endswith((".md", ".csv")):
                paths.append(p)
    for w, ps in WORDS.items():
        if w in block.lower():
            paths += ps
    return paths + SHARED


def git(root, *a):
    return subprocess.run(["git", "-C", root, "-c", "core.quotePath=false", *a], capture_output=True, text=True,
                          encoding="utf-8").stdout


def nul_pairs(out):
    """[(status, path)] from `--name-status -z` output: status and path alternate, NUL-separated (R10-01)."""
    t = out.split("\0")
    return [(t[i], t[i + 1]) for i in range(0, len(t) - 1, 2) if t[i]]


def event_problems(changes, read):
    """What the host may not do in data/events/ (R9-01). changes: [(A|M|D, path)]; read(path): a new file's text."""
    out = []
    for st, f in changes:
        if not f.startswith(EVENTS) or f in REPLAY:
            continue
        name = f.rsplit("/", 1)[-1]
        if "/" in f[len(EVENTS):] or not NAME_RE.fullmatch(name):
            out.append(f"{f}: not an event file name (events.py names each one date_machine_type_film_XXXX.json, ASCII "
                       f"only); a file named otherwise is never committed in data/events/ on the host")
            continue
        if st != "A":
            out.append(f"{f}: an event already written is {'deleted' if st == 'D' else 'changed'} on the host; events are "
                       f"never edited or removed (removing his no would bring back the yes before it)")
            continue
        try:
            e = json.loads(read(f))
            kind, machine = e.get("type"), e.get("machine")
        except (OSError, ValueError, AttributeError, TypeError):
            out.append(f"{f}: a new event that cannot be read")
            continue
        if kind in FOUNDER_TYPES:
            out.append(f"{f} is a founder answer ({kind}) written on the host: only the founder answers, on the computer")
        if machine != "host" or (name.split("_") + ["", ""])[1] != "host":
            out.append(f"{f} says it was written on the {machine!r} machine, but it is added on the host: the host writes "
                       f"only its own events (machine host)")
    return out


def status_changes(root):
    """[(A|M|D, path)] of the working folder against the last commit."""
    out = []
    for e in git(root, "status", "--porcelain", "-z", "-uall", "--no-renames").split("\0"):
        if len(e) < 4:
            continue
        xy, f = e[:2], e[3:]
        out.append(("D" if "D" in xy else "A" if xy == "??" or "A" in xy else "M", f))
    return out


def staged_problems(root, branch):
    if (branch or "").startswith(HELD):
        return []
    ch = [(s[:1], f) for s, f in nul_pairs(git(root, "diff", "--cached", "--name-status", "--no-renames", "-z"))]
    ch = [("M" if s not in ("A", "D") else s, f) for s, f in ch]
    return event_problems(ch, lambda f: git(root, "show", f":{f}"))


ZERO = "0" * 40


def push_problems(root, lines):
    """The event check over every commit a push sends (the host's pre-push hook). The mark check runs on every branch,
    held/ too (review 11, R11-02); the event check on every branch but held/."""
    import mark as M
    out = []
    for line in lines:
        parts = line.split()
        if len(parts) != 4 or parts[1] == ZERO:
            continue
        held = parts[2].replace("refs/heads/", "", 1).startswith(HELD)
        local, remote = parts[1], parts[3]
        rng = [local, "--not", "--remotes"] if remote == ZERO else [f"{remote}..{local}"]
        for c in git(root, "rev-list", *rng).split():
            if M.looks_like_mark(git(root, "show", "-s", "--format=%B", c)):
                out.append(f"{c[:8]}: carries the computer's mark (Pkb-Machine: computer), or a line made to look like it, "
                           f"but is pushed from the host: only the computer's commit-msg hook adds it (review 11, R11-02)")
            if held:
                continue
            ch = [("D" if "D" in s else "A" if set(s) == {"A"} else "M", f) for s, f in
                  nul_pairs(git(root, "diff-tree", "-r", "-c", "--root", "--no-commit-id", "--name-status", "--no-renames", "-z", c))]
            out += [f"{c[:8]}: {p}" for p in event_problems(ch, lambda f, c=c: git(root, "show", f"{c}:{f}"))]
    return out


def events_only_push(root, lines):
    """None if the push (git's pre-push lines) only adds new event files: every commit it sends adds files directly under
    data/events/ named as events.py names one (NAME_RE), and changes or deletes nothing. Otherwise the first reason it
    is not. The computer's pre-push lets such a push through a page problem (review 12: one broken page kept the
    founder's desk yeses on his computer; ag2 R52), still printing the problems."""
    sent = 0
    for line in lines:
        parts = line.split()
        if len(parts) != 4:
            continue
        if parts[1] == ZERO:
            return "a branch is deleted"
        local, remote = parts[1], parts[3]
        rng = [local, "--not", "--remotes"] if remote == ZERO else [f"{remote}..{local}"]
        for c in git(root, "rev-list", *rng).split():
            sent += 1
            ch = nul_pairs(git(root, "diff-tree", "-r", "-m", "--root", "--no-commit-id", "--name-status", "--no-renames", "-z", c))
            if len(git(root, "rev-list", "--parents", "-n", "1", c).split()) > 2:
                return f"{c[:8]} is a merge"
            for st, f in ch:
                name = f[len(EVENTS):] if f.startswith(EVENTS) else ""
                if st != "A":
                    return f"{c[:8]} {'deletes' if st == 'D' else 'changes'} {f}"
                if not name or "/" in name or not NAME_RE.fullmatch(name):
                    return f"{c[:8]} adds {f}, not a new event file"
    return None if sent else "the push sends no commit"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--job")
    ap.add_argument("--staged-events", metavar="BRANCH", nargs="?", const="")
    ap.add_argument("--push-events", action="store_true")
    ap.add_argument("--events-only-push", action="store_true")
    a = ap.parse_args(argv)
    if a.events_only_push:
        why = events_only_push(a.root, sys.stdin.read().splitlines())
        print("events only: page problems do not hold it back" if why is None else f"not events only: {why}")
        return 0 if why is None else 1
    if a.staged_events is not None or a.push_events:
        bad = (staged_problems(a.root, a.staged_events) if a.staged_events is not None
               else push_problems(a.root, sys.stdin.read().splitlines()))
        for p in bad:
            print("REFUSED:", p)
        return 1 if bad else 0
    if not a.job:
        ap.error("--job is needed")
    allowed = allowed_for(a.root, a.job)
    problems = []
    ch = status_changes(a.root)
    changed = [f for _, f in ch]
    for f in changed:
        if not any(f == p or (p.endswith("/") and f.startswith(p)) for p in allowed):
            problems.append(f"{f} is not on the {a.job} job's Writes list")
    problems += [f"{p} (the {a.job} job)" for p in
                 event_problems(ch, lambda f: open(os.path.join(a.root, f), encoding="utf-8").read())]
    for f in changed:
        if f.startswith("data/events/") and f.endswith(".json") and os.path.isfile(os.path.join(a.root, f)):
            try:
                kind = json.load(open(os.path.join(a.root, f), encoding="utf-8")).get("type")
            except (OSError, ValueError, AttributeError):
                kind = None
            if kind == "audit_ack":  # the host may never excuse its own rule-page commits (review 9, R9-09)
                problems.append(f"{f} is an audit_ack written by the {a.job} job: only Claude on the computer acknowledges an audited commit")
    diff = git(a.root, "diff", "HEAD", "--unified=0", "--", "learning/PLAYBOOK.md")
    rows = [l for l in diff.splitlines() if l.startswith("+| P-") or l.startswith("+| X-")]
    if len(rows) > PLAYBOOK_LIMIT:
        problems.append(f"{len(rows)} playbook rows changed (limit {PLAYBOOK_LIMIT})")
    cd = git(a.root, "diff", "HEAD", "--unified=0", "--", "reports/CHANGES.md")
    notes = [l for l in cd.splitlines() if l.startswith("+|") and not l.startswith("+|---")]
    if len(notes) > NOTICE_LIMIT:
        problems.append(f"{len(notes)} change notices added (limit {NOTICE_LIMIT})")
    for p in problems:
        print("REFUSED:", p)
    if problems:
        print("Nothing is committed or pushed. The founder is asked in the next ping.")
    else:
        print(f"ok: {len(changed)} changed files, all on the {a.job} job's list")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
