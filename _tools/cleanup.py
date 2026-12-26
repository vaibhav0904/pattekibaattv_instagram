"""Delete released reels' video files from studio/, list first.

Usage:
  python -I _tools/cleanup.py list   [--root <folder>]             what would be deleted, and why
  python -I _tools/cleanup.py delete [--root ...] [--now "YYYY-MM-DD HH:MM"]   delete exactly the listed folders
  python -I _tools/cleanup.py shelf  [--root <folder>]             the one-copy check (case U-O8, review 7 R7-30)

`shelf` only reads: each studio/shelf/<film>/ may hold `upload.mp4` and one cover (cover.png, the one the `made` event names, else cover.jpg, .jpeg or .webp; a second is extra),
nothing else (reels/MAKING.md step 11). Every other file is listed, a video file as EXTRA VIDEO, with its size. It also
looks everywhere else under studio/ (studio/work/, studio/making/, ...) for a file with the same bytes as a shelf
upload.mp4 (same size, then the same SHA-256), listed as COPY (review 8, R8-03). It exits 1 if any is found. Moving or deleting them is the making job's or the founder's step, never this check's.

The deletion runs only with the founder's yes from the desk (agent/local/cleanup.md, round 4 review): a
`list_yes` event in data/events/ written by desk.py whose `detail.list_fp` is this list's fingerprint, or a
standing yes (`detail` "standing", from `YES STANDING CLEANUP`) not voided since. No flag stands in for it.
His standing yes is either that event or the row of agent/STANDING.csv whose `covers` starts with "cleanup:" (founder,
26 Dec 2026: "Delete whichever is scheduled, only keep the links of the files"). A NO or a void on the cleanup given
after it stops it. It covers a live reel, and the working files of a reel scheduled on Instagram. It never covers a
leftover of a reel that is not scheduled (review 9, R9-07): that needs his yes to the dated list.
Each deleted reel gets a `deleted` event; the host fills files_deleted_on from it (agent/SYNC.md: this
computer job never writes the ledger).

What is listed (agent/local/cleanup.md):
  - studio/making/<film>/, studio/work/<film>/ or studio/shelf/<film>/ of a reel confirmed live (status confirmed,
    confirmed_on set);
  - the folder of a trending reel dropped after its 48 hours (status dropped);
  - unused openings: studio/making/<film>/openings-unused/ of a confirmed reel (inside the same folder);
  - leftovers of a finished reel already on the shelf (studio/shelf/<film>/upload.mp4 exists): its studio/work/<film>/
    (working copies: voice, plates, builds, full-size renders; reels/MAKING.md "studio/work/") and studio/making/<film>/.
    The shelf folder itself stays until the reel is live (review 8, R8-03: 2.4 GB in studio/work/ on 23 Dec 2026 was
    on no list). Their `deleted` event says `leftover`, so the host never takes it for the reel's own deletion. A reel
    counts as scheduled only while posting's `scheduled` event holds and its cut_fp is the shelf video's fingerprint;
    a booked reel whose shelf video is another cut is kept, and said so;
  - with a scheduled or live reel's files: its pictures in studio/comfy/output/ (names starting with "<film>_")
    and the render engine's copies of them (popup/public/madhubani/<film>/), only for a reel made here.
What is never listed:
  - anything outside studio/;
  - a reel whose four text files are not all in reels/scripts/<film>/;
  - the shelf video and cover of a reel not yet confirmed live, or live but with no link in the ledger yet.
"""
import argparse
import csv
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
import posting as P  # noqa: E402


