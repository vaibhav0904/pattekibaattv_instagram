"""The go-live switch list (agent/GOLIVE.md; stories Z2 and Z6; review 7, R7-38). It only reads.

Usage:
  python -I _tools/switch_list.py check [--page agent/GOLIVE.md]   the list's rules; exit 1 with the problems
  python -I _tools/switch_list.py plan  [--page agent/GOLIVE.md]   what goes off now, at the switch, and what stays on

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


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["check", "plan"])
    ap.add_argument("--page", default=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "agent", "GOLIVE.md"))
    a = ap.parse_args()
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
