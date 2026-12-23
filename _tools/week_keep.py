"""Keep the founder's own slots on a week page (REQ-21, story W3; case R79, batch 15).

Usage (from the folder root, in the git copy):
  python -I _tools/week_keep.py list  --page week/weeks/2030-W03.md
  python -I _tools/week_keep.py check --page week/weeks/2030-W03.md --kept <file written by list>

A slot line is the founder's when the commit that last changed it was not made by the host (the host's commits begin
"host:"; a pull request he merged does not). `list` prints each such slot and its film, and with --out writes them to a
file. `check` is run after a job rewrote the page: it reads the saved list and fails (exit 1, "BROKEN") if any kept slot
no longer holds the same film. Jobs never move a founder slot by themselves; a swap rule's bump needs his words
(`week/SWAP.md`). It only reads.
"""
import argparse
import re
import subprocess
import sys

ROW = re.compile(r"^\| (\d{4}-\d\d-\d\d \d\d:\d\d) \| ([A-Z]\w+)")


def founder_slots(page, root="."):
    out = subprocess.run(["git", "-C", root, "blame", "--line-porcelain", "--", page], capture_output=True, text=True,
                         encoding="utf-8").stdout.splitlines()
    kept, summary = {}, ""
    for line in out:
        if line.startswith("summary "):
            summary = line[8:]
        elif line.startswith("\t"):
            m = ROW.match(line[1:])
            if m and not summary.startswith("host:") and summary != "Not Committed Yet":
                kept[m.group(1)] = m.group(2)
    return kept


def page_slots(page, root="."):
    import os
    return {m.group(1): m.group(2) for m in (ROW.match(l) for l in open(os.path.join(root, page), encoding="utf-8").read().splitlines()) if m}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["list", "check"])
    ap.add_argument("--root", default=".")
    ap.add_argument("--page", required=True)
    ap.add_argument("--out")
    ap.add_argument("--kept")
    a = ap.parse_args(argv)
    if a.cmd == "list":
        kept = founder_slots(a.page, a.root)
        for s, f in sorted(kept.items()):
            print(f"founder's slot: {s} {f}")
        if not kept:
            print("no founder slots on this page")
        if a.out:
            open(a.out, "w", encoding="utf-8").write("\n".join(f"{s} {f}" for s, f in sorted(kept.items())) + "\n")
        return 0
    now = page_slots(a.page, a.root)
    bad = 0
    for line in open(a.kept, encoding="utf-8").read().split("\n"):
        if line.strip():
            s, f = line[:16], line[17:].strip()
            if now.get(s) != f:
                bad += 1
                print(f"BROKEN: {s} was the founder's {f}, now {now.get(s)}")
    print("founder slots kept" if not bad else f"{bad} founder slot(s) moved: put them back")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
