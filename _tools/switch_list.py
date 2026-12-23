"""The go-live switch list (agent/GOLIVE.md; stories Z2 and Z6; review 7, R7-38). It only reads.

Usage:
  python -I _tools/switch_list.py check [--page agent/GOLIVE.md]   the list's rules; exit 1 with the problems
  python -I _tools/switch_list.py plan  [--page agent/GOLIVE.md]   what goes off now, at the switch, and what stays on
  python -I _tools/switch_list.py morning --day YYYY-MM-DD [--root <folder>]   the morning after the switch: exactly one
      pull (GOLIVE.md step 7): the host's `data/pulls/<day>/`, and no old-system numbers file that day, which is any
      file `_tools/old_folder.py check` saw added or changed that day whose name holds the date (its `old_folder`
      events). Exit 1 otherwise, naming each (case R85; review 8, R8-14).

The list is the first table on the page with the columns
  | Job | Where it runs | When | What it does | Serves | Overlap with a new job | Recommendation |
Its rules (agent/GOLIVE.md "The rules of the list"):
  1. every cell is filled;
  2. a job that replies to comments is recommended off: this system never replies (PRD N1);
  3. a job that also serves another platform than Instagram, and is not already off, says the founder decides (Z6);
  4. every recommendation starts with "off now", "off at the switch", "off once", "kept on" or "already off".
"""
import argparse
import os
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
COLS = ["Job", "Where it runs", "When", "What it does", "Serves", "Overlap with a new job", "Recommendation"]
STARTS = ("off now", "off at the switch", "off once", "kept on", "already off")


def table(path):
    rows, head = [], None
    for line in open(path, encoding="utf-8").read().splitlines():
        if not line.startswith("|"):
            if head and rows:
                break
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if head is None:
            if cells[:len(COLS)] == COLS:
                head = cells
            continue
        if set(line.replace("|", "").strip()) <= set("-: "):
            continue
        rows.append(dict(zip(head, cells + [""] * (len(head) - len(cells)))))
    return head, rows


def problems(path):
    head, rows = table(path)
    if not head:
        return [f"{path}: no table with the columns {' | '.join(COLS)}"], []
    out = []
    for r in rows:
        j = r["Job"] or "(a row with no job name)"
        for c in COLS:
            if not r.get(c):
                out.append(f"{j}: '{c}' is empty")
        rec = r["Recommendation"].lower()
        if not rec.startswith(STARTS):
            out.append(f"{j}: the recommendation must start with one of: " + ", ".join(STARTS))
        if re.search(r"\brepl(y|ies)\b", r["What it does"], re.I) and not rec.startswith(("off", "already off")):
            out.append(f"{j}: it replies to comments, so it must be recommended off (this system never replies, PRD N1)")
        others = [p.strip() for p in re.split(r",| and ", r["Serves"]) if p.strip() and p.strip().lower() != "instagram"]
        if others and not rec.startswith("already off") and "founder decides" not in rec:
            out.append(f"{j}: it also serves {', '.join(others)}, so the list must say the founder decides (story Z6)")
    return out, rows


def morning(root, day):
    """(problems, lines) for the morning after the switch: one pull, the host's."""
    import glob
    import json
    host = os.path.isfile(os.path.join(root, "data", "pulls", day, "instagram_media.csv"))
    old = []
    for p in sorted(glob.glob(os.path.join(root, "data", "events", "*_old_folder_*.json"))):
        try:
            e = json.load(open(p, encoding="utf-8"))
        except (OSError, ValueError):
            continue
        for c in (e.get("detail") or {}).get("changes", []):
            if c.get("kind") in ("added", "changed") and (c.get("after") or "")[:10] == day and day in c.get("path", ""):
                old.append(c["path"])
    lines = [f"pulls on {day}: the host's {'data/pulls/' + day + '/' if host else 'none'}; the old system's "
             + (", ".join(old) if old else "none")]
    probs = ([] if host else [f"no pull by the host on {day}"]) + \
            [f"the old system also pulled on {day}: {x} (a job marked off is still on)" for x in old]
    return probs, lines


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["check", "plan", "morning"])
    ap.add_argument("--page", default=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "agent", "GOLIVE.md"))
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--day")
    a = ap.parse_args()
    if a.cmd == "morning":
        probs, lines = morning(a.root, a.day)
        print("\n".join(lines + probs))
        sys.exit(1 if probs else 0)
    p, rows = problems(a.page)
    if a.cmd == "check":
        print("\n".join(p) if p else f"switch list: {len(rows)} jobs, every rule kept")
        sys.exit(1 if p else 0)
    for label, starts in (("off now", ("off now",)), ("off at the switch", ("off at the switch", "off once")),
                          ("kept on", ("kept on",)), ("already off", ("already off",))):
        names = [r["Job"] for r in rows if r["Recommendation"].lower().startswith(starts)]
        print(f"{label}: " + (", ".join(names) if names else "none"))
    if p:
        print("problems:\n  " + "\n  ".join(p))
        sys.exit(1)


if __name__ == "__main__":
    main()