def plan(root):
    led = L.Ledger(root)
    studio = os.path.realpath(os.path.join(root, "studio"))
    todo, refused = [], []
    events = E.read_all(root)[0]
    for r in led.rows:
        film = r["film"]
        folders = [os.path.join(studio, part, film) for part in ("making", "work", "shelf")]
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
        if r["status"] == "confirmed" and not (r.get("link") or "").strip():
            shelf = [f for f in folders if os.path.basename(os.path.dirname(f)) == "shelf"]
            if shelf:
                refused.append((film, "live, but its Instagram link is not in the ledger yet: the shelf copy stays"))
                folders = [f for f in folders if f not in shelf]
        for f in folders:
            real = os.path.realpath(f)
            if not real.startswith(studio + os.sep):
                refused.append((film, f"{f} is outside studio/"))
                continue
            size = sum(os.path.getsize(os.path.join(d, x)) for d, _, xs in os.walk(real) for x in xs)
            todo.append((film, real, size, why))
    # leftovers of a finished reel waiting on the shelf: its working copies are a second copy (O8, review 8 R8-03)
    done = {t[1] for t in todo}
    gone = {r["film"] for r in led.rows if r["status"] in ("confirmed", "dropped")}
    for part in ("work", "making"):
        base = os.path.join(studio, part)
        for film in sorted(os.listdir(base)) if os.path.isdir(base) else []:
            f = os.path.join(base, film)
            if not os.path.isdir(f) or film in gone or os.path.realpath(f) in done:
                continue
            if not os.path.isfile(os.path.join(studio, "shelf", film, "upload.mp4")):
                continue  # still being made, or not a reel (a dry run, a scene test): not listed
            missing = [fn for fn in L.TEXT_FILES if not os.path.isfile(os.path.join(root, "reels", "scripts", film, fn))]
            if missing:
                refused.append((film, f"studio/{part}/{film}: text files missing in reels/scripts: " + ", ".join(missing)))
                continue
            real = os.path.realpath(f)
            if not real.startswith(studio + os.sep):
                refused.append((film, f"{f} is outside studio/"))
                continue
            size = sum(os.path.getsize(os.path.join(d, x)) for d, _, xs in os.walk(real) for x in xs)
            sch = P.scheduled_now(events, film)
            if sch:
                if booked_cut(root, film, sch):
                    todo.append((film, real, size, f"{SCHEDULED} working files; its video and cover stay on the shelf until it is live"))
                else:
                    refused.append((film, f"studio/{part}/{film}: scheduled, but the shelf video is not the cut that was scheduled"))
                continue
            todo.append((film, real, size, f"leftover: working copies of a finished reel; {film} is on the shelf "
                                           f"(studio/shelf/{film}/upload.mp4), which stays until it is live"))
    return led, todo, refused


SCHEDULED = "scheduled on Instagram:"
ENGINE_PICTURES = ("studio", "engine", "production", "render", "popup", "public", "madhubani")


def booked_cut(root, film, sch):
    """Whether the shelf video is the very cut its `scheduled` event names."""
    return bool(sch.get("cut_fp")) and sch["cut_fp"] == E.fingerprint(os.path.join(root, "studio", "shelf", film, "upload.mp4"))


def pictures(root, led):
    """[(film, path, bytes)]: the pictures of reels that are live, or scheduled with the shelf video's cut: those ComfyUI
    made, and the render engine's copies. Only reels made here (a `made` event): the engine still uses some old ones."""
    base = os.path.join(root, "studio", "comfy", "output")
    films = {r["film"] for r in led.rows if r["status"] == "confirmed" and r["confirmed_on"]}
    events = E.read_all(root)[0]
    shelf = os.path.join(root, "studio", "shelf")
    for film in os.listdir(shelf) if os.path.isdir(shelf) else []:
        sch = P.scheduled_now(events, film)
        if sch and os.path.isfile(os.path.join(shelf, film, "upload.mp4")) and booked_cut(root, film, sch):
            films.add(film)
    films &= {e.get("film") for e in events if e["type"] == "made"}
    out = []
    for film in sorted(films):
        for d, _, xs in os.walk(os.path.join(root, *ENGINE_PICTURES, film)):
            out += [(film, os.path.join(d, x), os.path.getsize(os.path.join(d, x))) for x in sorted(xs)]
    for d, _, xs in os.walk(base):
        for x in sorted(xs):
            film = x.split("_", 1)[0]
            if "_" in x and film in films and not os.path.islink(os.path.join(d, x)):
                out.append((film, os.path.join(d, x), os.path.getsize(os.path.join(d, x))))
    return out


