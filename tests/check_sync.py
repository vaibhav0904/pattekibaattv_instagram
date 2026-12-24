"""U-S1: the sync table in agent/SYNC.md matches the job files.

Usage: python -X utf8 -I tests/check_sync.py [<folder root>]      (exit 1 if anything does not match)
For every file in agent/jobs/ and agent/local/ it checks that
  - the table in SYNC.md section 1 has a row for it, on the machine the folder says (jobs/ host, local/ computer);
  - the file has a "Writes" section, and every folder or file it names under a backtick is named in the row's
    "Pushes" cell (or is a script the row's job runs through, such as events);
  - the file's own pull and push lines do not contradict the rule (every job pulls first and pushes last);
  - a host job's Writes list names no rule page (agent/SYNC.md section 3) except as a pull request (review 9);
  - a local job writes only new files under data/events/, data/readings/, data/graphs/ or reels/scripts/<film>/
    (SYNC.md section 2), and says it writes nothing else.
"""
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "_tools"))
import rule_pages as RP  # noqa: E402

ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
problems, checks = [], 0


def read(*p):
    return open(os.path.join(ROOT, *p), encoding="utf-8").read()


sync = read("agent", "SYNC.md")
RULES = RP.rule_pages(ROOT)
sec1 = sync.split("## 1.", 1)[1].split("\n## 2.", 1)[0]
rows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in sec1.splitlines() if l.startswith("| ") and not l.startswith("| Job") and not l.startswith("|---")]
assert rows and all(len(r) == 4 for r in rows), "the table in SYNC.md section 1 has changed shape"
# how each job file is named in the table (a word of its row's first cell)
ALIAS = {"verdict": "verdicts", "early-read": "early read", "change-notice": "change-notice", "questions": "questions",
         "approval": "the desk", "hand-reading": "insights reading", "pings": "pings", "scouting": "scouting",
         "readings": "readings", "graph": "graph"}
LOCAL_OK = ("data/events/", "data/readings/", "data/graphs/", "reels/scripts/", "studio/")  # studio/ is never on GitHub


def row_for(stem):
    key = ALIAS.get(stem, stem)
    for r in rows:
        if key in r[0].lower() or f"{stem}.md" in r[0]:
            return r
    return None


for folder, machine in (("jobs", "host"), ("local", "computer")):
    for fn in sorted(os.listdir(os.path.join(ROOT, "agent", folder))):
        if not fn.endswith(".md"):
            continue
        stem, rel = fn[:-3], f"agent/{folder}/{fn}"
        text = read("agent", folder, fn)
        r = row_for(stem)
        checks += 1
        if not r:
            problems.append(f"{rel}: not in the table of agent/SYNC.md section 1")
            continue
        if r[1].lower() != machine:
            problems.append(f"{rel}: the table says it runs on {r[1]}, its folder says {machine}")
        m = re.search(r"^## Writes\s*\n(.*?)(?=\n## |\Z)", text, re.S | re.M)
        if not m:
            problems.append(f"{rel}: no Writes section")
            continue
        writes = m.group(1)
        named = re.findall(r"`([^`]*[/.][^`]*)`", writes)
        for n in named:
            n = n.strip()
            if n.startswith("_tools/") or ".py" in n or n.startswith("python") or "desk.py" in n or n.startswith("gh "):
                continue
            top = n.split("<")[0].rstrip("/")
            hit = top in r[3] or top.split("/")[0] + "/" in r[3] or os.path.basename(top) in r[3]
            if not hit and folder == "jobs":
                problems.append(f"{rel}: writes `{n}`, which the table's row for it does not push ({r[3]})")
        if folder == "jobs":  # a host job's Writes list names no rule page, except as a pull request (review 9, R9-03, R9-04)
            for part in re.split(r"(?<=[,;)])\s+|\.\s+", writes):
                for mm in re.finditer(r"`([^`]*[/.][^`]*)`", part):
                    n = mm.group(1)
                    cited = part[:mm.start()].endswith(("(", ": ")) or n.startswith("_tools/") or ".py" in n
                    if not cited and RP.is_rule(n.strip(), RULES) and "pull request" not in part:
                        problems.append(f"{rel}: its Writes list names `{n}`, a rule page (agent/SYNC.md section 3), "
                                        "not as a pull request: the host's hooks would hold the job's commit")
        if folder == "local":
            for n in named:
                if n.startswith(("_tools/", "python")) or ".py" in n:
                    continue
                if not n.startswith(LOCAL_OK):
                    problems.append(f"{rel}: a local job writes `{n}`; computer jobs write only new files in data/events/, data/readings/, data/graphs/ and reels/scripts/<film>/")
            if not re.search(r"nothing else|only", writes, re.I):
                problems.append(f"{rel}: its Writes section does not say it writes nothing else")
        if re.search(r"(never|do not|don't)\s+push|without pushing|force[- ]push(?!.*never)", text, re.I):
            problems.append(f"{rel}: says something against 'push last' (agent/SYNC.md section 1)")
if "pulls before it reads anything and pushes before it ends" not in sync:
    problems.append("agent/SYNC.md section 1 no longer says a job pulls first and pushes last")
checks += 1
print(f"{checks} checks; " + (f"{len(problems)} problems" if problems else "the table and every job file agree"))
for p in problems:
    print("PROBLEM:", p)
sys.exit(1 if problems else 0)
