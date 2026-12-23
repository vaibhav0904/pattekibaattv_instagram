"""The daily re-rank of the evergreen bank (agent/jobs/daily.md step 4; story C1).

Usage (from the folder root):
  python -X utf8 -I _tools/bank.py rank --today 2026-12-24 [--root <folder>] [--note "added TB-13"]
      Re-ranks the "## Ranked" table of topics/BANK.md by total score, highest first. Ties: more on line 7 (follow
      for more), then more on line 4 (a named person), then the lower ID. Renumbers the ranks. Where the table has a
      "Last scored" column, a topic last scored 8 weeks (56 days) ago or more leaves for "## Not in the bank" (the
      agent re-scores it first if it has fresh evidence: topics/RULES.md). Writes today's date at the head of the
      "Last updated" line with what changed, so a page left alone is never mistaken for a job that ran.
  python -X utf8 -I _tools/bank.py check --today 2026-12-24 [--root <folder>]
      Exit 1 if the "Last updated" line does not start with today's date, the ranked order or rank numbers break
      the rule above, or a made topic is still ranked. Only reads. The cases use it after each daily run (R01).
The agent scores and adds topics; this script only orders, dates, takes out made topics and drops by age.
"""
import argparse
import csv
import datetime as dt
import json
import os
import re
import sys

TIE_RULE = "total, then line 7, then line 4, then the lower ID"
MADE_HEAD = "## Made (kept for the monthly score-line check)"
MADE_TABLE = ["| ID | Topic | Made as | 1 | 2 | 3 | 4 | 5 | 6 | 7 | Total |", "|---|---|---|---|---|---|---|---|---|---|---|"]
NOT_MADE = ("refused", "dropped")  # a reel that never reached the desk, or that the founder dropped, leaves its topic open


def made_topics(root):
    """{topic_id: film} of every made topic: a ledger row with a topic_id (not refused or dropped), or a reel with a
    `made` event written on the computer (machine computer) in data/events/ whose reels/scripts/<film>/tags.json names
    the topic (the host's ledger row may not exist yet: S193 to S195 on 23 Dec 2026). Only reads."""
    out, status = {}, {}
    lp = os.path.join(root, "data", "ledger.csv")
    if os.path.exists(lp):
        for r in csv.DictReader(open(lp, encoding="utf-8-sig")):
            status[r.get("film", "")] = r.get("status", "")
            if (r.get("topic_id") or "").strip() and r.get("status") not in NOT_MADE:
                out.setdefault(r["topic_id"].strip(), r["film"])
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import events as E
    for e in E.read_all(root)[0]:  # only files named as events.py names them (review 10, R10-01)
        f = e.get("film") or ""
        if e.get("type") != "made" or e.get("machine") != "computer" or not f or status.get(f) in NOT_MADE:
            continue  # a reel is made only on the computer: a `made` from the host's AI is not one (R10-08)
        tp = os.path.join(root, "reels", "scripts", f, "tags.json")
        try:
            tid = str(json.load(open(tp, encoding="utf-8")).get("topic_id") or "").strip()
        except (OSError, ValueError, AttributeError):
            tid = ""
        if tid:
            out.setdefault(tid, f)
    return out


def add_made(lines, entries):
    """Add rows to the "## Made" table (made at the end of the page if missing); an ID already there is not added
    again. entries: [(id, topic, film, [line 1..7])]. Returns the IDs added."""
    at = next((i for i, x in enumerate(lines) if x.strip().startswith("## Made")), None)
    if at is None:
        while lines and lines[-1] == "":
            lines.pop()
        lines += ["", MADE_HEAD, ""] + MADE_TABLE
        at = len(lines) - 4
    sep = next(i for i in range(at, len(lines)) if lines[i].startswith("|---"))
    end = sep + 1
    while end < len(lines) and lines[end].startswith("|"):
        end += 1
    have = {cells(lines[i])[0] for i in range(sep + 1, end)}
    added = []
    for tid, topic, film, sc in entries:
        if tid in have:
            continue
        lines.insert(end, f"| {tid} | {topic} | {film} | " + " | ".join(str(v) for v in sc)
                     + f" | {sum(num(str(v)) for v in sc)} |")
        end += 1
        have.add(tid)
        added.append(tid)
    return added


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def num(c):
    m = re.search(r"\d+", c.replace("*", ""))
    return int(m.group()) if m else 0


def table(lines):
    """(header index, header cells, [row indexes]) of the ranked table."""
    start = next((i for i, x in enumerate(lines) if x.strip() == "## Ranked"), None)
    if start is None:
        sys.exit("bank: topics/BANK.md has no '## Ranked' section")
    head = next(i for i in range(start, len(lines)) if lines[i].startswith("| Rank"))
    rows = []
    for i in range(head + 2, len(lines)):
        if not lines[i].startswith("|"):
            break
        rows.append(i)
    return head, cells(lines[head]), rows


def key(h, c):
    tid = c[h.index("ID")]
    idn = int(re.sub(r"\D", "", tid) or 0)
    return (-num(c[h.index("Total")]), -num(c[h.index("7")]), -num(c[h.index("4")]), idn)


def fmt(d):
    return d.strftime("%d %b %Y").lstrip("0")


