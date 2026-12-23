"""Build tests/TRACE.md: requirement -> stories -> cases -> last result.

Run:  python -X utf8 -I tests/build_trace.py
Reads decisions/PRD.md, tests/STORIES.md, tests/cases/*.md and tests/results.csv.
Exits with 1 if a requirement has no story, a story names an unknown requirement or none,
a story has no case, or the PRD and a story disagree about which requirement it tests.

A story is "passed" only if every one of its cases passed; "partly" if some passed or partly
passed; "stale" if a case passed before it changed (its text no longer matches the hash in results.csv);
otherwise "not run".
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
# Product pieces not built yet, and the words that show a case needs one (round 4 review: a case is blocked by what
# it needs, not by which file it is in). Remove a piece from this list the day it is built.
NOT_BUILT = {}  # desk.py, ledger.py apply-events and alarms.py were built on 22 Dec 2026
cases = {}
for name in ("rehearsal.md", "unit.md", "system.md"):
    text = read(ROOT, "cases", name)
    for block in re.split(r"\n(?=#{2,3} (?:R\d{2,3}|U-[A-Z]\d+) )", text):
        m = re.match(r"#{2,3} (R\d{2,3}|U-[A-Z]\d+) ", block)  # R100 and on (review 7)
        if not m:
            continue
        sm = re.search(r"\*\*Stories:\*\* ([^\n]+)", block)
        live = "(live)" in block.split("\n", 1)[0] or "(Phase D)" in block.split("\n", 1)[0]
        needs = [k for k, pats in NOT_BUILT.items() if any(re.search(x, block) for x in pats)]
        cases[m.group(1)] = {"stories": re.findall(r"[A-Z]\d+", sm.group(1)) if sm else [], "file": name,
                             "live": live, "needs": needs,
                             "hash": hashlib.sha256(block.strip().encode("utf-8")).hexdigest()[:12]}

results = {r["case"]: r for r in csv.DictReader(open(os.path.join(ROOT, "results.csv"), encoding="utf-8"))}


def case_status(cid):
    """A recorded pass or partly counts only if the case text still has the hash recorded with it (second
    review, 22 Dec 2026): otherwise the case changed after it was run, and it is stale."""
    r = results.get(cid)
    if not r:
        c = cases.get(cid, {})
        return "blocked" if c.get("needs") and not c.get("live") else "not run"
    if r["result"] in ("pass", "partly") and r.get("case_hash", "") != cases.get(cid, {}).get("hash"):
        return "stale"
    return r["result"]


def story_status(sid):
    cs = [c for c, v in cases.items() if sid in v["stories"]]
    if not cs:
        return "no case", cs
    st = [case_status(c) for c in cs]
    if all(s == "pass" for s in st):
        return "passed", cs
    if any(s in ("pass", "partly") for s in st):
        return "partly", cs
    if any(s == "stale" for s in st):
        return "stale", cs
    if all(s == "blocked" for s in st):
        return "blocked", cs
    return "not run", cs


for sid in stories:
    if story_status(sid)[0] == "no case":
        problems.append(f"{sid}: no test case")

# write TRACE.md
today = dt.date.today().strftime("%d %b %Y").lstrip("0")
out = [f"# Trace: requirement → story → case → result", "",
       f"Last updated: {today} · built by `build_trace.py`; do not edit by hand", "",
       "Statuses: **passed** every case passed · **partly** some passed · **stale** passed before the case changed · "
       "**blocked** its cases need a product piece not built yet (listed under the table) · **not run** · **no case**.", ""]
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
out += ["", "## Blocked cases: what each needs", "", "| Piece not built yet | Cases |", "|---|---|"]
for k in NOT_BUILT:
    out.append(f"| {k} | {', '.join(c for c, v in cases.items() if k in v['needs'] and not results.get(c))} |")
if problems:
    out += ["", "## Problems", ""] + [f"- {p}" for p in problems]
with open(os.path.join(ROOT, "TRACE.md"), "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(out) + "\n")
print(f"{len(reqs)} requirements, {len(stories)} stories, {len(cases)} cases;",
      ", ".join(f"{k}: {v}" for k, v in sorted(counts.items())))
cst = [case_status(c) for c in cases]
print("cases:", ", ".join(f"{k} {cst.count(k)}" for k in sorted(set(cst))), "| needs:",
      "; ".join(f"{k} {sum(k in v['needs'] for v in cases.values())}" for k in NOT_BUILT))
for p in problems:
    print("PROBLEM:", p)
sys.exit(1 if problems else 0)
