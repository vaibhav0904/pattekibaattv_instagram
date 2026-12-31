"""Keep this folder under 3 GB (founder, 26 Dec 2026).

  python -I _tools/space.py size                 the folder's size, and its largest parts
  python -I _tools/space.py check                before a render: exits 1 above 2.5 GB
  python -I _tools/space.py check --new <film>   before a new reel: exits 1 when the folder has no room for one more
                                                 (above 2.3 GB: a reel in the making takes up to 0.7 GB), or when two
                                                 other reels are already being made

It only reads. What may be deleted, and when, is _tools/cleanup.py and agent/local/cleanup.md.
A reel is "being made" while studio/making/ or studio/work/ holds a folder with a reel's name (S217, S035d) and
studio/shelf/<film>/upload.mp4 does not exist.
"""
import argparse
import os
import re
import sys

LIMIT, RENDER, NEW, MOST = 3.0, 2.5, 2.3, 2  # GB, GB, GB, reels
REEL = re.compile(r"[A-Z]\d{3,}[a-z]?")


def size(path):
    """Bytes under a folder; links and junctions are not followed."""
    total, stack = 0, [path]
    while stack:
        try:
            with os.scandir(stack.pop()) as it:
                for e in it:
                    try:
                        if e.is_symlink() or getattr(e, "is_junction", lambda: False)():
                            continue
                        if e.is_dir(follow_symlinks=False):
                            stack.append(e.path)
                        else:
                            total += e.stat(follow_symlinks=False).st_size
                    except OSError:  # a file that went while the folder was read
                        continue
        except OSError:
            continue
    return total


def in_making(root):
    out = set()
    for part in ("making", "work"):
        base = os.path.join(root, "studio", part)
        for film in os.listdir(base) if os.path.isdir(base) else []:
            if REEL.fullmatch(film) and os.path.isdir(os.path.join(base, film)) \
                    and not os.path.isfile(os.path.join(root, "studio", "shelf", film, "upload.mp4")):
                out.add(film)
    return sorted(out)


def problem(root, new=None):
    """Why no render (or, with new, no new reel) may start; None when it may. new: the film, or "" when not named yet."""
    gb = size(root) / 1e9
    limit = RENDER if new is None else NEW
    if new is not None:
        others = [f for f in in_making(root) if f != new]
        if len(others) >= MOST:
            return f"{len(others)} reels are already being made ({', '.join(others)}); at most {MOST} at once"
        if new in in_making(root):  # already started: only the render line holds
            limit = RENDER
    if gb > limit:
        return (f"the folder is {gb:.2f} GB, above {limit} GB (it must stay under {LIMIT:g} GB); "
                f"clean up first (agent/local/cleanup.md)")
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["size", "check"])
    ap.add_argument("--new", metavar="FILM")
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    a = ap.parse_args()
    if a.cmd == "check":
        why = problem(a.root, a.new)
        if why:
            sys.exit("STOPPED: " + why)
    else:
        parts = []
        for top in os.listdir(a.root):
            p = os.path.join(a.root, top)
            if top == "studio":
                parts += [(size(os.path.join(p, x)), "studio/" + x) for x in os.listdir(p) if os.path.isdir(os.path.join(p, x))]
            elif os.path.isdir(p):
                parts.append((size(p), top))
        for n, name in sorted(parts, reverse=True)[:9]:
            print(f"{n / 1e6:9.1f} MB  {name}")
    print(f"this folder: {size(a.root) / 1e9:.2f} GB of {LIMIT:g}")


if __name__ == "__main__":
    main()
