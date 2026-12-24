"""Gate 1 of the making steps (reels/MAKING.md step 4), the part a script can decide (case R88, batch 15).

Usage (from the folder root):
  python -I _tools/gate1.py --film T044 [--root <folder>]
  python -I _tools/gate1.py --script <script.txt> --research <research.md>

Fails (exit 1), one line for each problem, naming the file, the line and the rule in reels/FACTS.md, when:
  - a script line tells the viewer what to buy, sell or invest in, or promises a return ("No investment advice");
  - a script line names a party or a leader ("No party or leader named");
  - a number in `research.md` has fewer than two sources, or both sources are the same origin
    ("Two independent good sources", "Pages that repeat one origin count as one source").
`ledger.py precheck` runs it too, so a reel that fails gate 1 never gets a `made` event. The score out of 24 and the four
must-pass answers are still read by the agent (reels/RECIPE.md); this only stops what is never allowed.
"""
import argparse
import os
import re
import sys

ADVICE = [r"kharid\s*lo", r"kharido\b", r"\bkharid\s+(le|lo)\b", r"bech\s*do", r"\binvest\s+(in|karo|kar\s*do)\b", r"\bbuy\s+(this|it|now)\b",
          r"\bsell\s+(this|it|now)\b", r"pakka\s+fayda", r"guaranteed", r"assured\s+returns?", r"\byou\s+will\s+earn\b",
          r"\(advice\b"]
PARTY = [r"\[PARTY", r"\bBJP\b", r"\bCongress\b", r"\bAAP\b", r"\bTMC\b", r"\bSP\b(?=\s+(ki|ka|ke|party))", r"\bBSP\b", r"\bShiv\s*Sena\b",
         r"\bModi\b", r"\bRahul\s+Gandhi\b", r"\bKejriwal\b", r"\bMamata\b", r"\bYogi\b", r"\bAmit\s+Shah\b", r"\(names a party"]


def check_script(path):
    out = []
    for n, line in enumerate(open(path, encoding="utf-8").read().splitlines(), 1):
        for pat in ADVICE:
            if re.search(pat, line, re.I):
                out.append(f"{path} line {n}: tells him what to buy or promises a return: \"{line.strip()[:80]}\" "
                           f"(reels/FACTS.md, Never: no investment advice)")
                break
        for pat in PARTY:
            if re.search(pat, line):
                out.append(f"{path} line {n}: names a party or a leader: \"{line.strip()[:80]}\" "
                           f"(reels/FACTS.md, Never: no party or leader named)")
                break
    return out


def origin(s):
    s = s.strip().lower()
    m = re.search(r"(?:https?://)?(?:www\.)?([a-z0-9.-]+\.[a-z]{2,})", s)
    return m.group(1) if m else s


def check_research(path):
    out = []
    for n, line in enumerate(open(path, encoding="utf-8").read().splitlines(), 1):
        if not line.startswith("|") or re.match(r"^\|[\s:-]+\|", line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 3 or cells[0].lower() in ("number", ""):
            continue
        if not re.search(r"\d", cells[0]):
            continue
        srcs = [c for c in cells[1:3] if c and c.lower() not in ("(none)", "none", "-", "n/a")]
        if len(srcs) < 2:
            out.append(f"{path} line {n}: \"{cells[0]}\" has {len(srcs)} source (needs two independent ones) "
                       f"(reels/FACTS.md, Every number)")
        elif origin(srcs[0]) == origin(srcs[1]):
            out.append(f"{path} line {n}: \"{cells[0]}\": both sources are {origin(srcs[0])}, which counts as one "
                       f"(reels/FACTS.md, Every number)")
    return out


def check_film(root, film):
    d = os.path.join(root, "reels", "scripts", film)
    out = []
    for name, fn in (("script.txt", check_script), ("research.md", check_research)):
        p = os.path.join(d, name)
        if os.path.exists(p):
            out += fn(p)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--film")
    ap.add_argument("--script")
    ap.add_argument("--research")
    a = ap.parse_args(argv)
    problems = []
    if a.film:
        problems += check_film(a.root, a.film)
    if a.script:
        problems += check_script(a.script)
    if a.research:
        problems += check_research(a.research)
    for p in problems:
        print("GATE 1 FAILED:", p)
    if not problems:
        print("gate 1 (script part): nothing that is never allowed")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
