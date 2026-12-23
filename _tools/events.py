"""Event files (agent/SYNC.md section 4): write them, read them, fingerprint a reel, and work out what they add up to.

Used by desk.py (the founder's answers), ledger.py apply-events (the host applies them) and alarms.py.

A reel's three files, as making leaves them (reels/MAKING.md steps 10 and 11):
  the upload file  studio/shelf/<film>/upload.<ext>   (or studio/making/<film>/ before it moves)
  the cover        studio/shelf/<film>/cover.<ext>
  the caption      reels/scripts/<film>/caption.txt  (kept after the video files go)
A fingerprint is "sha256:" and the SHA-256 of the file's exact bytes.

What the events add up to (state()):
  - in a git folder, a founder answer (any of FOUNDER_TYPES) counts only if its file came in by the computer's commit
    (provenance(); review 11, R11-01): the commit that last changed the file on the branch's first-parent line carries
    the computer's exact mark (or is a merge the computer made, which brings in its side's files). One added by a host
    commit, or by GitHub's merge of a pull request (a held/ branch), counts for nothing and is reported. A file not yet
    committed counts only on the computer (its own answer, just written). Outside git (a test sandbox) this cannot be
    checked: the state says so (st["provenance"]) and counts by origin alone, as before;
  - a founder answer counts only by its origin (founder_origin(); founder, 23 Dec 2026):
    `by` "desk.py" (typed at the desk) or "chat" (his own message in his Claude chat, recorded by _tools/answer.py)
    only from machine "computer"; `by` "whatsapp" only from machine "host" and only once the WhatsApp gateway exists
    (WHATSAPP_GATEWAY). Any other is ignored and reported: a founder answer written on the host by its AI never counts
    (job_guard.py also refuses the commit of a host job that adds one; review 8, R8-01);
  - a yes counts only if its three fingerprints match the film's latest `made` event; a later no, change or void
    cancels it; a later `made` with other fingerprints (a re-cut) makes it stale, and the host voids it;
  - two yeses for the same cut count once (the first);
  - an event for a film not known yet (no ledger row and no `made` event) is held, and applied once it is known;
  - a `draft_yes` (DRAFT <film> at the desk) is kept in its own list: it lets posting move that old booked reel to
    Business Suite's Drafts, only when the reel that replaces it is scheduled in the same run (week/SWAP.md).
"""
import datetime as dt
import glob
import sys
import hashlib
import json
import os
import random
import re
import string

# Where a founder answer may come from, and the machine each origin writes on (founder, 23 Dec 2026: "A yes over here or
# on WhatsApp should be enough"). WhatsApp counts only once a gateway for his own number exists on the host: until then
# nothing on the host can tell his message from a page its AI read, so a "whatsapp" answer counts as nothing (R8-01).
WHATSAPP_GATEWAY = False
ORIGINS = {"desk.py": "computer", "chat": "computer", "whatsapp": "host"}
ANSWER_BY = {b for b in ORIGINS if b != "whatsapp" or WHATSAPP_GATEWAY}
FOUNDER_TYPES = {"yes", "no", "change", "away", "founder_note", "rule_yes", "list_yes", "look_pick", "draft_yes"}
FILM_TYPES = {"made", "yes", "no", "change", "void", "scheduled", "unscheduled", "deleted", "failed", "founder_note"}
NOT_FILMS = {"cleanup", "away", "look", ""}
# the computer's note that the old reel folder changed (_tools/old_folder.py); Claude's note on the computer that a
# host commit the morning rule audit would name was already handled (audit_ack, review 9 R9-09: rule_pages.py --audit)
OTHER_TYPES = {"old_folder", "audit_ack"}
# The only names write() gives an event file (review 10, R10-01): ASCII only, so git never quotes one and every hook
# that lists changed paths sees it. A file in data/events/ named any other way is never read as an event.
NAME_RE = re.compile(r"^\d{4}-\d\d-\d\dT\d{6}_(computer|host)_[a-z_]+_[A-Za-z0-9]+_[A-Z0-9]{4}\.json", re.ASCII)


