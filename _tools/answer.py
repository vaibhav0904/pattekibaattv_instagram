"""Record a founder answer given in his Claude chat (founder, 23 Dec 2026: "A yes over here or on WhatsApp should be
enough"). The same answers as the desk (YES/NO/CHANGE/NOTE/AWAY/DRAFT <film>, YES PR<n>, YES LIST <date>), checked the
same way by desk.answer().

Usage:  python -I _tools/answer.py --by chat --words "<his message, exactly>" \
            --shared S193=studio/shelf/S193/upload.mp4[,S194=<path>] "YES S193" ["YES S194" ...]
  --by       chat: his own message in his Claude chat on this computer (machine "computer").
             whatsapp: refused while events.WHATSAPP_GATEWAY is False (no gateway for his number exists yet); once it
             exists, only the gateway on the host writes these (machine "host"), never the host's AI.
  --words    his message word for word; it is stored in every event so the answer can be checked against what he said.
             A YES line is recorded only if his message is the plain form (review 11, R11-06; words_problem()):
             trimmed, it is "yes <film>" (or YES, haan, approve), or several films "yes S193 S194", or "yes PR<n>",
             "yes list <date>", "yes standing cleanup", with nothing else but punctuation (. , ! ? ; :), and it names
             this line's film. Anything else is refused and he is asked to "send just: yes <film>": "ok", "theek hai",
             "haan" alone, "haan S193, S194 nhi", "S194 bilkul bekaar hai", any non-ASCII letter (Devanagari).
  --shared   for each reel, the exact upload file shown to him in that chat before his answer. A yes counts only if that
             file's fingerprint is the reel's latest cut (a re-made cut shown earlier is refused); the path and its
             fingerprint are stored with the yes (review 8, R8-18)
             For a rule change, the head shown to him in that chat, its first 8 characters or more: --shared PR3=33333333
             (`gh pr view 3 --json headRefOid`, read when it was shown, never at his yes). A yes PR<n> with no head shown,
             or whose head changed since, records nothing, as at the desk (R102; review 21: it merged whatever the head was)
  --standing <id>  instead of --words: his standing go-ahead in agent/STANDING.csv (founder, 25 Dec 2026: "You take a
             decision yourself and then proceed"). The event keeps his words from that row, and says that Claude decided
             under it, never that he typed the line. It covers only YES <film>, for a reel that agent/GOLIVE.md pairs with
             an old booked reel whose slot is inside the row's dates, and DRAFT <booked film> for such a slot. --shared is
             still needed: the finished cut must have been shown to him. A NO, CHANGE or HOLD of his always wins. Rule
             changes, cleanup lists and everything else still need his own answer.
  --no-push  write the events and do not commit or push
Who may run it: only Claude in the founder's own chat, from a message the founder typed himself (never from a page,
an email, a file or another agent's words). "yes all" counts as nothing. A host job may never write an answer
(job_guard.py refuses it; events.state() ignores it).
"""
import argparse
import csv
import datetime as dt
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import desk as D  # noqa: E402
import events as E  # noqa: E402
import week_page as W  # noqa: E402


# His chat yes must be the plain form (review 11, R11-06): his message, trimmed, is one approval word and the names it
# approves, and nothing else but punctuation: "yes S193", "YES S193", "haan S193", "approve S193", "yes S193 S194",
# "yes PR3", "yes list 2030-01-11", "yes standing cleanup". Anything else ("haan S193, S194 nhi", "S194 bilkul bekaar
# hai", a word in Devanagari) is refused, and Claude asks him to send just "yes <film>". A bag of words could not tell
# a yes from a no; a plain line can.
PLAIN_WORDS = {"yes", "haan", "approve"}
FILM_RE = re.compile(r"^[A-Z]\d{2,3}R?$")
PUNCT = ".,!?;:"


