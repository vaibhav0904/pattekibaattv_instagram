"""Delete released reels' video files from studio/, list first.

Usage:
  python -I _tools/cleanup.py list   [--root <folder>]             what would be deleted, and why
  python -I _tools/cleanup.py delete [--root ...] [--now "YYYY-MM-DD HH:MM"]   delete exactly the listed folders

The deletion runs only with the founder's yes from the desk (agent/local/cleanup.md, round 4 review): a
`list_yes` event in data/events/ written by desk.py whose `detail.list_fp` is this list's fingerprint, or a
standing yes (`detail` "standing", from `YES STANDING CLEANUP`) not voided since. No flag stands in for it.
Each deleted reel gets a `deleted` event; the host fills files_deleted_on from it (agent/SYNC.md: this
computer job never writes the ledger).

What is listed (agent/local/cleanup.md):
  - studio/making/<film>/ or studio/shelf/<film>/ of a reel confirmed live (status confirmed, confirmed_on set);
  - the folder of a trending reel dropped after its 48 hours (status dropped);
  - unused openings: studio/making/<film>/openings-unused/ of a confirmed reel (inside the same folder).
What is never listed:
  - anything outside studio/;
  - a reel whose four text files are not all in reels/scripts/<film>/;
  - a reel not yet confirmed live.
"""
import argparse
import datetime as dt
import glob
import hashlib
import json
import os
import random
import string
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import events as E  # noqa: E402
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


def list_fp(root, todo):
    lines = sorted(f"{film} {os.path.relpath(path, root).replace(os.sep, '/')}" for film, path, _, _ in todo)
    return "sha256:" + hashlib.sha256("\n".join(lines).encode()).hexdigest()


def desk_yes(root, fp):
    """The latest cleanup answer from the desk: a yes for exactly this list, or a standing yes not voided."""
    yes = None
    for p in sorted(glob.glob(os.path.join(root, "data", "events", "*.json"))):
        try:
            e = json.load(open(p, encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if e.get("by") not in E.ANSWER_BY or e.get("film") != "cleanup":
            continue
        if e.get("type") == "list_yes" and (e.get("detail") == "standing" or (e.get("detail") or {}) == {"list_fp": fp}
                                             or (isinstance(e.get("detail"), dict) and e["detail"].get("list_fp") == fp)):
            yes = e
        elif e.get("type") in ("void", "no"):
            yes = None
    return yes


def approved_part(root, todo):
    """A yes given after the computer's 18:00 stop (agent/local/cleanup.md): the list has grown by the next run, so
    the folders he said yes to that are still listed may go; the rest wait for a new yes. Uses the latest yes to a
    dated list (desk.py stores its folders), unless a later no or void cancelled it."""
    yes = None
    for p in sorted(glob.glob(os.path.join(root, "data", "events", "*.json"))):
        try:
            e = json.load(open(p, encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if e.get("by") not in E.ANSWER_BY or e.get("film") != "cleanup":
            continue
        if e.get("type") == "list_yes" and isinstance(e.get("detail"), dict) and e["detail"].get("folders"):
            yes = e
        elif e.get("type") in ("void", "no"):
            yes = None
    if not yes:
        return []
    ok = set(yes["detail"]["folders"])
    return [t for t in todo if f"{t[0]} {os.path.relpath(t[1], root).replace(os.sep, '/')}" in ok]


def listed_before(root, fp):
    for p in glob.glob(os.path.join(root, "data", "events", "*_listed_cleanup_*.json")):
        try:
            if (json.load(open(p, encoding="utf-8")).get("detail") or {}).get("list_fp") == fp:
                return True
        except (OSError, ValueError):
            pass
    return False


def write_event(root, now, kind, film, detail):
    t = dt.datetime.strptime(now, "%Y-%m-%d %H:%M")
    name = f"{t:%Y-%m-%dT%H%M%S}_computer_{kind}_{film}_{''.join(random.choices(string.ascii_uppercase, k=4))}.json"
    os.makedirs(os.path.join(root, "data", "events"), exist_ok=True)
    json.dump({"id": name, "type": kind, "film": film, "at": now, "machine": "computer", "by": "cleanup", "detail": detail},
              open(os.path.join(root, "data", "events", name), "w", encoding="utf-8"), indent=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["list", "delete"])
    ap.add_argument("--record", action="store_true",
                    help="with list: write a `listed` event for a list waiting for a yes, so the host's ping names it")
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--now", default=os.environ.get("HARNESS_NOW") or dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30))).replace(tzinfo=None).strftime("%Y-%m-%d %H:%M"))
    a = ap.parse_args()
    led, todo, refused = plan(a.root)
    for film, path, size, why in todo:
        print(f"DELETE {film}  {os.path.relpath(path, a.root)}  {size / 1e6:.1f} MB  ({why})")
    for film, why in refused:
        print(f"KEEP   {film}  ({why})")
    fp = list_fp(a.root, todo)
    print(f"{len(todo)} folders to delete, {sum(s for *_, s, _ in todo) / 1e6:.1f} MB; {len(refused)} kept; list {fp}")
    if a.cmd == "list" and a.record and todo and not desk_yes(a.root, fp) and not listed_before(a.root, fp):
        write_event(a.root, a.now, "listed", "cleanup", {"list_fp": fp, "date": a.now[:10],
                                                          "folders": sorted(f"{f} {os.path.relpath(p, a.root).replace(os.sep, '/')}" for f, p, _, _ in todo)})
        print("listed: a `listed` event written, for the host's ping")
    if a.cmd == "delete":
        if not todo:
            print("nothing to delete")
            return
        go = todo if desk_yes(a.root, fp) else approved_part(a.root, todo)
        if not go:
            sys.exit("cleanup: refusing to delete: no yes from the desk for this list")
        for film, path, _, _ in todo:
            if (film, path) not in {(f, p) for f, p, _, _ in go}:
                print(f"WAIT   {film}  (not on the list he said yes to; it goes on today's list for a new yes)")
        for film, path, _, _ in go:
            shutil.rmtree(path)
            write_event(a.root, a.now, "deleted", film, {"folder": os.path.relpath(path, a.root).replace(os.sep, "/")})
        print("deleted; one `deleted` event per reel written to data/events/")


if __name__ == "__main__":
    main()
