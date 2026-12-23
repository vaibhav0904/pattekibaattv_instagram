"""Hold a job to its own files and to the size limits (REQ-102; case R78, batch 15).

Usage (from the folder root, after the job ran and before the wrapper commits):
  python -I _tools/job_guard.py --job weekly [--root <folder>]

It compares the folder with the last commit (git) and refuses (exit 1) if:
  - a changed file is not on the job's "Writes" list (`agent/jobs/<job>.md`: every path in backticks; a few
    shared files every job may write are listed in SHARED), or
  - more than 10 rows of learning/PLAYBOOK.md changed, or
  - more than 5 change notices were added to reports/CHANGES.md, or
  - a new or changed file in data/events/ is a founder answer (events.FOUNDER_TYPES: yes, no, change, away, ...).
    Only the founder answers, at the desk or in his chat on the computer; a host job's AI reads outside pages, so an
    answer it writes is never his (founder, 23 Dec 2026; review 8, R8-01). events.state() ignores one anyway.
  - a new or changed file in data/events/ is an `audit_ack` (only Claude on the computer acknowledges a commit the
    morning rule audit names; review 9, R9-09). rule_pages.py --audit ignores a host-written one anyway.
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


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--job", required=True)
    a = ap.parse_args(argv)
    allowed = allowed_for(a.root, a.job)
    problems = []
    changed = []
    for line in git(a.root, "status", "--porcelain", "-uall").splitlines():
        changed.append(line[3:].strip().strip('"').split(" -> ")[-1])
    for f in changed:
        if not any(f == p or (p.endswith("/") and f.startswith(p)) for p in allowed):
            problems.append(f"{f} is not on the {a.job} job's Writes list")
    for f in changed:
        if f.startswith("data/events/") and f.endswith(".json") and os.path.isfile(os.path.join(a.root, f)):
            try:
                kind = json.load(open(os.path.join(a.root, f), encoding="utf-8")).get("type")
            except (OSError, ValueError, AttributeError):
                kind = None
            if kind in FOUNDER_TYPES:
                problems.append(f"{f} is a founder answer ({kind}) written by the {a.job} job: only the founder answers")
            elif kind == "audit_ack":  # the host may never excuse its own rule-page commits (review 9, R9-09)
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
