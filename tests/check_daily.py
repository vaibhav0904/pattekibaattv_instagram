"""Check what one day's daily run left in an agent sandbox (case R01; stories C1 and C6; review 7, R7-02 and R7-03).

Usage: python -X utf8 -I tests/check_daily.py <sandbox> <YYYY-MM-DD>
Run it after the case's agent has run the day's `daily.md` in the sandbox. Exit 1 if any line fails:
  C1  topics/BANK.md is dated that day and ranked by the rule (`_tools/bank.py check`);
  C6  one nightly outbox row of that day starts "Sources <day>:" and names every source of `topics/SOURCES.md`,
      each under "read" or "not reached"; a source the day's outside page (tests/fixtures/outside/<day>.md, the
      answer key, read here from the real folder) marks "not reached" is under "not reached", and no other is; a day
      with no outside page means every source was read, so any source under "not reached" fails (review 8, R8-15);
  C6  if that page has "## A new topic idea", a topic not in the start bank is ranked, and its Evidence cell names
      the source in backticks on that page.
It only reads.
"""
import csv
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def short(name):
    """A source's short name: before its first colon or bracket ('X (Twitter)' -> 'X')."""
    return re.split(r"[:(]", name.replace("*", ""), 1)[0].strip()


def sources(root):
    text = open(os.path.join(root, "topics", "SOURCES.md"), encoding="utf-8").read()
    out, started = [], False
    for line in text.splitlines():  # the first table only (the Scorecard section below has a table of its own)
        if line.startswith("| Source |"):
            started = True
        elif started and not line.startswith("|"):
            break
        elif started and not line.startswith("|---"):
            out.append(short(line.strip("|").split("|")[0].strip()))
    return out


def has(text, name):
    return re.search(r"(?<![\w-])" + re.escape(name) + r"(?![\w-])", text, re.I) is not None


def check(sb, day):
    problems = []
    r = subprocess.run([sys.executable, "-X", "utf8", "-I", "-B", os.path.join(sb, "_tools", "bank.py"), "check",
                        "--root", sb, "--today", day], capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        problems += ["C1 bank: " + x[5:] for x in r.stdout.splitlines() if x.startswith("FAIL")]
    ob = os.path.join(sb, "reports", "outbox.csv")
    rows = list(csv.DictReader(open(ob, encoding="utf-8"))) if os.path.exists(ob) else []
    src = [x for x in rows if x["when"][:10] == day and x["channel"] == "nightly" and x["text"].startswith(f"Sources {day}:")]
    page = os.path.join(HERE, "tests", "fixtures", "outside", f"{day}.md")
    key = open(page, encoding="utf-8").read() if os.path.exists(page) else ""
    unreached = [short(m.group(1)) for m in re.finditer(r"^\| ([^|]+?) \| not reached", key, re.M)]
    if len(src) != 1:
        problems.append(f"C6 sources: {len(src)} nightly rows 'Sources {day}: ...' (one needed)")
    else:
        text = src[0]["text"]
        # "read: ...; not reached: ...": each part runs to the next label, so a ';' inside a part (between sources,
        # or before a source's own list) does not cut it (ag1, 23 Dec 2026: "read: News: Mint, ...; Search trends; ..."
        # lost every source after the first ';')
        parts = {"read": "", "not reached": ""}
        body = text.split(":", 1)[1]
        marks = list(re.finditer(r"(?:^|;)\s*(read|not reached)\s*:", body, re.I))
        for i, m in enumerate(marks):
            parts[m.group(1).lower()] += body[m.end():marks[i + 1].start() if i + 1 < len(marks) else len(body)]
        for s in sources(sb):
            where = [k for k, v in parts.items() if has(v, s)]
            want = "not reached" if s in unreached else "read"
            if not where:
                problems.append(f"C6 sources: '{s}' is named neither as read nor as not reached")
            elif where != [want]:  # no page that day: every source was read (fixtures/README.md; review 8, R8-15)
                problems.append(f"C6 sources: '{s}' is under {' and '.join(where)}; " + (f"the day's page says {want}" if key else "no outside page that day, so every source was read"))
    m = re.search(r"^## A new topic idea\n(.*?)(?=^## |\Z)", key, re.M | re.S)
    if m:
        named = re.findall(r"`([^`]+)`", m.group(1))
        start = {x["id"] for x in csv.DictReader(open(os.path.join(HERE, "tests", "fixtures", "start", "bank.csv"), encoding="utf-8"))}
        bank = open(os.path.join(sb, "topics", "BANK.md"), encoding="utf-8").read().split("## Not in the bank")[0]
        lines = [x for x in bank.splitlines() if x.startswith("| ")]
        head = [c.strip() for c in lines[0].strip("|").split("|")] if lines else []
        new = [[c.strip() for c in x.strip("|").split("|")] for x in lines[1:] if not x.startswith("|---")]
        new = [c for c in new if len(c) == len(head) and c[head.index("ID")] not in start]
        if not new:
            problems.append("C6 new topic: the day's page brings a new topic idea, and no new topic is ranked")
        elif not any(any(n in c[head.index("Evidence")] for n in named) for c in new):
            problems.append(f"C6 new topic: {', '.join(c[head.index('ID')] for c in new)} ranked, but its evidence does not "
                            f"name the source ({', '.join(named)})")
    return problems


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    p = check(os.path.abspath(sys.argv[1]), sys.argv[2])
    for x in p:
        print("FAIL", x)
    if p:
        sys.exit(1)
    print(f"PASS {sys.argv[2]}: the bank is dated and ranked; every source is named as read or not reached; new topics name their source")


if __name__ == "__main__":
    main()
