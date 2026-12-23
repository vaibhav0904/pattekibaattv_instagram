"""Build tests/TRACE.md: requirement -> stories -> cases -> last result.

Run:  python -X utf8 -I tests/build_trace.py
Reads decisions/PRD.md, tests/STORIES.md, tests/cases/*.md and tests/results.csv.
Exits with 1 if a requirement has no story, a story names an unknown requirement or none,
a story has no case, or the PRD and a story disagree about which requirement it tests.

A case's status is its last result in results.csv ("pass", "partly", "fail", "blocked"), "stale" if it passed before
its text changed (the hash in results.csv no longer matches), "blocked" if it is not passed and its "**Needs:**" line
names a product piece that does not exist yet (or its recorded result is "blocked"), else "not run".
A story is "passed" only if every one of its cases passed; "failing" if any case failed (review 7: Z9 showed "not
run" with R98 failed); "partly" if some passed or partly passed; "stale" if a case passed before it changed;
"blocked" if none has run and at least one is blocked; otherwise "not run". The blocked table lists every blocked
case with what it needs.
"""
import csv
import hashlib
import datetime as dt
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(ROOT)


def read(*p):
    with open(os.path.join(*p), encoding="utf-8") as f:
        return f.read()


problems = []

# requirements and the stories the PRD names for them
prd = read(REPO, "decisions", "PRD.md")
reqs = {}
for m in re.finditer(r"^\| (REQ-\d+[a-z]?) \| (.+?) \| [^|]* \| ([^|]*) \|\s*$", prd, re.M):
    reqs[m.group(1)] = {"text": m.group(2), "stories": re.findall(r"[A-Z]\d+", m.group(3))}
for m in re.finditer(r"^\| (REQ-\d+[a-z]?) \| (.+?) \| [^|]* \| ([^|]*) \|\s*$", prd, re.M):
    pass
# the alarm table names stories with a range, X1–X12
for rid, r in reqs.items():
    if not r["stories"]:
        problems.append(f"{rid}: no story in the PRD")

# stories and the requirements they name
stories_text = read(ROOT, "STORIES.md")
stories = {}
for m in re.finditer(r"^\| ([A-Z]\d+) \| (.+?) \| (.+?) \| ([^|]*) \|\s*$", stories_text, re.M):
    named = []
    for n in re.findall(r"\d+[a-z]?", m.group(4)):
        named.append("REQ-" + (n if len(n.rstrip("abcdefghijklmn")) >= 2 else n.zfill(2)))
    stories[m.group(1)] = {"want": m.group(2), "reqs": named}
for sid, s in stories.items():
    if not s["reqs"]:
        problems.append(f"{sid}: names no requirement")
    for r in s["reqs"]:
        if r not in reqs:
            problems.append(f"{sid}: names {r}, which is not in the PRD")
        elif sid not in reqs[r]["stories"]:
            problems.append(f"{sid}: says it tests {r}, but the PRD does not list {sid} under {r}")
for rid, r in reqs.items():
    for sid in r["stories"]:
        if sid not in stories:
            problems.append(f"{rid}: names story {sid}, which is not in STORIES.md")

# cases
# Product pieces not built yet (round 4 review: a case is blocked by what it needs, not by which file it is in; review 7:
# derived from each case's own "**Needs:**" line). A piece is built the day its file exists: then the case is no
# longer blocked, and runs.
NOT_BUILT = {}  # path -> what it is, for each piece a case names that does not exist yet
cases = {}
for name in ("rehearsal.md", "unit.md", "system.md"):
    text = read(ROOT, "cases", name)
    for block in re.split(r"\n(?=#{2,3} (?:R\d{2,3}|U-[A-Z]\d+) )", text):
        m = re.match(r"#{2,3} (R\d{2,3}|U-[A-Z]\d+) ", block)  # R100 and on (review 7)
        if not m:
            continue
        sm = re.search(r"\*\*Stories:\*\* ([^\n]+)", block)
        live = "(live)" in block.split("\n", 1)[0] or "(Phase D)" in block.split("\n", 1)[0]
        nm = re.search(r"\*\*Needs:\*\* ([^\n]+)", block)
        needs = []
        for path, what in re.findall(r"`([^`]+)` \(([^)]+)\)", nm.group(1) if nm else ""):
            if not os.path.exists(os.path.join(REPO, path)):
                NOT_BUILT[path] = what
                needs.append(path)
        cases[m.group(1)] = {"stories": re.findall(r"[A-Z]\d+", sm.group(1)) if sm else [], "file": name,
                             "live": live, "needs": needs,
                             "hash": hashlib.sha256(block.strip().encode("utf-8")).hexdigest()[:12]}