def founder_origin(e):
    """None if this event may carry a founder answer (its `by` and `machine` agree with ORIGINS), else why not."""
    by, machine = e.get("by"), e.get("machine")
    if by == "whatsapp" and not WHATSAPP_GATEWAY:
        return "a WhatsApp answer, but no WhatsApp gateway exists yet: it counts as nothing until one does"
    if by not in ANSWER_BY:
        return f"a founder answer not from the desk or his chat (by {by!r})"
    if machine != ORIGINS[by]:
        return (f"a founder answer by {by!r} written on the {machine!r} machine; {by!r} answers are written only on the "
                f"{ORIGINS[by]}, so this one (perhaps by the host's AI) is ignored")
    return None


def audit_acks(root):
    """{full commit id: (event, why)} from every `audit_ack` event written on the computer (review 9, R9-09). One
    written on the host never counts: the morning audit exists to catch the host, so the host cannot excuse itself
    (rule_pages.py also checks that the commit adding the event file carries the computer's mark, review 10)."""
    out = {}
    for e in read_all(root)[0]:
        if e.get("type") != "audit_ack" or e.get("machine") != "computer":
            continue
        d = e.get("detail") if isinstance(e.get("detail"), dict) else {}
        for c in d.get("commits") or []:
            if isinstance(c, str) and len(c) >= 7:
                out[c.lower()] = (e, d.get("why", ""))
    return out


def fingerprint(path):
    if not path or not os.path.isfile(path):
        return None
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return "sha256:" + h.hexdigest()


def reel_files(root, film):
    """The upload file, caption and cover of a reel (paths; None where missing)."""
    out = {"cut": None, "caption": None, "cover": None}
    for part in ("shelf", "making"):
        d = os.path.join(root, "studio", part, film)
        if not os.path.isdir(d):
            continue
        for fn in sorted(os.listdir(d)):
            stem = fn.rsplit(".", 1)[0].lower()
            if stem == "upload" and not out["cut"]:
                out["cut"] = os.path.join(d, fn)
            elif stem == "cover" and not out["cover"]:
                out["cover"] = os.path.join(d, fn)
    cap = os.path.join(root, "reels", "scripts", film, "caption.txt")
    out["caption"] = cap if os.path.isfile(cap) else None
    return out


def reel_fps(root, film):
    """The three fingerprints, or None if any file is missing."""
    f = reel_files(root, film)
    fps = {"cut_fp": fingerprint(f["cut"]), "caption_fp": fingerprint(f["caption"]), "cover_fp": fingerprint(f["cover"])}
    return fps if all(fps.values()) else None


def same_cut(a, b):
    return bool(a and b) and all(a.get(k) and a.get(k) == b.get(k) for k in ("cut_fp", "caption_fp", "cover_fp"))


def folder(root):
    return os.path.join(root, "data", "events")


def write(root, at, machine, kind, film, by, **fields):
    """Write one event file (never edited afterwards) and return its name."""
    os.makedirs(folder(root), exist_ok=True)
    while True:
        tail = "".join(random.choices(string.ascii_uppercase, k=4))
        name = f"{at:%Y-%m-%dT%H%M%S}_{machine}_{kind}_{film or 'none'}_{tail}.json"
        if not NAME_RE.fullmatch(name):
            raise ValueError(f"{name}: not an event file name (machine, type or film outside NAME_RE)")
        if not os.path.exists(os.path.join(folder(root), name)):
            break
    body = {"id": name, "type": kind, "film": film, "at": at.strftime("%Y-%m-%d %H:%M"), "machine": machine, "by": by}
    body.update(fields)
    with open(os.path.join(folder(root), name), "w", encoding="utf-8") as f:
        json.dump(body, f, indent=1, ensure_ascii=False)
    return name