def standing_row(root):
    """His standing yes to the cleanup in agent/STANDING.csv, or None."""
    try:
        with open(os.path.join(root, "agent", "STANDING.csv"), encoding="utf-8", newline="") as f:
            return next((r for r in csv.DictReader(f) if r["status"] == "on" and r["covers"].startswith("cleanup:")), None)
    except OSError:
        return None


def list_fp(root, todo):
    lines = sorted(f"{film} {os.path.relpath(path, root).replace(os.sep, '/')}" for film, path, _, _ in todo)
    return "sha256:" + hashlib.sha256("\n".join(lines).encode()).hexdigest()


def desk_yes(root, fp):
    """The latest cleanup answer from the desk: a yes for exactly this list, or a standing yes not voided."""
    row = standing_row(root)
    yes = {"detail": "standing", "at": row["said_on"]} if row else None
    for p in sorted(glob.glob(os.path.join(root, "data", "events", "*.json"))):
        try:
            e = json.load(open(p, encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if E.founder_origin(e) or e.get("film") != "cleanup":
            continue
        if e.get("type") == "list_yes" and (e.get("detail") == "standing" or (e.get("detail") or {}) == {"list_fp": fp}
                                             or (isinstance(e.get("detail"), dict) and e["detail"].get("list_fp") == fp)):
            yes = e
        elif e.get("type") in ("void", "no") and not (row and (e.get("at") or "")[:10] < row["said_on"]):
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
        if E.founder_origin(e) or e.get("film") != "cleanup":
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


VIDEO = (".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v")


def shelf_extras(root):
    """Files on the shelf other than each film's upload.mp4 and cover: (film, path, bytes, is_video)."""
    shelf = os.path.join(root, "studio", "shelf")
    out = []
    for film in sorted(os.listdir(shelf)) if os.path.isdir(shelf) else []:
        base = os.path.join(shelf, film)
        if not os.path.isdir(base):
            continue
        covers = [c for c in ("cover.png", "cover.jpg", "cover.jpeg", "cover.webp") if os.path.isfile(os.path.join(base, c))]
        keep = {"upload.mp4"} | set(covers[:1])  # one cover: a second one is a second copy
        for d, _, xs in os.walk(base):
            for x in sorted(xs):
                full = os.path.join(d, x)
                r = os.path.relpath(full, base).replace(os.sep, "/")
                if r in keep:
                    continue
                out.append((film, os.path.relpath(full, root).replace(os.sep, "/"), os.path.getsize(full), x.lower().endswith(VIDEO)))
    return out


def shelf_copies(root):
    """Files elsewhere under studio/ with the same bytes as a shelf upload.mp4: (film, path, bytes)."""
    shelf = os.path.join(root, "studio", "shelf")
    ups = {}
    for film in sorted(os.listdir(shelf)) if os.path.isdir(shelf) else []:
        u = os.path.join(shelf, film, "upload.mp4")
        if os.path.isfile(u):
            ups.setdefault(os.path.getsize(u), []).append((film, E.fingerprint(u)))
    out = []
    for d, dirs, xs in os.walk(os.path.join(root, "studio")):
        if os.path.realpath(d).startswith(os.path.realpath(shelf)):
            dirs[:] = []
            continue
        for x in sorted(xs):
            full = os.path.join(d, x)
            try:
                size = os.path.getsize(full)
            except OSError:
                continue
            if size in ups:
                fp = E.fingerprint(full)
                for film, ufp in ups[size]:
                    if fp == ufp:
                        out.append((film, os.path.relpath(full, root).replace(os.sep, "/"), size))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["list", "delete", "shelf"])
    ap.add_argument("--record", action="store_true",
                    help="with list: write a `listed` event for a list waiting for a yes, so the host's ping names it")
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--now", default=os.environ.get("HARNESS_NOW") or dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30))).replace(tzinfo=None).strftime("%Y-%m-%d %H:%M"))
    a = ap.parse_args()
    if a.cmd == "shelf":
        extras = shelf_extras(a.root)
        for film, path, size, video in extras:
            print(f"{'EXTRA VIDEO' if video else 'EXTRA'} {film}  {path}  {size / 1e6:.1f} MB")
        copies = shelf_copies(a.root)
        for film, path, size in copies:
            print(f"COPY {film}  {path}  {size / 1e6:.1f} MB  (the same bytes as studio/shelf/{film}/upload.mp4)")
        nv = sum(1 for e in extras if e[3])
        print(f"shelf: {len(extras)} extra files ({nv} video, {sum(e[2] for e in extras) / 1e6:.1f} MB); {len(copies)} copies of a "
              f"shelf upload elsewhere in studio/; each film keeps only upload.mp4 and its cover (reels/MAKING.md step 11)")
        sys.exit(1 if extras or copies else 0)
    led, todo, refused = plan(a.root)
    for film, path, size, why in todo:
        print(f"DELETE {film}  {os.path.relpath(path, a.root)}  {size / 1e6:.1f} MB  ({why})")
    for film, why in refused:
        print(f"KEEP   {film}  ({why})")
    fp = list_fp(a.root, todo)
    pics = pictures(a.root, led)
    if pics:
        print(f"PICTURES  {len(pics)} pictures of scheduled or live reels (ComfyUI's and the engine's copies), {sum(n for *_, n in pics) / 1e6:.1f} MB")
    print(f"{len(todo)} folders to delete, {sum(s for *_, s, _ in todo) / 1e6:.1f} MB; {len(refused)} kept; list {fp}")
    if a.cmd == "list" and a.record and todo and not desk_yes(a.root, fp) and not listed_before(a.root, fp):
        write_event(a.root, a.now, "listed", "cleanup", {"list_fp": fp, "date": a.now[:10],
                                                          "folders": sorted(f"{f} {os.path.relpath(p, a.root).replace(os.sep, '/')}" for f, p, _, _ in todo)})
        print("listed: a `listed` event written, for the host's ping")
    if a.cmd == "delete":
        yes = desk_yes(a.root, fp)
        if pics and yes and yes.get("detail") == "standing":
            for _, path, _ in pics:
                os.remove(path)
            print(f"deleted {len(pics)} pictures")
        if not todo:
            print("nothing to delete" if not pics else "no folders to delete")
            return
        dated = approved_part(a.root, todo)
        if yes and yes.get("detail") != "standing":
            go = todo
        elif yes:  # the standing yes: never a leftover of a reel that is not scheduled (R9-07)
            go = [t for t in todo if not t[3].startswith("leftover")] + [t for t in dated if t[3].startswith("leftover")]
        else:
            go = dated
        if not go:
            sys.exit("cleanup: refusing to delete: no yes from the desk for this list"
                     + (" (the standing yes never covers a leftover of a reel not scheduled: it needs his yes to the dated list)" if yes else ""))
        for film, path, _, why in todo:
            if (film, path) not in {(f, p) for f, p, _, _ in go}:
                print(f"WAIT   {film}  (" + ("a leftover of a reel not scheduled: the standing yes never covers it; it needs his yes to "
                                             "today's dated list" if yes and why.startswith("leftover") else
                                             "not on the list he said yes to; it goes on today's list for a new yes") + ")")
        for film, path, _, why in go:
            shutil.rmtree(path)
            rel = os.path.relpath(path, a.root).replace(os.sep, "/")
            write_event(a.root, a.now, "deleted", film, {"folder": rel, **({"leftover": True} if why.startswith(("leftover", SCHEDULED)) else {})})
        print("deleted; one `deleted` event per reel written to data/events/")


if __name__ == "__main__":
    main()
