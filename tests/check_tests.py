"""Check that the stories, the test cases and the made-up data agree.

Run:  python -I tests/check_tests.py
Prints a coverage table and exits with 1 if anything is wrong:
  - a story with no test case;
  - a case naming a story that does not exist;
  - a case naming a fixture file that does not exist;
  - a rehearsal case with no planted reel or event behind it, where one is needed;
  - a fixture that looks real (an S film number, a real Instagram link, a 2026 date);
  - a case with more than one row in tests/results.csv (review 10, R10-05).
"""
import csv
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
FIX = os.path.join(ROOT, "fixtures")
problems = []
MISSING_ON_PURPOSE = {"pulls/2030-01-25"}  # R16: the day the pull fails


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


stories_text = read(os.path.join(ROOT, "STORIES.md"))
stories = re.findall(r"^\| ([A-Z]\d+) \|", stories_text, re.M)
if len(stories) != len(set(stories)):
    problems.append("a story ID is used twice in STORIES.md")

cases = {}
for name in ("rehearsal.md", "unit.md", "system.md"):
    text = read(os.path.join(ROOT, "cases", name))
    for block in re.split(r"\n(?=#{2,3} [RU]-?[A-Z]?\d)", text):
        m = re.match(r"#{2,3} ((?:R\d{2,3})|(?:U-[A-Z]\d+)) ", block)  # R100 and on (review 7)
        if not m:
            continue
        cid = m.group(1)
        sm = re.search(r"\*\*Stories:\*\* ([^\n]+)", block)
        named = re.findall(r"[A-Z]\d+", sm.group(1)) if sm else []
        if not named:
            problems.append(f"{cid}: names no story")
        cases[cid] = (named, block)

for cid, (named, block) in cases.items():
    for s in named:
        if s not in stories:
            problems.append(f"{cid}: names story {s}, which is not in STORIES.md")
    for ref in re.findall(r"`(?:\.\./fixtures/)?((?:pulls|outside|chat|graphs|beats|leak|start|readings|variants)/[^`\s]+)`", block):
        if "<" in ref:
            continue
        if ref in MISSING_ON_PURPOSE:
            if os.path.exists(os.path.join(FIX, ref)):
                problems.append(f"{cid}: fixtures/{ref} must be missing, but it exists")
            continue
        if not os.path.exists(os.path.join(FIX, ref)):
            problems.append(f"{cid}: refers to fixtures/{ref}, which does not exist")

# One row per case in results.csv (review 10, R10-05): build_trace.py reads the last row of a case, so a second row
# hides which result is meant. A new run replaces the case's row; the full history is in tests/runs/.
with open(os.path.join(ROOT, "results.csv"), encoding="utf-8") as f:
    seen = {}
    for r in csv.DictReader(f):
        seen[r["case"]] = seen.get(r["case"], 0) + 1
for cid, n in seen.items():
    if n > 1:
        problems.append(f"tests/results.csv: {cid} has {n} rows; keep one per case (the newest)")

covered = {s: [c for c, (named, _) in cases.items() if s in named] for s in stories}
for s, cs in covered.items():
    if not cs:
        problems.append(f"story {s} has no test case")

# Every rehearsal case that plants something must find it in the data.
with open(os.path.join(FIX, "reels_truth.csv"), encoding="utf-8") as f:
    truth = list(csv.DictReader(f))
with open(os.path.join(FIX, "shelf_truth.csv"), encoding="utf-8") as f:
    shelf = list(csv.DictReader(f))
planted = " ".join(r["planted"] for r in truth + [dict(planted=s["why_on_shelf"]) for s in shelf])
needs_plant = ["R02", "R03", "R04", "R08", "R09", "R10", "R11", "R12", "R13", "R14", "R15", "R17", "R18",
               "R19", "R34"]
for cid in needs_plant:
    if cid + "-" not in planted:
        problems.append(f"{cid}: no reel in the data is planted for it")

# Nothing in the fixtures may look real.
for dirpath, _, files in os.walk(FIX):
    if "_build" in dirpath:
        continue
    for fn in files:
        if fn.endswith(".png"):
            continue
        text = read(os.path.join(dirpath, fn))
        rel = os.path.relpath(os.path.join(dirpath, fn), FIX)
        if re.search(r"instagram\.com", text):
            problems.append(f"fixtures/{rel}: has a real Instagram link")
        if re.search(r"\bS\d{3}\b", text) and "S134-style" not in text:
            problems.append(f"fixtures/{rel}: has a real-looking film number")
        if re.search(r"\b2026-\d\d-\d\d\b", text):
            problems.append(f"fixtures/{rel}: has a real-looking date")

print(f"{len(stories)} stories, {len(cases)} cases "
      f"({sum(1 for c in cases if c.startswith('R'))} rehearsal, {sum(1 for c in cases if c.startswith('U'))} unit)\n")
print("Story  Cases")
for s in stories:
    print(f"{s:6} {', '.join(covered[s]) or '-'}")
if problems:
    print("\nProblems:")
    for p in problems:
        print(" -", p)
    sys.exit(1)
print("\nAll stories have cases; every case's stories and fixture files exist; the data looks made-up.")
