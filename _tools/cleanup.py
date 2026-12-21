"""Delete released reels' video files from studio/, list first.

Usage:
  python -I _tools/cleanup.py list   [--root <folder>]             what would be deleted, and why
  python -I _tools/cleanup.py delete --yes-from-founder [--root ...] delete exactly the listed folders

What is listed (agent/local/cleanup.md):
  - studio/making/<film>/ or studio/shelf/<film>/ of a reel confirmed live (status confirmed, confirmed_on set);
  - the folder of a trending reel dropped after its 48 hours (status dropped);
  - unused openings: studio/making/<film>/openings-unused/ of a confirmed reel (inside the same folder).
What is never listed:
  - anything outside studio/;
  - a reel whose four text files are not all in reels/scripts/<film>/;
  - a reel not yet confirmed live.
After a deletion, files_deleted_on is set in the ledger.
"""
import argparse
import datetime as dt
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledger as L  # noqa: E402


def plan(root):
    led = L.Ledger(root)
    studio = os.path.realpath(os.path.join(root, "studio"))
    todo, refused = [], []
    for r in led.rows:
        film = r["film"]
        folders = [os.path.join(studio, part, film) for part in ("making", "shelf")]
        folders = [f for f in folders if os.path.isdir(f)]
        if not folders:
            continue
        if r["status"] == "confirmed" and r["confirmed_on"]:
            why = f"confirmed live on {r['confirmed_on']}"
        elif r["status"] == "dropped":
            why = "dropped (trending reel past its 48 hours, or topic dropped)"
        else:
            refused.append((film, f"status is {r['status']!r}, not confirmed live"))
            continue
        missing = [fn for fn in L.TEXT_FILES if not os.path.isfile(os.path.join(root, "reels", "scripts", film, fn))]
        if missing:
            refused.append((film, "text files missing in reels/scripts: " + ", ".join(missing)))
            continue
        for f in folders:
            real = os.path.realpath(f)
            if not real.startswith(studio + os.sep):
                refused.append((film, f"{f} is outside studio/"))
                continue
            size = sum(os.path.getsize(os.path.join(d, x)) for d, _, xs in os.walk(real) for x in xs)
            todo.append((film, real, size, why))
    return led, todo, refused


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["list", "delete"])
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--yes-from-founder", action="store_true")
    ap.add_argument("--today", default=dt.date.today().isoformat())
    a = ap.parse_args()
    led, todo, refused = plan(a.root)
    for film, path, size, why in todo:
        print(f"DELETE {film}  {os.path.relpath(path, a.root)}  {size / 1e6:.1f} MB  ({why})")
    for film, why in refused:
        print(f"KEEP   {film}  ({why})")
    print(f"{len(todo)} folders to delete, {sum(s for *_, s, _ in todo) / 1e6:.1f} MB; {len(refused)} kept")
    if a.cmd == "delete":
        if not a.yes_from_founder:
            sys.exit("cleanup: refusing to delete without --yes-from-founder")
        for film, path, _, _ in todo:
            shutil.rmtree(path)
            r = led.get(film)
            r["files_deleted_on"] = a.today
        led.save()
        print("deleted")


if __name__ == "__main__":
    main()
