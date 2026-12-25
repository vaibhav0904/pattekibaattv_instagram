"""The outbox: every message for the founder is one row in reports/outbox.csv, written here and nowhere else.

Usage (from the folder root; --root <folder> and --now "YYYY-MM-DD HH:MM" go BEFORE the command, for example
`python -I _tools/outbox.py --root <sandbox> --now "2030-01-15 10:00" ping`):
  python -I _tools/outbox.py notice --page week/weeks/2030-W03.md --before "..." --after "..." --because "..." --status done|waiting|request [--matters "..."]
  python -I _tools/outbox.py ping [--pr "PR<n> <title>" ...]       the collated ping (agent/jobs/pings.md)
  python -I _tools/outbox.py add --kind reply|update|summary|alarm|ping --channel whatsapp|email|ping|nightly --text "..."
  python -I _tools/outbox.py unsent                                rows not yet sent, for the sender
  python -I _tools/outbox.py changes-check                         reports/CHANGES.md newest first, every line with a before and an after (J4)

A change notice is a WhatsApp row in the format of reports/FORMATS.md plus its line at the top of
reports/CHANGES.md, both written by `notice`. Channel `ping` waits for the next collated ping; `nightly` waits for
the nightly update (the nightly job lists them in part 7); `whatsapp` and `email` go at once.
The outbox is never edited: the host's chat link sends each row with no line in reports/sent.csv, then adds one
(id, sent_at). In tests nothing is sent; the harness reads the outbox.
"""
import argparse
import csv
import datetime as dt
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

FIELDS = ["id", "when", "kind", "channel", "text"]
KINDS = ["notice", "ping", "alarm", "reply", "update", "summary"]
CHANNELS = ["whatsapp", "email", "ping", "nightly"]


def how(line):
    """The one way to answer, word for word as reports/PLAIN.md gives it."""
    return (f"To answer: on your computer, open PowerShell in the Patte Ki Baat folder, run python -I _tools/desk.py, "
            f"type {line}, then DONE. Replying to this email does nothing.")


def path(root):
    return os.path.join(root, "reports", "outbox.csv")


def rows(root):
    p = path(root)
    return list(csv.DictReader(open(p, encoding="utf-8"))) if os.path.exists(p) else []