def read_all(root):
    """Every event, oldest first (by `at`, then id). A file that does not parse is returned as broken, and so is one
    whose name is not one write() gives (NAME_RE; review 10, R10-01: a forged name with a non-ASCII letter slipped past
    the hooks): it is reported and never read."""
    good, broken = [], []
    for p in glob.glob(os.path.join(folder(root), "*.json")):
        name = os.path.basename(p)
        if name == "STATE.json":
            continue
        if not NAME_RE.fullmatch(name):
            broken.append(name + " (not an event file name: never read)")
            continue
        try:
            e = json.load(open(p, encoding="utf-8"))
            e["id"] = name  # the name is the ID, whatever the file says
            dt.datetime.strptime(e["at"], "%Y-%m-%d %H:%M")
            good.append(e)
        except (OSError, ValueError, KeyError, TypeError):
            broken.append(name)
    good.sort(key=lambda e: (e["at"], e["id"]))
    return good, sorted(broken)


def _git(root, *a):
    import subprocess
    try:
        return subprocess.run(["git", "-c", "core.quotePath=false", *a], cwd=root, capture_output=True, text=True,
                              encoding="utf-8", errors="replace")
    except OSError:
        return None


def is_git_root(root):
    r = _git(root, "rev-parse", "--show-toplevel")
    if not r or r.returncode != 0:
        return False
    return os.path.normcase(os.path.realpath(r.stdout.strip())) == os.path.normcase(os.path.realpath(root))


def event_origins(root, ref="HEAD", me=None):
    """{event file name: (the commit that last added or changed it on ref's first-parent line, does that commit count as
    the computer's)} (review 11, R11-01). A merge is read against its first parent, so a file a merge brings in is the
    merge's: it counts only if the computer made the merge. None if root is not the top of a git folder."""
    if not is_git_root(root):
        return None
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import mark as M
    if me is None:
        me = _git(root, "config", "user.name").stdout.strip() if _git(root, "config", "pkb.machine").stdout.strip() == "host" else ""
    if _git(root, "rev-parse", "--verify", "--quiet", ref + "^{commit}").returncode != 0:
        return {}
    ok = {sha: M.commit_is_computer(when, who, subj, body, me) for sha, _, when, who, subj, body in M.first_parent(root, ref)}
    out = _git(root, "log", "--first-parent", "--diff-merges=first-parent", "--full-history", "--no-renames",
               "--name-status", "--reverse", "--format=@%H", ref, "--", "data/events/").stdout
    last, cur = {}, None
    for line in out.splitlines():
        if line.startswith("@"):
            cur = line[1:].strip()
            continue
        parts = line.split("\t")
        if len(parts) < 2 or not cur:
            continue
        name = parts[-1].strip().rsplit("/", 1)[-1]
        if parts[0].startswith("D"):
            last.pop(name, None)
        else:
            last[name] = (cur, ok.get(cur, False))
    return last


def provenance(root, ref="HEAD", me=None):
    """The set of event file names that came into ref by a commit counting as the computer's (event_origins), or None
    outside git (R11-01)."""
    o = event_origins(root, ref, me)
    return None if o is None else {n for n, (_, good) in o.items() if good}


