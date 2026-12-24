"""His calendar, used and checked (story W5; case R81, batch 15).

Usage (from the folder root):
  python -I _tools/calendar_check.py bank        every ranked topic that scores 4 or 5 on "why now" must cite his year
  python -I _tools/calendar_check.py checks      the dates `topics/CALENDAR.md` marks "check", for the yearly check
  python -I _tools/calendar_check.py checked --year <year>
                                                 every "check" row has its line of that year in `topics/CALENDAR_CHECKS.md`
It reads `topics/BANK.md` (the Ranked table: column 6 of the seven score lines, and the Evidence column) and
`topics/CALENDAR.md`. `bank` prints one line for each topic that scores 4 or 5 on line 6 and fails (exit 1) if its evidence
does not cite `CALENDAR.md` or "his year" with the row's "When" (for example "his year: January, tax-proof season").
`checks` prints each row whose text says "(check)": the daily job confirms each from an official source in January and writes
the result, or "not reached", in `topics/CALENDAR_CHECKS.md`, a data page (`CALENDAR.md` is a rule page the host's hooks hold
back: review 9, R9-04). `checked` fails (exit 1) naming each "check" row with no line of that year, or a line with no
source or day read that does not say "not reached". It only reads.
"""
import argparse
import os
import re
import sys


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def calendar_rows(root):
    out = []
    for l in open(os.path.join(root, "topics", "CALENDAR.md"), encoding="utf-8").read().splitlines():
        if l.startswith("|") and not re.match(r"^\|[\s:-]+\|", l):
            c = cells(l)
            if len(c) >= 3 and c[0] != "When":
                out.append(c)
    return out


def check_rows(root):
    return [c for c in calendar_rows(root) if re.search(r"\bcheck\)", " ".join(c))]


def checked(root, year):
    """Problems with the year's checks in topics/CALENDAR_CHECKS.md (one per "check" row missing or incomplete)."""
    p = os.path.join(root, "topics", "CALENDAR_CHECKS.md")
    lines = []
    if os.path.exists(p):
        for l in open(p, encoding="utf-8").read().splitlines():
            if l.startswith("|") and not re.match(r"^\|[\s:-]+\|", l):
                c = cells(l)
                if len(c) >= 5 and c[0] == str(year):
                    lines.append(c)
    problems = []
    for row in check_rows(root):
        mine = [c for c in lines if c[1].lower() == row[0].lower()]
        if not mine:
            problems.append(f"{row[0]} ({row[1]}): no line for {year} in topics/CALENDAR_CHECKS.md")
        elif not any("not reached" in c[2].lower() or (c[3] and c[4]) for c in mine):
            problems.append(f"{row[0]}: its {year} line names no source and day read, and does not say \"not reached\"")
    return problems


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["bank", "checks", "checked"])
    ap.add_argument("--root", default=".")
    ap.add_argument("--year", type=int)
    a = ap.parse_args(argv)
    if a.cmd == "checks":
        for c in check_rows(a.root):
            print(f"check: {c[0]}: {c[1]}")
        return 0
    if a.cmd == "checked":
        if not a.year:
            ap.error("checked needs --year")
        probs = checked(a.root, a.year)
        for x in probs:
            print("MISSING:", x)
        print(f"calendar checks {a.year}: " + (f"{len(probs)} rows not checked" if probs else f"every \"check\" row has its line"))
        return 1 if probs else 0
    whens = [c[0].lower() for c in calendar_rows(a.root)]
    text = open(os.path.join(a.root, "topics", "BANK.md"), encoding="utf-8").read()
    head = None
    bad = 0
    for l in text.split("## Not in the bank")[0].splitlines():
        if l.startswith("| Rank"):
            head = cells(l)
        elif head and l.startswith("|") and not re.match(r"^\|[\s:-]+\|", l):
            c = cells(l)
            if len(c) != len(head):
                continue
            row = dict(zip(head, c))
            try:
                why = int(row["6"])
            except (KeyError, ValueError):
                continue
            if why >= 4:
                ev = row.get("Evidence", "")
                cited = bool(re.search(r"CALENDAR|his year", ev, re.I)) and any(w in ev.lower() or w.split(" ")[0] in ev.lower() for w in whens)
                print(f"{row['ID']}: why now {why}: " + ("cites his year" if cited else "NO CALENDAR LINE CITED"))
                bad += not cited
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