def rank(root, today, note=""):
    p = os.path.join(root, "topics", "BANK.md")
    lines = open(p, encoding="utf-8").read().split("\n")
    head, h, idx = table(lines)
    rows = [cells(lines[i]) for i in idx]
    made_now = made_topics(root)
    made = [c for c in rows if c[h.index("ID")] in made_now]
    rows = [c for c in rows if c[h.index("ID")] not in made_now]
    gone = []
    if "Last scored" in h:
        ls = h.index("Last scored")
        keep = []
        for c in rows:
            try:
                old = dt.date.fromisoformat(c[ls]) + dt.timedelta(days=56) <= today
            except ValueError:
                old = False
            (gone if old else keep).append(c)
        rows = keep
    before = [c[h.index("ID")] for c in rows]
    rows.sort(key=lambda c: key(h, c))
    for n, c in enumerate(rows, 1):
        c[0] = str(n)
    moved = before != [c[h.index("ID")] for c in rows]
    new = ["| " + " | ".join(c) + " |" for c in rows]
    lines[idx[0]:idx[-1] + 1] = new
    if made:
        add_made(lines, [(c[h.index("ID")], c[h.index(next(x for x in h if x.startswith("Topic")))],
                          made_now[c[h.index("ID")]], [c[h.index(str(n))].replace("*", "") for n in range(1, 8)]) for c in made])
    if gone:
        ni = next((i for i, x in enumerate(lines) if x.strip() == "## Not in the bank"), None)
        if ni is None:
            lines += ["", "## Not in the bank", "", "| ID | Topic | Why |", "|---|---|---|"]
            ni = len(lines) - 5
        sep = next(i for i in range(ni, len(lines)) if lines[i].startswith("|---"))
        while sep + 1 < len(lines) and lines[sep + 1].strip() in ("| | | |", "|  |  |  |"):
            del lines[sep + 1]
        ls = h.index("Last scored")
        for c in gone:
            lines.insert(sep + 1, f"| {c[h.index('ID')]} | {c[h.index('Topic')]} | dropped "
                                  f"{fmt(dt.date.fromisoformat(c[ls]) + dt.timedelta(days=56))}: 8 weeks unpicked since "
                                  f"it was scored on {c[ls]}, no fresh evidence (`topics/RULES.md`) |")
    what = [note] if note else []
    if made:
        what.append("made, out of the ranking: " + ", ".join(f"{c[h.index('ID')]} ({made_now[c[h.index('ID')]]})" for c in made))
    if gone:
        what.append("dropped " + ", ".join(c[h.index("ID")] for c in gone) + " (8 weeks unpicked)")
    what.append("re-ranked" + ("" if moved else ", order unchanged") + ("" if note else ", no new topic"))
    stamp = f"{fmt(today)} · " + "; ".join(what)
    for i, x in enumerate(lines):
        if x.startswith("Last updated: "):
            rest = x[len("Last updated: "):]
            # replace an earlier daily stamp of this script, so the line does not grow by one stamp a day
            rest = re.sub(r"^\d{1,2} \w{3} \d{4} · [^·]*re-ranked[^·]*(?:·\s*|$)", "", rest)
            lines[i] = "Last updated: " + stamp + (" · " + rest if rest else "")
            break
    open(p, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
    return stamp


def check(root, today):
    p = os.path.join(root, "topics", "BANK.md")
    lines = open(p, encoding="utf-8").read().split("\n")
    problems = []
    lu = next((x for x in lines if x.startswith("Last updated: ")), "")
    if not lu.startswith(f"Last updated: {fmt(today)} "):
        problems.append(f"the date line is not today ({fmt(today)}): {lu[:60]!r}")
    head, h, idx = table(lines)
    rows = [cells(lines[i]) for i in idx]
    if [c[0] for c in rows] != [str(n) for n in range(1, len(rows) + 1)]:
        problems.append("the ranks are not 1, 2, 3, ... in order")
    for a, b in zip(rows, rows[1:]):
        if key(h, a) > key(h, b):
            problems.append(f"{a[h.index('ID')]} is ranked above {b[h.index('ID')]} against the rule ({TIE_RULE})")
    made_now = made_topics(root)
    for c in rows:
        if c[h.index("ID")] in made_now:
            problems.append(f"{c[h.index('ID')]} is made ({made_now[c[h.index('ID')]]}) and still ranked (REQ-10)")
    if "Last scored" in h:
        ls = h.index("Last scored")
        for c in rows:
            try:
                if dt.date.fromisoformat(c[ls]) + dt.timedelta(days=56) <= today:
                    problems.append(f"{c[h.index('ID')]} was last scored {c[ls]}: 8 weeks unpicked, still ranked")
            except ValueError:
                pass
    return problems


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["rank", "check"])
    ap.add_argument("--today", required=True)
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--note", default="")
    a = ap.parse_args(argv)
    today = dt.date.fromisoformat(a.today)
    if a.cmd == "rank":
        print("topics/BANK.md:", rank(a.root, today, a.note))
        return
    problems = check(a.root, today)
    for x in problems:
        print("FAIL", x)
    if problems:
        sys.exit(1)
    print(f"topics/BANK.md: dated {fmt(today)}, ranked by {TIE_RULE}")


if __name__ == "__main__":
    main()