def state(root, known_films=()):
    """Replay every event, oldest first, into the state the host works from. Pure: the same files give the same state."""
    events, broken = read_all(root)
    known = set(known_films) | {e["film"] for e in events if e["type"] == "made" and e.get("film")}
    st = {"films": {}, "ignored": [], "held": [], "broken": broken, "away": [], "failed": [], "rule_yes": [],
          "rule_no": [], "look_pick": [], "list_yes": [], "list_no": [], "listed": [], "stale_yes": [], "last_computer_at": None, "events": events,
          "draft_yes": [], "provenance": "checked"}
    orig = event_origins(root)
    if orig is None:
        st["provenance"] = ("not checked: this folder is not a git folder, so founder answers count by their origin alone "
                            "(events.provenance needs git; review 11, R11-01)")
        dirty, on_computer = set(), False
    else:
        r = _git(root, "status", "--porcelain", "-z", "-uall", "--no-renames", "--", "data/events/")
        dirty = {x[3:].rsplit("/", 1)[-1] for x in (r.stdout if r else "").split("\0") if len(x) > 3}
        on_computer = _git(root, "config", "pkb.machine").stdout.strip() == "computer"

    pending = {}

    def film(f):
        return st["films"].setdefault(f, {"made": None, "yes": None, "status_event": None, "deleted": None,
                                         "notes": [], "voided": set(), "last_failed": None, "last_good": None})
    for e in events:
        kind, f, by = e.get("type"), e.get("film") or "", e.get("by")
        if e.get("machine") == "computer":
            st["last_computer_at"] = e["at"]
        why = founder_origin(e) if kind in FOUNDER_TYPES else None
        if not why and kind in FOUNDER_TYPES and orig is not None:
            o = orig.get(e["id"])
            if e["id"] in dirty and on_computer:
                pass  # the computer's own answer, written and not yet committed (desk.py and answer.py commit at once)
            elif e["id"] in dirty:
                why = "a founder answer not committed (or changed since) in this folder, which is not the computer: counts for nothing"
            elif not o or not o[1]:
                why = (f"a founder answer that came in by {o[0][:8] if o else 'no commit'}, not by the computer's commit on this "
                       f"branch's first-parent line (a host commit, or a merge GitHub or the host made): counts for nothing (R11-01)")
        if why:
            st["ignored"].append((e["id"], why))
            continue
        if kind == "away":
            st["away"].append(e)
            continue
        if kind in OTHER_TYPES:
            continue
        if kind in ("rule_yes",):
            st["rule_yes"].append(e)
            continue
        if kind == "list_yes":
            st["list_yes"].append(e)
            continue
        if kind == "look_pick":  # the founder's eye picks a swatch to go forward (visuals/CONTEXT.md)
            st["look_pick"].append(e)
            continue
        if kind == "draft_yes":  # DRAFT <film> at the desk: an old booked reel may go to Drafts when its replacement is scheduled
            st["draft_yes"].append(e)
            continue
        if kind == "listed" and f == "cleanup":  # the computer's cleanup list of the day, so the host can ping it
            st["listed"].append(e)
            continue
        if kind == "no" and f.upper().startswith("PR"):
            st["rule_no"].append(e)
            continue
        if kind == "no" and f == "cleanup":
            st["list_no"].append(e)
            continue
        if kind not in FILM_TYPES:
            st["ignored"].append((e["id"], f"unknown type {kind!r}"))
            continue
        if kind == "failed":
            st["failed"].append(e)  # a failure is reported whether or not the host knows the film yet
            if f in known:
                film(f)["last_failed"] = e
            continue
        r = film(f) if f in known else None
        if f not in known or (kind == "yes" and not r["made"]):
            st["held"].append(e["id"])  # its film (or its cut) is not known yet: kept, and tried again when it is
            pending.setdefault(f, []).append(e)
            continue
        if kind == "made":
            if r["status_event"] and r["status_event"]["type"] == "no":
                r["status_event"] = None  # a re-made reel waits at the desk again
            if r["yes"] and not same_cut(r["yes"], e):
                st["stale_yes"].append(r["yes"]["id"])  # a re-cut after the yes (R40)
                r["yes"] = None
            r["made"] = e
            for y in pending.pop(f, []):  # a yes held for this cut now counts (R91)
                if y["type"] == "yes" and same_cut(y, e) and not r["yes"]:
                    r["yes"] = y
                    st["held"].remove(y["id"])
        elif kind == "yes":
            if not same_cut(e, r["made"]):
                st["ignored"].append((e["id"], "its fingerprints do not match the latest cut"))
            elif not (r["yes"] and same_cut(r["yes"], e)):
                r["yes"] = e  # two yeses for the same cut count once: the first stays
        elif kind in ("no", "change", "void"):
            if kind == "void":
                r["voided"].add((e.get("detail") or {}).get("voids", ""))
            r["yes"] = None
            if kind == "no":
                r["status_event"] = e
        elif kind in ("scheduled", "unscheduled"):
            r["status_event"] = e
            r["last_good"] = e
        elif kind == "deleted":
            if not (isinstance(e.get("detail"), dict) and e["detail"].get("leftover")):
                r["deleted"] = e  # a leftover's deletion (working copies, the reel still on the shelf) is not the reel's
            r["last_good"] = e
        elif kind == "founder_note":
            # the note is the detail; `words` is the line he typed ("NOTE T015 ..."), kept as the record (review 12, ag1 R02)
            d = e.get("detail")
            r["notes"].append(d if isinstance(d, str) and d else e.get("words") or "")
    st["stale_yes"] = [y for y in st["stale_yes"]
                       if not any(y in st["films"][f]["voided"] for f in st["films"])]
    return st