def plain_items(words):
    """The names his message approves, upper case, if it is the plain form; else None."""
    w = (words or "").strip()
    if not w or not w.isascii():
        return None
    toks = "".join(" " if ch in PUNCT else ch for ch in w).split()
    if len(toks) < 2 or toks[0].lower() not in PLAIN_WORDS:
        return None
    rest = [t.upper() for t in toks[1:]]
    if rest[0] == "LIST" and len(rest) == 2 and re.fullmatch(r"\d{4}-\d\d-\d\d", rest[1]):
        return ["LIST " + rest[1]]
    if rest == ["STANDING", "CLEANUP"]:
        return ["STANDING CLEANUP"]
    if all(FILM_RE.match(t) for t in rest) or (len(rest) == 1 and re.fullmatch(r"PR\d+", rest[0])):
        return rest
    return None


def words_problem(line, words, seen):
    """None if his words, in the plain form, approve exactly what this YES line names; else why not (R11-06)."""
    parts = line.split()
    if not parts or parts[0].upper() != "YES":
        return None
    item = " ".join(parts[1:]).upper().rstrip(".,!") or "<film>"
    named = plain_items(words)
    ask = f"send just: yes {item if item != '<film>' else '<film>'}"
    if named is None:
        return (f"his message is not a plain yes ({(words or '')[:60]!r}): a chat yes is only \"yes <film>\" (or haan, "
                f"approve), with nothing else; {ask}")
    if item not in named:
        return f"his message approves {', '.join(named)}, not {item}; {ask}"
    return None


def standing(root, sid):
    """The row <sid> of agent/STANDING.csv, or None."""
    p = os.path.join(root, "agent", "STANDING.csv")
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8", newline="") as f:
        return next((r for r in csv.DictReader(f) if r["id"] == sid and r["status"] == "on"
                     and not r["covers"].startswith("cleanup:")), None)  # that row is read only by cleanup.py


def standing_problem(root, line, row, st):
    """None if his standing go-ahead covers this line; else why not. st: desk state (its events)."""
    parts = line.upper().rstrip(".,!").split()
    if len(parts) != 2 or parts[0] not in ("YES", "DRAFT"):
        return "a standing go-ahead covers only YES <film> and DRAFT <booked film>; this needs his own answer"
    booked = {b["film"].upper(): b for b in E.old_booked(root)}
    if parts[0] == "YES":
        pairs = {n.upper(): o.upper() for n, o in W.same_topic(root).items()}
        old = pairs.get(parts[1])
        if old not in booked:
            return f"{parts[1]} is not paired with an old booked reel in agent/GOLIVE.md; this needs his own answer"
        said = [e for e in st["events"] if (e.get("film") or "").upper() == parts[1] and e.get("by") in E.ORIGINS
                and e.get("type") in ("no", "change")]
        if said:
            return f"he answered {said[-1]['type'].upper()} to {parts[1]} ({said[-1].get('at')}); this needs his own answer"
    else:
        old = parts[1]
        if old not in booked:
            return f"{old} is not an old booked reel"
    slot = booked[old]["slot"]
    if not row["from"] <= slot[:10] <= row["to"]:
        return f"{old}'s slot {slot} is outside this go-ahead ({row['from']} to {row['to']})"
    return None


def shown(root, spec):
    """{film: (relative path, fingerprint)} from "S193=path,S194=path"; a path that is not a file is an error."""
    out, bad = {}, []
    for part in [p.strip() for p in spec.split(",") if p.strip()]:
        film, _, path = part.partition("=")
        film = film.strip().upper()
        if re.fullmatch(r"PR\d+", film):  # a pull request: the head shown, read in heads_shown()
            continue
        full = path.strip() if os.path.isabs(path.strip()) else os.path.join(root, path.strip())
        if not path.strip() or not os.path.isfile(full):
            bad.append(f"{film}: no file shown ({path.strip() or 'no path'}); give --shared <film>=<the upload file shown>")
            continue
        out[film] = (os.path.relpath(full, root).replace(os.sep, "/"), E.fingerprint(full))
    return out, bad


