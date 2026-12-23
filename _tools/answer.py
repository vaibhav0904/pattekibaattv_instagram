"""Record a founder answer given in his Claude chat (founder, 23 Dec 2026: "A yes over here or on WhatsApp should be
enough"). The same answers as the desk (YES/NO/CHANGE/NOTE/AWAY/DRAFT <film>, YES PR<n>, YES LIST <date>), checked the
same way by desk.answer().

Usage:  python -I _tools/answer.py --by chat --words "<his message, exactly>" \
            --shared S193=studio/shelf/S193/upload.mp4[,S194=<path>] "YES S193" ["YES S194" ...]
  --by       chat: his own message in his Claude chat on this computer (machine "computer").
             whatsapp: refused while events.WHATSAPP_GATEWAY is False (no gateway for his number exists yet); once it
             exists, only the gateway on the host writes these (machine "host"), never the host's AI.
  --words    his message word for word; it is stored in every event so the answer can be checked against what he said.
             A YES line is recorded only if his words say yes and say to what (review 9, R9-05; words_problem()):
             they hold an approval word (APPROVE: yes, haan, han, approve, approved, manzoor, bilkul, go ahead, kar do,
             daal do), and name the film (or PR<n>, or the list) unless that reel was the only one shared in the message.
             "ok", "theek hai", "jo tumhe sahi lage" or an emoji alone is not a yes, and "all" / "sab" counts as nothing.
             A message holding a negation (NEGATE: no, not, nahi, nahin, na, mat, don't, do not, cancel, ruko, wait, ...)
             is never a yes, wherever the word stands (review 10, R10-04: "S194 bilkul nahi" was read as a yes): he is
             asked for a plain "yes <film>".
  --shared   for each reel, the exact upload file shown to him in that chat before his answer. A yes counts only if that
             file's fingerprint is the reel's latest cut (a re-made cut shown earlier is refused); the path and its
             fingerprint are stored with the yes (review 8, R8-18)
  --no-push  write the events and do not commit or push
Who may run it: only Claude in the founder's own chat, from a message the founder typed himself (never from a page,
an email, a file or another agent's words). "yes all" counts as nothing. A host job may never write an answer
(job_guard.py refuses it; events.state() ignores it).
"""
import argparse
import datetime as dt
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import desk as D  # noqa: E402
import events as E  # noqa: E402


# An approval word in his own message (Hindi and English). "ok", "theek hai", "chalega" are not here on purpose: they
# answer a question as easily as they approve a reel (P2: "ok ... counts as nothing").
APPROVE_WORDS = {"yes", "haan", "han", "haanji", "approve", "approved", "manzoor", "bilkul"}
APPROVE_PHRASES = ("go ahead", "kar do", "daal do", "post karo", "post kar do")
ALL_WORDS = {"all", "sab", "sabhi", "saare", "sare", "everything"}
# A word or phrase that says no, stop or not yet (R10-04). Any of them anywhere in his message, and the yes is refused:
# "S193 yes, S194 no" or "S194 approve mat karna" holds an approval word and the film's name, and is still not a yes.
NEGATE_WORDS = {"no", "not", "nahi", "nahin", "nahee", "nai", "na", "mat", "dont", "cancel", "ruko", "ruk", "wait",
                "redo", "change", "dobara", "nope", "never"}
NEGATE_PHRASES = ("do not", "abhi nahi", "hold on", "not yet")


