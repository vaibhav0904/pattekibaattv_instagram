"""Hold a job to its own files and to the size limits (REQ-102; case R78, batch 15).

Usage (from the folder root, after the job ran and before the wrapper commits):
  python -I _tools/job_guard.py --job weekly [--root <folder>]
  python -I _tools/job_guard.py --staged-events <branch> [--root <folder>]   the host's pre-commit hook
  python -I _tools/job_guard.py --push-events [--root <folder>]              the host's pre-push hook (git's lines on stdin)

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
The same event check runs in the host's pre-commit and pre-push hooks (`git config pkb.machine host`), so a commit or
push the host's AI makes itself, outside this wrapper, is refused too. A `held/` branch is exempt: it is never live, and
it is how the wrapper puts refused work aside for the founder. (A `--no-verify` commit and push skips every hook: that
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
from events import FOUNDER_TYPES  # noqa: E402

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
    text = open(os.path.join(root, "agent", "jobs", job + ".md"), encoding="utf-8").read()
    m = re.search(r"^## Writes\s*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    block = m.group(1) if m else ""
    paths = [p for p in re.findall(r"`([^`\s]+)`", block) if "/" in p or p.endswith((".md", ".csv"))]
    for w, ps in WORDS.items():
        if w in block.lower():
            paths += ps
    return paths + SHARED


def git(root, *a):
    return subprocess.run(["git", "-C", root, *a], capture_output=True, text=True, encoding="utf-8").stdout


def event_problems(changes, read):
    """What the host may not do in data/events/ (R9-01). changes: [(A|M|D, path)]; read(path): a new file's text."""
    out = []
    for st, f in changes:
        if not f.startswith(EVENTS) or f in REPLAY or not f.endswith(".json"):
            continue
        name = f.rsplit("/", 1)[-1]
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
    for line in git(root, "status", "--porcelain", "-uall", "--no-renames").splitlines():
        xy, f = line[:2], line[3:].strip().strip('"')
        out.append(("D" if "D" in xy else "A" if xy == "??" or "A" in xy else "M", f))
    return out


def staged_problems(root, branch):
    if (branch or "").startswith(HELD):
        return []
    ch = [(l.split("\t", 1)[0][:1], l.split("\t", 1)[1]) for l in
          git(root, "diff", "--cached", "--name-status", "--no-renames").splitlines() if "\t" in l]
    ch = [("M" if s not in ("A", "D") else s, f) for s, f in ch]
    return event_problems(ch, lambda f: git(root, "show", f":{f}"))


ZERO = "0" * 40


def push_problems(root, lines):
    """The event check over every commit a push sends (the host's pre-push hook)."""
    out = []
    for line in lines:
        parts = line.split()
        if len(parts) != 4 or parts[1] == ZERO or parts[2].replace("refs/heads/", "", 1).startswith(HELD):
            continue
        local, remote = parts[1], parts[3]
        rng = [local, "--not", "--remotes"] if remote == ZERO else [f"{remote}..{local}"]
        for c in git(root, "rev-list", *rng).split():
            ch = []
            for l in git(root, "diff-tree", "-r", "-c", "--root", "--no-commit-id", "--name-status", "--no-renames", c).splitlines():
                if "\t" not in l:
                    continue
                s, f = l.split("\t", 1)
                ch.append(("D" if "D" in s else "A" if set(s) == {"A"} else "M", f.split("\t")[-1]))
            out += [f"{c[:8]}: {p}" for p in event_problems(ch, lambda f, c=c: git(root, "show", f"{c}:{f}"))]
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--job")
    ap.add_argument("--staged-events", metavar="BRANCH", nargs="?", const="")
    ap.add_argument("--push-events", action="store_true")
    a = ap.parse_args(argv)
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