# ------------------------------------------------------------------ the old system's booked reels (data/old_booked.csv)
def old_booked(root):
    """The reels the old system booked in Business Suite before the switch (founder, 23 Dec 2026), oldest first:
    [{"film", "slot", "title", "verdict"}]. The verdict is the rating ("keep" or "archive"), not a yes."""
    p = os.path.join(root, "data", "old_booked.csv")
    if not os.path.exists(p):
        return []
    import csv
    out = []
    for r in csv.DictReader(open(p, encoding="utf-8")):
        v = (r.get("verdict") or "").lower()
        out.append({"film": r["film"], "slot": (r.get("slot_ist") or "")[:16], "title": r.get("title", ""),
                    "verdict": "archive" if "archive" in v else "keep" if "keep" in v else v})
    return sorted(out, key=lambda b: (b["slot"], b["film"]))


def drafted(events):
    """{film: event} for every old booked reel posting has moved to Drafts (an `unscheduled` event, detail to=drafts)."""
    out = {}
    for e in events:
        d = e.get("detail") if isinstance(e.get("detail"), dict) else {}
        if e.get("type") == "unscheduled" and d.get("to") == "drafts":
            out[e.get("film")] = e
    return out


def draft_yes(events):
    """{film: the founder's DRAFT event} (only desk.py's count)."""
    return {e["film"]: e for e in events if e.get("type") == "draft_yes" and not founder_origin(e)}


def main(argv=None):
    """python -I _tools/events.py audit-ack --commit <id> [--commit <id> ...] --why "..." [--root .] [--now "YYYY-MM-DD HH:MM"]
    Writes one `audit_ack` event naming each commit (its full id) and why it was already handled, so the morning
    rule audit lists it as acknowledged instead of raising an alarm. Only on the computer (`git config pkb.machine`)."""
    import argparse
    import subprocess
    ap = argparse.ArgumentParser(prog="events.py")
    ap.add_argument("cmd", choices=["audit-ack"])
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--commit", action="append", required=True)
    ap.add_argument("--why", required=True)
    ap.add_argument("--now")
    a = ap.parse_args(argv)
    git = lambda *x: subprocess.run(["git", "-C", a.root, *x], capture_output=True, text=True, encoding="utf-8")  # noqa: E731
    machine = git("config", "pkb.machine").stdout.strip()
    if machine != "computer":
        print(f"refused: an audit_ack is written only on the computer (this clone says pkb.machine {machine or 'unset'!r})")
        return 1
    if len(a.why.strip()) < 20:
        print("refused: say why each commit was already handled (--why, a sentence)")
        return 1
    full = []
    for c in a.commit:
        r = git("rev-parse", "--verify", "--quiet", c + "^{commit}")
        if r.returncode != 0:
            print(f"refused: {c} is not a commit in this clone")
            return 1
        full.append(r.stdout.strip())
    now = dt.datetime.strptime(a.now, "%Y-%m-%d %H:%M") if a.now else dt.datetime.now()
    name = write(a.root, now, "computer", "audit_ack", "", "claude", detail={"commits": full, "why": a.why.strip()})
    print("written", name, "for", ", ".join(c[:8] for c in full))
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
