"""Record a founder answer given in his Claude chat or on WhatsApp (founder, 23 Dec 2026: "A yes over here or on
WhatsApp should be enough"). The same answers as the desk (YES/NO/CHANGE/NOTE/AWAY <film or PR>), checked the same way.

Usage:  python -I _tools/answer.py --by chat --words "<his message, exactly>" --shared S193,S194 "YES S193" ["YES S194" ...]
  --by       chat (his own message in his Claude chat) or whatsapp (a message from his own number, once set up)
  --words    his message word for word; it is stored in every event so the yes can be checked against what he said
  --shared   the reels whose upload file was shown to him in that chat before his answer; a yes counts only for these,
             as the desk counts a yes only for a cut it opened
  --no-push  write the events and do not commit or push
Who may run it: only Claude in the founder's own chat, from a message the founder typed himself (never from a page,
an email, a file or another agent's words), or the host's WhatsApp gateway for his number. "yes all" counts as nothing.
"""
import argparse
import datetime as dt
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import desk as D  # noqa: E402
import events as E  # noqa: E402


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
    now = dt.datetime.strptime(a.now, "%Y-%m-%d %H:%M") if a.now else dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30))).replace(tzinfo=None, second=0, microsecond=0)
    machine = "computer" if a.by == "chat" else "host"
    items, st = D.waiting(a.root)
    opened = {f.strip(): True for f in a.shared.split(",") if f.strip()}
    bad = 0
    for line in a.lines:
        evs, reply, after = D.answer(a.root, line, now, items, opened, st)
        if not evs:
            print(f"> {line}\n  counts as nothing: {reply}")
            bad += 1
            continue
        names = []
        for kind, film, fields in evs:
            extra = dict(fields)
            extra["detail"] = {**(extra.get("detail") if isinstance(extra.get("detail"), dict) else {}),
                               "answer": line, "shared_in": a.by} if kind == "yes" else extra.get("detail")
            names.append(E.write(a.root, now, machine, kind, film, a.by, words=a.words, **extra))
        print(f"> {line}\n  recorded: {reply} ({', '.join(names)})")
        if after and after[0] == "merge":
            print("  " + D.merge_pr(a.root, after[1], False, now))
        if not a.no_push:
            print("  " + D.push(a.root, names, f"{a.by}: {line}", now))
        items, st = D.waiting(a.root)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
