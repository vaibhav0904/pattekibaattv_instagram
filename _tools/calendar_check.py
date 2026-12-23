"""His calendar, used and checked (story W5; case R81, batch 15).

Usage (from the folder root):
  python -I _tools/calendar_check.py bank        every ranked topic that scores 4 or 5 on "why now" must cite his year
  python -I _tools/calendar_check.py checks      the dates `topics/CALENDAR.md` marks "check", for the yearly check
It reads `topics/BANK.md` (the Ranked table: column 6 of the seven score lines, and the Evidence column) and
`topics/CALENDAR.md`. `bank` prints one line for each topic that scores 4 or 5 on line 6 and fails (exit 1) if its evidence
does not cite `CALENDAR.md` or "his year" with the row's "When" (for example "his year: January, tax-proof season").
`checks` prints each row whose text says "(check)": the daily job confirms each from an official source in January and writes
the result, or "not reached", under "## Checked <year>" on the calendar page. It only reads.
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


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["bank", "checks"])
    ap.add_argument("--root", default=".")
    a = ap.parse_args(argv)
    if a.cmd == "checks":
        for c in calendar_rows(a.root):
            if re.search(r"\bcheck\)", " ".join(c)):
                print(f"check: {c[0]}: {c[1]}")
        return 0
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