results = {r["case"]: r for r in csv.DictReader(open(os.path.join(ROOT, "results.csv"), encoding="utf-8"))}


def case_status(cid):
    """A recorded pass or partly counts only if the case text still has the hash recorded with it (second
    review, 22 Dec 2026): otherwise the case changed after it was run, and it is stale. A case that needs a piece
    not built yet is blocked unless it passed (review 7: R84-R86 and R93 showed "not run")."""
    r = results.get(cid)
    c = cases.get(cid, {})
    if r and r["result"] in ("pass", "partly") and r.get("case_hash", "") != c.get("hash"):
        return "stale"
    if r and r["result"] in ("pass", "partly", "fail"):
        return r["result"]
    if c.get("needs") or (r and r["result"] == "blocked"):
        return "blocked"
    return r["result"] if r else "not run"


def blocked_by(cid):
    """What a blocked case waits for: its missing pieces, or the reason recorded with its result."""
    c, r = cases.get(cid, {}), results.get(cid)
    if c.get("needs"):
        return "; ".join(f"`{p}` ({NOT_BUILT[p]})" for p in c["needs"])
    return (r or {}).get("note", "").split(";")[0][:120] or "recorded as blocked"


def story_status(sid):
    cs = [c for c, v in cases.items() if sid in v["stories"]]
    if not cs:
        return "no case", cs
    st = [case_status(c) for c in cs]
    if all(s == "pass" for s in st):
        return "passed", cs
    if any(s == "fail" for s in st):
        return "failing", cs
    if any(s in ("pass", "partly") for s in st):
        return "partly", cs
    if any(s == "stale" for s in st):
        return "stale", cs
    if any(s == "blocked" for s in st):
        return "blocked", cs
    return "not run", cs


for sid in stories:
    if story_status(sid)[0] == "no case":
        problems.append(f"{sid}: no test case")

# write TRACE.md
today = dt.date.today().strftime("%d %b %Y").lstrip("0")
out = [f"# Trace: requirement → story → case → result", "",
       f"Last updated: {today} · built by `build_trace.py`; do not edit by hand", "",
       "Statuses: **passed** every case passed · **failing** a case failed · **partly** some passed · **stale** passed "
       "before the case changed · **blocked** none has run and a case needs a piece not built yet or is recorded blocked "
       "(listed under the table) · **not run** · **no case**.", ""]
counts = {}
for sid in stories:
    counts[story_status(sid)[0]] = counts.get(story_status(sid)[0], 0) + 1
out += ["## Totals", "",
        f"{len(reqs)} requirements · {len(stories)} stories · {len(cases)} cases · " +
        " · ".join(f"{k}: {v}" for k, v in sorted(counts.items())), ""]
out += ["## By requirement", "", "| REQ | Stories | Cases | Status |", "|---|---|---|---|"]
for rid, r in reqs.items():
    cs = sorted({c for s in r["stories"] for c in story_status(s)[1]})
    sts = [story_status(s)[0] for s in r["stories"] if s in stories]
    status = "passed" if sts and all(x == "passed" for x in sts) else (
        "partly" if any(x in ("passed", "partly") for x in sts) else (sts[0] if sts else "no story"))
    out.append(f"| {rid} | {', '.join(r['stories'])} | {', '.join(cs)} | {status} |")
out += ["", "## By story", "", "| Story | Cases | Case results | Status |", "|---|---|---|---|"]
for sid in stories:
    st, cs = story_status(sid)
    live = [c for c in cs if cases[c]["live"]]
    res = ", ".join(f"{c} {case_status(c)}" + (" (live)" if c in live else "") for c in cs)
    out.append(f"| {sid} | {', '.join(cs)} | {res} | {st} |")
out += ["", "## Blocked cases: what each needs", "", "| Case | Stories | Waits for |", "|---|---|---|"]
for c in cases:
    if case_status(c) == "blocked":
        out.append(f"| {c} | {', '.join(cases[c]['stories'])} | {blocked_by(c)} |")
if problems:
    out += ["", "## Problems", ""] + [f"- {p}" for p in problems]
with open(os.path.join(ROOT, "TRACE.md"), "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(out) + "\n")
print(f"{len(reqs)} requirements, {len(stories)} stories, {len(cases)} cases;",
      ", ".join(f"{k}: {v}" for k, v in sorted(counts.items())))
cst = [case_status(c) for c in cases]
print("cases:", ", ".join(f"{k} {cst.count(k)}" for k in sorted(set(cst))), "| not built:",
      "; ".join(f"{k} ({sum(k in v['needs'] for v in cases.values())} cases)" for k in NOT_BUILT) or "none")
for p in problems:
    print("PROBLEM:", p)
sys.exit(1 if problems else 0)