def add(root, now, kind, channel, text):
    """Append one message and return its id."""
    if kind not in KINDS or channel not in CHANNELS:
        raise SystemExit(f"outbox: kind must be one of {KINDS}, channel one of {CHANNELS}")
    p = path(root)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    have = rows(root)
    when = now.strftime("%Y-%m-%d %H:%M")
    rid = f"{when.replace(' ', 'T')}-{len(have) + 1:04d}"
    new = not os.path.exists(p)
    with open(p, "a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, lineterminator="\n")
        if new:
            w.writeheader()
        w.writerow({"id": rid, "when": when, "kind": kind, "channel": channel, "text": text})
    return rid


def away_windows(root):
    """[(from, to)] of every AWAY the founder typed at the desk (REQ-92)."""
    import events as E
    return [(e["detail"]["from"], e["detail"]["to"]) for e in E.state(root)["away"] if isinstance(e.get("detail"), dict)]


def is_away(root, now):
    today = now.strftime("%Y-%m-%d")
    return any(a <= today <= b for a, b in away_windows(root))


def is_make_request(after):
    """A make request (a follow-up, trending or swatch reel to be made): no reel exists yet, so there is nothing to say
    yes to (review 12, ag1 R02)."""
    return "make request" in (after or "").lower()


def how_to_decide(after):
    """How he answers a waiting notice. Only a film or a PR can be answered at the desk; anything else (a viewer or bio
    proposal, a held slot move) is answered in the project chat, where Claude records it (review 18)."""
    m = re.match(r"([A-Z]{1,2}\d{2,3}[A-Za-z]?) ·", after or "") or re.search(r"\b(PR ?#?\d+)\b", after or "")
    if m:
        return how("YES " + m.group(1).replace(" ", "").replace("#", ""))
    return "Tell Claude in the project chat yes or no, and which change you mean; Claude writes your answer down and makes it. Replying to this email does nothing."


LIVE = re.compile(r"\b(?:is|are|was|went|now) (?:now )?(?:live|posted|published)\b|\bwent up\b", re.I)
NO_NEWS = re.compile(r"\bno (?:ping|message|notice|update) (?:is |was )?needed\b|\bnothing to (?:report|tell)\b", re.I)
REEL = re.compile(r"\b[A-Z]{1,2}\d{2,3}[a-z]?\b")


def not_true(root, text):
    """Why a message an AI job wrote may not go to him, or None (25 Dec 2026: "the follow-up reel is now live" of a reel
    booked for 28 Dec, and a ping that said no ping was needed). It checks only these two things, not every claim."""
    if NO_NEWS.search(text):
        return "it says that there is nothing to say: send nothing instead"
    import ledger as L
    row = {r["film"]: r for r in L.Ledger(root).rows}
    head = REEL.findall((text.strip().splitlines() or [""])[0])
    for part in re.split(r"(?<=[.!?;])\s+|\n", text):
        if LIVE.search(part) and not re.search(r"\bnot\b|\bnothing\b|\bonce\b|\buntil\b|\bwhen\b", part, re.I):
            for f in REEL.findall(part) or head:
                if f in row and row[f].get("status") not in ("released", "confirmed"):
                    return f"it says {f} is live, but {f} has not been posted (its status is {row[f].get('status')})"
    return None


def notice(root, now, page, before, after, because, status, matters=""):
    when = now.strftime("%Y-%m-%d %H:%M")
    if status == "waiting" and is_make_request(after):
        status = "request"  # a make request never asks for a yes now, whatever status the job gave
    head = (f"Changed: {after}" if status == "done" else f"To be made: {after}" if status == "request"
            else f"Needs your decision: {after}")[:120]
    todo = ("nothing. This change is already made; it is for your information. If you disagree, tell Claude in the "
            "project chat and it is undone." if status == "done" else
            "nothing now, and do not answer yet: the reel is not made. It will be made, and once it is made it is "
            "offered to you for your yes (on your computer, or in your Claude chat), with how to answer. Nothing is "
            "posted without that yes." if status == "request" else
            "your yes is needed before this goes ahead. Until you answer, nothing changes. " + how_to_decide(after))
    text = (f"{head}\n\nWhat happened: {after} (before: {before or 'nothing'}). Changed on {now:%a %d %b, %H:%M}; "
            f"written in {page}.\n\nWhy it matters: {matters or 'it changes what the system plans or believes from now on.'}"
            f"\n\nWhat it is based on: {because}\n\nWhat you need to do: {todo}")
    bad = not_true(root, "\n".join((head, after, because, matters)))  # the job's own words, not the fixed sentences
    if bad:
        raise SystemExit("outbox: not sent: " + bad)
    # a notice that needs his yes waits for his return while he is away (week/SWAP.md); one that is only for information is sent
    rid = add(root, now, "notice", "ping" if status != "done" and is_away(root, now) else "whatsapp", text)
    p = os.path.join(root, "reports", "CHANGES.md")
    line = f"| {when} | {page} | {before or 'nothing'} → {after} | {because} | {'done' if status == 'done' else 'waiting'} |"
    txt = open(p, encoding="utf-8").read() if os.path.exists(p) else "# Change notices\n\n"
    lines = txt.splitlines()
    at = next((i + 1 for i, x in enumerate(lines) if x.startswith("|---")), None)
    if at is None:
        lines += ["", "| When | Page | Before → after | Because | Status |", "|---|---|---|---|---|"]
        at = len(lines)
    # The table is kept newest first by its When cell (review 9, R9-12; R7-16): the new line goes where its time puts
    # it, and lines an earlier writer left out of order are put back in order on this write (their words unchanged; an
    # empty "before" is written "nothing", as the notice itself said).
    end = at
    while end < len(lines) and lines[end].startswith("| "):
        end += 1
    body = [fill_before(x) for x in lines[at:end]] + [line]
    body.sort(key=lambda x: cells(x)[0], reverse=True)  # stable: two lines of the same minute keep the newer first
    lines[at:end] = body
    open(p, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    return rid


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def fill_before(line):
    c = cells(line)
    if len(c) >= 3 and "→" in c[2] and not c[2].split("→", 1)[0].strip():
        return line.replace("|  → ", "| nothing → ", 1).replace("| → ", "| nothing → ", 1)
    return line


def changes_problems(root):
    """J4 (review 9, R9-12): CHANGES.md's lines newest first, each with a time, a page, a before and an after."""
    p = os.path.join(root, "reports", "CHANGES.md")
    if not os.path.exists(p):
        return []
    lines = open(p, encoding="utf-8").read().splitlines()
    at = next((i + 1 for i, x in enumerate(lines) if x.startswith("|---")), None)
    if at is None:
        return []
    probs, prev = [], None
    for x in lines[at:]:
        if not x.startswith("| "):
            break
        c = cells(x)
        if len(c) < 5:
            probs.append(f"a line with {len(c)} cells, not 5: {x[:60]}")
            continue
        when = c[0]
        try:
            dt.datetime.strptime(when, "%Y-%m-%d %H:%M")
        except ValueError:
            probs.append(f"{when}: not a time (YYYY-MM-DD HH:MM)")
        b, _, a = c[2].partition("→") if "→" in c[2] else c[2].partition("->")
        if not b.strip() or not a.strip():
            probs.append(f"{when} {c[1]}: an empty " + ("before" if not b.strip() else "after"))
        if prev and when > prev:
            probs.append(f"{when} is below {prev}: the page is not newest first")
        prev = when
    return probs


def cleanup_waiting(root):
    """The computer's latest cleanup list (a `listed` event) when no desk answer covers it yet, else None."""
    import events as E
    st = E.state(root)
    if not st["listed"]:
        return None
    last = st["listed"][-1]
    fp = (last.get("detail") or {}).get("list_fp")
    for e in st["list_yes"] + st["list_no"]:
        d = e.get("detail")
        if d == "standing" or (isinstance(d, dict) and d.get("list_fp") == fp) or e["at"] >= last["at"]:
            return None
    return last


def ping(root, now, prs=()):
    """The collated ping (REQ-90): first the new events, then everything waiting at the desk with its deadline (reels,
    the cleanup list, rule pull requests), the open alarms meant for the ping, and the rows queued for it since the
    last ping. Written once; nothing waiting and nothing queued means no ping. `prs`: the open pull requests, one
    "PR<n> <title>" each, as the agent lists them (`gh pr list --state open --author @me`): the host's script cannot see GitHub."""
    import desk as D
    import ledger as L
    led = L.Ledger(root)
    L.apply_events(led, root, now)
    led.save()
    items, wst = D.waiting(root)
    # a reel made again after his yes (R40): the old yes no longer counts, and the ping says so
    remade = {f for f, fs in wst["films"].items() if fs["voided"]}
    # a reel whose slot has passed is not waiting for that slot any more: the alarm check has said so, and the swap
    # rule gives it a new slot or none
    items = [w for w in items if not (w["slot"] and L.parse_time(w["slot"]) <= now)]
    # while he is away nothing is sent (REQ-92, week/SWAP.md): the rows wait, and the first ping after he is back carries them
    away = away_windows(root)
    today = now.strftime("%Y-%m-%d")
    if any(a <= today <= b for a, b in away):
        return None
    last = max((r["when"] for r in rows(root) if r["kind"] == "ping" and r["channel"] == "whatsapp"), default="")
    queued = [r for r in rows(root) if r["channel"] == "ping" and r["when"] > last]
    back = [(a, b) for a, b in away if b < today and any(a <= q["when"][:10] <= b for q in queued)]
    listed = cleanup_waiting(root)
    if not items and not queued and not listed and not prs:
        return None
    title = {r["film"]: r["title"] for r in led.rows}
    def name(f):
        return f"{f} · {title[f]}" if title.get(f) else f
    n = len(items) + (1 if listed else 0) + len(prs)
    head = (f"Needs your decision: {n} thing{'s' if n != 1 else ''} waiting for your yes ({now:%a %d %b %H:%M})" if n else
            f"Notes from the system ({now:%a %d %b %H:%M}); nothing needs your yes")
    lines = [head, "", "What is waiting for your yes, soonest deadline first:" if n else "Nothing waits for your yes right now."]
    i = 0
    for w in items:
        i += 1
        if w["slot"]:
            slot = L.parse_time(w["slot"])
            lines.append(f"{i}. The reel {name(w['film'])}, planned to post {slot:%a %d %b at %H:%M}. "
                         + (f"Your yes is needed by {w['due']:%a %d %b %H:%M}; without it the reel does not post." if w["due"] else ""))
        else:
            lines.append(f"{i}. The reel {name(w['film'])}: finished and waiting, with no posting time yet, so no deadline.")
        if w["film"] in remade:
            lines.append("   What changed: the reel was made again after you said yes, so your earlier yes no longer counts. Please look at the new version.")
        lines.append(f"   Type: YES {w['film']}   or   NO {w['film']} shelf <why>")
    if listed:
        d = listed["detail"]
        i += 1
        lines.append(f"{i}. A list of {len(d['folders'])} finished-reel folder(s) on your computer that can be deleted, because those "
                     f"reels are now live on Instagram (their scripts are kept). No deadline. Type: YES LIST {d['date']}")
    for pr in prs:
        i += 1
        num, _, what = pr.partition(" ")
        lines.append(f"{i}. A change to how the system works: {what or 'no description given'} (its number is {num}). No deadline. "
                     f"Type: YES {num}   or   NO {num} <why>")
    if queued:
        lines += ["", (f"While you were away ({back[-1][0]} to {back[-1][1]}) this waited, in one summary:" if back else "Also for your information:")]
        for r in queued:
            lines.append(f"- {r['text']}")
    if n:
        lines += ["", how("the line shown for each item")]
    else:
        lines += ["", "What you need to do: nothing. This is for your information."]
    return add(root, now, "ping", "whatsapp", "\n".join(lines))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--now")
    sub = ap.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("notice")
    for k in ("page", "before", "after", "because"):
        n.add_argument("--" + k, required=True)
    n.add_argument("--status", choices=["done", "waiting", "request"], required=True,
                   help="request: a make request (the reel is made later and offered for his yes then; no yes asked now)")
    n.add_argument("--matters", default="", help="why it matters, in one plain sentence (reports/PLAIN.md)")
    pg = sub.add_parser("ping")
    pg.add_argument("--pr", action="append", default=[], help='an open pull request, "PR<n> <title>"; repeat for each')
    a = sub.add_parser("add")
    a.add_argument("--kind", required=True, choices=KINDS)
    a.add_argument("--channel", required=True, choices=CHANNELS)
    a.add_argument("--text", required=True)
    sub.add_parser("unsent")
    sub.add_parser("changes-check")
    args = ap.parse_args()
    now = dt.datetime.strptime(args.now, "%Y-%m-%d %H:%M") if args.now else dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30))).replace(tzinfo=None).replace(second=0, microsecond=0)
    if args.cmd == "notice":
        print("notice", notice(args.root, now, args.page, args.before, args.after, args.because, args.status, args.matters))
    elif args.cmd == "ping":
        for pr in args.pr:
            num, _, what = pr.partition(" ")
            if not num.startswith("PR") or what.strip().lower() in ("", "title", "<title>", "some title"):
                raise SystemExit(f'outbox: --pr "{pr}" needs the pull request\'s real title in plain words, '
                                 'for example "PR1 the whole new system: rules, scripts and jobs"')
        rid = ping(args.root, now, args.pr)
        print(f"ping {rid}" if rid else "nothing waiting: no ping")
    elif args.cmd == "add":
        if args.kind == "update" and args.channel != "nightly" and "nightly update" in (args.text.strip().splitlines() or [""])[0].lower():
            raise SystemExit("outbox: the nightly update goes only through `_tools/nightly.py send`, which checks it first")
        bad = not_true(args.root, args.text) if args.channel != "nightly" and args.kind != "alarm" else None
        if bad:
            raise SystemExit("outbox: not sent: " + bad)
        print("added", add(args.root, now, args.kind, args.channel, args.text))
    elif args.cmd == "changes-check":
        probs = changes_problems(args.root)
        for x in probs:
            print("PROBLEM:", x)
        print("reports/CHANGES.md: " + (f"{len(probs)} problems" if probs else "newest first, every line with a before and an after"))
        sys.exit(1 if probs else 0)
    else:
        sp = os.path.join(args.root, "reports", "sent.csv")
        sent = {r["id"] for r in csv.DictReader(open(sp, encoding="utf-8"))} if os.path.exists(sp) else set()
        for r in rows(args.root):
            if r["id"] not in sent and r["channel"] in ("whatsapp", "email"):
                print(f"{r['id']}\t{r['channel']}\t{r['text']}")


if __name__ == "__main__":
    main()