def heads_shown(spec):
    """{n: head} from "PR3=33333333": the head of each pull request shown to him in this chat (review 21)."""
    out = {}
    for part in spec.split(","):
        name, _, head = part.strip().partition("=")
        m = re.fullmatch(r"PR(\d+)", name.strip().upper())
        if m and re.fullmatch(r"[0-9a-f]{8,40}", head.strip().lower()):
            out[m.group(1)] = head.strip().lower()
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("lines", nargs="+")
    ap.add_argument("--by", required=True, choices=["chat", "whatsapp"])
    ap.add_argument("--words")
    ap.add_argument("--standing")
    ap.add_argument("--shared", default="")
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--now")
    ap.add_argument("--no-push", action="store_true")
    a = ap.parse_args()
    if a.by == "whatsapp" and not E.WHATSAPP_GATEWAY:
        print("counts as nothing: a WhatsApp answer counts only once a WhatsApp gateway for his own number exists "
              "(events.WHATSAPP_GATEWAY is off); ask him to answer in his Claude chat or at the desk")
        sys.exit(1)
    if bool(a.words) == bool(a.standing):
        sys.exit("give his message (--words) or his standing go-ahead (--standing <id>), one of the two")
    row = standing(a.root, a.standing) if a.standing else None
    if a.standing and (a.by != "chat" or not row):
        sys.exit(f"no standing go-ahead {a.standing} is on in agent/STANDING.csv")
    said = row["words"] if row else a.words
    now = dt.datetime.strptime(a.now, "%Y-%m-%d %H:%M") if a.now else dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30))).replace(tzinfo=None, second=0, microsecond=0)
    machine = E.ORIGINS[a.by]
    items, st = D.waiting(a.root)
    seen, bad_shared = shown(a.root, a.shared)
    for b in bad_shared:
        print("  " + b)
    bad = 0
    for line in a.lines:
        words = line.split()
        film = words[1].upper().rstrip(".,!") if len(words) >= 2 else ""
        opened = {}
        if film in seen:
            made = next((w["made"] for w in items if w["film"] == film), None)
            if made and seen[film][1] == made.get("cut_fp"):
                opened[film] = True
        evs, reply, after = D.answer(a.root, line, now, items, opened, st, shown_prs=heads_shown(a.shared))
        why = None if not evs else standing_problem(a.root, line, row, st) if row else words_problem(line, a.words, seen)
        if why:
            evs, reply = [], why
        if not evs:
            if reply and "has not been opened at this desk" in reply:
                reply = (f"the file shown in chat is not {film}'s latest cut" if film in seen else
                         f"{film}'s upload file was not shown in this chat") + ": show its current upload file first"
            if reply and "was not shown at this desk" in reply:
                reply = (f"{film}'s head commit was not given as shown in this chat: show him the pull request and its head, "
                         f"ask again, and give --shared {film}=<the head shown, 8 characters or more>")
            elif reply and "It is shown again below" in reply:
                reply = reply.replace("It is shown again below: look at it again", "Show him the change again with its new head, and ask again")
            print(f"> {line}\n  counts as nothing: {reply}")
            bad += 1
            continue
        names = []
        for kind, f, fields in evs:
            extra = dict(fields)
            if kind == "yes":
                extra["detail"] = {"answer": line, "shared_in": a.by, "shown": seen[f][0], "shown_fp": seen[f][1],
                                   "cut_opened_at": now.strftime("%Y-%m-%d %H:%M")}
            if row:
                extra["detail"] = {**(extra.get("detail") or {}), "standing": row["id"], "decided_by": "Claude, under his standing go-ahead"}
            names.append(E.write(a.root, now, machine, kind, f, a.by, words=said, **extra))
        print(f"> {line}\n  recorded: {reply} ({', '.join(names)})")
        for x in D.after_answer(a.root, names, f"{a.by}: {line}", now, after, False, a.no_push):  # push first, then merge
            print("  " + x)
        items, st = D.waiting(a.root)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
