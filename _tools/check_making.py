"""The making job's two checks that a script can settle (reels/MAKING.md steps 4 and 9; topics/RULES.md).

Usage:
  python -X utf8 -I _tools/check_making.py gate <film> 1|2 [--root <folder>]
      Reads the gate table in reels/scripts/<film>/research.md ("## Gate 1" or "## Gate 2"), adds the scores itself
      and compares them with reels/RECIPE.md: 18 or more of 24, hook passed, check 8 at 4, checks 1, 4 and 5 at
      1 or more. Prints PASS, or FAIL with the lines that lost points. Exit 1 on FAIL: the script is not voiced
      (gate 1), the reel is not put to the founder (gate 2).
  python -X utf8 -I _tools/check_making.py bank [--root <folder>]
      Reads topics/BANK.md: each ranked topic must have a score on all seven lines and a cited reason for each in
      "The evidence behind each score". A topic with a line that has none is flagged and cannot be ranked
      (topics/RULES.md). Exit 1 if any topic is flagged.
"""
import argparse
import os
import re
import sys

MUST = {"1": 1, "4": 1, "5": 1}


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def gate(root, film, n):
    path = os.path.join(root, "reels", "scripts", film, "research.md")
    if not os.path.isfile(path):
        return [f"{path} is missing"]
    text = open(path, encoding="utf-8").read()
    m = re.search(rf"^## Gate {n}\b.*?$(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not m:
        return [f"research.md has no 'Gate {n}' table: the {'script' if n == '1' else 'reel'} is not scored"]
    scores, hook, problems, stated = {}, None, [], None
    for line in m.group(1).splitlines():
        if not line.startswith("|"):
            continue
        c = cells(line)
        if len(c) < 2 or set(c[0]) <= set("-: ") or c[0] == "Check":
            continue
        label = c[0].replace("*", "")
        if label.startswith("Hook"):
            hook = c[1].lower().replace("*", "").strip()
        elif label.startswith("Total"):
            mt = re.match(r"(\d+)", c[1].replace("*", ""))
            stated = int(mt.group(1)) if mt else None
        else:
            mk = re.match(r"(\d+) (.+)", label)
            if mk and c[1].replace("*", "").strip().isdigit():
                scores[mk.group(1)] = (mk.group(2), int(c[1].replace("*", "")))
    if hook is None:
        problems.append("the hook line is missing")
    if len(scores) != 10:
        problems.append(f"{len(scores)} of the 10 checks are scored")
    total = sum(v for _, v in scores.values())
    top = lambda k: 4 if k == "8" else 2
    lost = [f"{k} {name} ({v} of {top(k)})" for k, (name, v) in sorted(scores.items(), key=lambda x: int(x[0])) if v < top(k)]
    if total < 18:
        problems.append(f"{total} of 24, 18 needed; points were lost on: " + "; ".join(lost))
    if hook != "pass":
        problems.append("must-pass missed: the hook")
    if "8" in scores and scores["8"][1] < 4:
        problems.append(f"must-pass missed: 8 {scores['8'][0]} is {scores['8'][1]} of 4")
    for k, lo in MUST.items():
        if k in scores and scores[k][1] < lo:
            problems.append(f"must-pass missed: {k} {scores[k][0]} is {scores[k][1]}")
    if stated is not None and stated != total:
        problems.append(f"the page says {stated} but the lines add up to {total}")
    return problems


def bank(root):
    text = open(os.path.join(root, "topics", "BANK.md"), encoding="utf-8").read()
    ev = text.split("## The evidence behind each score", 1)
    evidence = {}
    for b in re.findall(r"^- \*\*(.+?)\*\*(.*?)(?=^- |^## |\Z)", ev[1] if len(ev) > 1 else "", re.M | re.S):
        cited = set()
        for g in re.findall(r"(?<![\w.-])([1-7](?:(?:, | and )[1-7])*):", b[1]):
            cited |= set(re.findall(r"[1-7]", g))
        for tid in re.findall(r"TB-\d+", b[0]):
            evidence.setdefault(tid, set()).update(cited)
    problems = []
    for line in text.split("## The evidence", 1)[0].splitlines():
        c = cells(line) if line.startswith("|") else []
        if len(c) >= 13 and re.fullmatch(r"TB-\d+", c[1]):
            tid, sc = c[1], c[5:12]
            bad = [str(i + 1) for i, s in enumerate(sc) if not s.isdigit() or int(s) == 0]
            nocite = [str(i + 1) for i in range(7) if str(i + 1) not in evidence.get(tid, set())]
            if bad:
                problems.append(f"{tid}: line {', '.join(bad)} has no score")
            if nocite:
                problems.append(f"{tid}: line {', '.join(nocite)} has a score and no evidence, so it cannot be ranked")
    return problems


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["gate", "bank"])
    ap.add_argument("film", nargs="?")
    ap.add_argument("n", nargs="?", choices=["1", "2"])
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    a = ap.parse_args()
    if a.what == "gate":
        if not (a.film and a.n):
            ap.error("gate needs a film and 1 or 2")
        p = gate(a.root, a.film, a.n)
    else:
        p = bank(a.root)
    for x in p:
        print("FAIL", x)
    print(("FAIL" if p else "PASS"), a.what, f"({len(p)} problems)")
    sys.exit(1 if p else 0)


if __name__ == "__main__":
    main()