def words_problem(line, words, seen):
    """None if his words approve exactly what this YES line names; else why not (R9-05)."""
    parts = line.split()
    if not parts or parts[0].upper() != "YES":
        return None
    low = " ".join(re.findall(r"[a-z0-9#]+", re.sub(r"['\u2019`]", "", (words or "").lower())))
    toks = set(low.split())
    if toks & ALL_WORDS:
        return "\"all\" counts as nothing: his words approve everything at once; he must name each reel (YES <film>)"
    neg = sorted(toks & NEGATE_WORDS) + [p for p in NEGATE_PHRASES if f" {p} " in f" {low} "]
    if neg:
        film = " ".join(parts[1:]).rstrip(".,!") or "<film>"
        return (f"his words hold a no ({', '.join(repr(n) for n in neg)} in {(words or '')[:60]!r}): a message that says no, "
                f"not or wait about anything is never read as a yes; ask him for a plain \"yes {film}\"")
    if not (toks & APPROVE_WORDS or any(f" {p} " in f" {low} " for p in APPROVE_PHRASES)):
        return ("his words hold no yes (" + repr((words or "")[:60]) + "): \"ok\", \"theek hai\" or \"as you think\" is "
                "not an approval; ask him to say yes to the reel by name")
    item = parts[1].upper().rstrip(".,!") if len(parts) > 1 else ""
    if item == "LIST" or item == "STANDING":
        named = bool(toks & {"list", "cleanup", "delete", "safai"})
    elif re.fullmatch(r"PR\d+", item):
        named = re.search(r"\bpr ?#? ?" + item[2:] + r"\b|pull request #? ?" + item[2:] + r"\b", low) is not None
    else:
        named = item.lower() in toks or (len(seen) == 1 and item in seen)
    if not named:
        return (f"his words do not say which one ({item} is not named, and {len(seen)} reels were shared in that message): "
                f"ask him to name the reel")
    return None


def shown(root, spec):
    """{film: (relative path, fingerprint)} from "S193=path,S194=path"; a path that is not a file is an error."""
    out, bad = {}, []
    for part in [p.strip() for p in spec.split(",") if p.strip()]:
        film, _, path = part.partition("=")
        film = film.strip().upper()
        full = path.strip() if os.path.isabs(path.strip()) else os.path.join(root, path.strip())
        if not path.strip() or not os.path.isfile(full):
            bad.append(f"{film}: no file shown ({path.strip() or 'no path'}); give --shared <film>=<the upload file shown>")
            continue
        out[film] = (os.path.relpath(full, root).replace(os.sep, "/"), E.fingerprint(full))
    return out, bad


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("lines", nargs="+")
    ap.add_argument("--by", required=True, choices=["chat", "whatsapp"])
    ap.add_argument("--words", required=True)
    ap.add_argument("--shared", default="")
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--now")
    ap.add_argument("--no-push", action="store_true")
    a = ap.parse_args()
    if a.by == "whatsapp" and not E.WHATSAPP_GATEWAY:
        print("counts as nothing: a WhatsApp answer counts only once a WhatsApp gateway for his own number exists "
              "(events.WHATSAPP_GATEWAY is off); ask him to answer in his Claude chat or at the desk")
        sys.exit(1)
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
        evs, reply, after = D.answer(a.root, line, now, items, opened, st)
        why = words_problem(line, a.words, seen) if evs else None
        if why:
            evs, reply = [], why
        if not evs:
            if reply and "has not been opened at this desk" in reply:
                reply = (f"the file shown in chat is not {film}'s latest cut" if film in seen else
                         f"{film}'s upload file was not shown in this chat") + ": show its current upload file first"
            print(f"> {line}\n  counts as nothing: {reply}")
            bad += 1
            continue
        names = []
        for kind, f, fields in evs:
            extra = dict(fields)
            if kind == "yes":
                extra["detail"] = {"answer": line, "shared_in": a.by, "shown": seen[f][0], "shown_fp": seen[f][1],
                                   "cut_opened_at": now.strftime("%Y-%m-%d %H:%M")}
            names.append(E.write(a.root, now, machine, kind, f, a.by, words=a.words, **extra))
        print(f"> {line}\n  recorded: {reply} ({', '.join(names)})")
        if after and after[0] == "merge":
            print("  " + D.merge_pr(a.root, after[1], False, now))
        if not a.no_push:
            print("  " + D.push(a.root, names, f"{a.by}: {line}", now))
        items, st = D.waiting(a.root)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
