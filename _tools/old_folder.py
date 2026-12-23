"""Watch the old reel system's folder for changes (REQ-103j, REQ-84, case R71). It only READS the old folder.

The old folder is on the founder's computer, so the watching happens there; the host's nightly update reports it.

  python -I _tools/old_folder.py snapshot --folder <old folder> --out <snapshot.csv>
      write each file's path, change time and size (names only; no file is opened; `.env` files are left out)
  python -I _tools/old_folder.py check --folder <old folder or a list file> --snapshot <snapshot.csv> [--root R] [--now T]
      compare with the last snapshot; if anything was added, removed or changed, write one `old_folder` event
      (data/events/, pushed with the computer's next push) and replace the snapshot. No change, no event.
  python -I _tools/old_folder.py report --root R --since YYYY-MM-DD
      the changes the events hold since that date, one plain line each, for the nightly update

A list file is lines of `<path> <YYYY-MM-DD HH:MM>`, as in the made-up case files (tests/fixtures/variants/R71/).
"""
import argparse
import csv
import datetime as dt
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import events as E  # noqa: E402

SKIP_DIRS = {".git", "__pycache__", "node_modules"}


def listing(src):
    """{path: (change time 'YYYY-MM-DD HH:MM', size or '')} from a folder (read only) or a list file."""
    out = {}
    if os.path.isdir(src):
        for root, dirs, files in os.walk(src):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            for fn in files:
                if fn == ".env" or fn.startswith(".env.") or fn.endswith(".env"):
                    continue
                p = os.path.join(root, fn)
                try:
                    st = os.stat(p)
                except OSError:
                    continue
                out[os.path.relpath(p, src).replace(os.sep, "/")] = (dt.datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M"), str(st.st_size))
    else:
        for line in open(src, encoding="utf-8"):
            line = line.strip()
            if line:
                path, _, when = line.rpartition(" ")
                path, _, d = path.rpartition(" ")
                out[path] = (f"{d} {when}", "")
    return out


def load(p):
    return {r["path"]: (r["changed"], r["size"]) for r in csv.DictReader(open(p, encoding="utf-8"))} if os.path.exists(p) else None


def save(p, lst):
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["path", "changed", "size"])
        for k in sorted(lst):
            w.writerow([k, *lst[k]])


def diff(before, after):
    ch = []
    for k in sorted(set(before) | set(after)):
        b, a = before.get(k), after.get(k)
        if b is None:
            ch.append({"path": k, "kind": "added", "before": "", "after": a[0]})
        elif a is None:
            ch.append({"path": k, "kind": "removed", "before": b[0], "after": ""})
        elif b[0] != a[0] or (b[1] and a[1] and b[1] != a[1]):
            ch.append({"path": k, "kind": "changed", "before": b[0], "after": a[0]})
    return ch


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["snapshot", "check", "report"])
    ap.add_argument("--folder")
    ap.add_argument("--out")
    ap.add_argument("--snapshot")
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--now")
    ap.add_argument("--since")
    a = ap.parse_args()
    now = dt.datetime.strptime(a.now, "%Y-%m-%d %H:%M") if a.now else dt.datetime.now().replace(second=0, microsecond=0)
    if a.cmd == "snapshot":
        save(a.out, listing(a.folder))
        print("snapshot written")
    elif a.cmd == "check":
        now_list, last = listing(a.folder), load(a.snapshot)
        if last is None:
            save(a.snapshot, now_list)
            print("first snapshot taken; nothing to compare")
            return 0
        ch = diff(last, now_list)
        if ch:
            E.write(a.root, now, "computer", "old_folder", "", "old_folder.py", detail={"count": len(ch), "changes": ch[:20]})
            save(a.snapshot, now_list)
        print(f"old folder: {len(ch)} change(s)" if ch else "old folder: unchanged")
    else:
        for e in E.read_all(a.root)[0]:
            if e["type"] == "old_folder" and e["at"][:10] >= a.since:
                d = e["detail"]
                for c in d["changes"]:
                    when = c["after"] or c["before"]
                    print(f"{c['path']}: {c['kind']}, {'now ' if c['after'] else 'it was last changed '}{when} (seen {e['at']})")
                if d["count"] > len(d["changes"]):
                    print(f"... and {d['count'] - len(d['changes'])} more")
        print("end")
    return 0


if __name__ == "__main__":
    sys.exit(main())
