"""The outbox: every message for the founder is one row in reports/outbox.csv, written here and nowhere else.

Usage (from the folder root; --root <folder> and --now "YYYY-MM-DD HH:MM" go BEFORE the command, for example
`python -I _tools/outbox.py --root <sandbox> --now "2030-01-15 10:00" ping`):
  python -I _tools/outbox.py notice --page week/weeks/2030-W03.md --before "..." --after "..." --because "..." --status done|waiting
  python -I _tools/outbox.py ping [--pr "PR<n> <title>" ...]       the collated ping (agent/jobs/pings.md)
  python -I _tools/outbox.py add --kind reply|update|summary|alarm|ping --channel whatsapp|email|ping|nightly --text "..."
  python -I _tools/outbox.py unsent                                rows not yet sent, for the sender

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
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

FIELDS = ["id", "when", "kind", "channel", "text"]
KINDS = ["notice", "ping", "alarm", "reply", "update", "summary"]
CHANNELS = ["whatsapp", "email", "ping", "nightly"]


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


def notice(root, now, page, before, after, because, status):
    status_words = "done" if status == "done" else "waiting for your yes at the desk"
    when = now.strftime("%Y-%m-%d %H:%M")
    text = (f"CHANGE · {when}\nPage: {page}\nBefore: {before}\nAfter: {after}\nBecause: {because}\n"
            f"Status: {status_words}")
    rid = add(root, now, "notice", "whatsapp", text)
    p = os.path.join(root, "reports", "CHANGES.md")
    line = f"| {when} | {page} | {before} → {after} | {because} | {'done' if status == 'done' else 'waiting'} |"
    txt = open(p, encoding="utf-8").read() if os.path.exists(p) else "# Change notices\n\n"
    lines = txt.splitlines()
    # the newest line goes right under the table's header row, if the page has a table; else at the end
    at = next((i + 1 for i, x in enumerate(lines) if x.startswith("|---")), None)
    if at is None:
        lines += ["", "| When | Page | Before → after | Because | Status |", "|---|---|---|---|---|"]
        at = len(lines)
    lines.insert(at, line)
    open(p, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    return rid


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
    "PR<n> <title>" each, as the agent lists them (`gh pr list --state open`): the host's script cannot see GitHub."""
    import desk as D
    import ledger as L
    led = L.Ledger(root)
    L.apply_events(led, root, now)
    led.save()
    items, _ = D.waiting(root)
    # a reel whose slot has passed is not waiting for that slot any more: the alarm check has said so, and the swap
    # rule gives it a new slot or none
    items = [w for w in items if not (w["slot"] and L.parse_time(w["slot"]) <= now)]
    last = max((r["when"] for r in rows(root) if r["kind"] == "ping" and r["channel"] == "whatsapp"), default="")
    queued = [r for r in rows(root) if r["channel"] == "ping" and r["when"] > last]
    listed = cleanup_waiting(root)
    if not items and not queued and not listed and not prs:
        return None
    lines = [f"Waiting at the desk on your computer ({now:%a %d %b %H:%M}):"]
    for w in items:
        if w["slot"]:
            lines.append(f"- {w['film']}: {w['slot']}, yes by {w['due']:%a %d %b %H:%M}" if w["due"] else f"- {w['film']}: {w['slot']}")
        else:
            lines.append(f"- {w['film']}: on the shelf, no slot yet, so no deadline")
    if not items:
        lines.append("- no reel waits")
    if listed:
        d = listed["detail"]
        lines.append(f"- cleanup list of {d['date']}: {len(d['folders'])} folder(s) to delete (YES LIST {d['date']}), no deadline")
    for pr in prs:
        lines.append(f"- rule change {pr} (YES {pr.split()[0]} or NO {pr.split()[0]} <reason>), no deadline")
    for r in queued:
        lines.append(f"- {r['text']}")
    lines.append("Answer at the desk (_tools/desk.py). A yes here on WhatsApp counts as nothing.")
    return add(root, now, "ping", "whatsapp", "\n".join(lines))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--now")
    sub = ap.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("notice")
    for k in ("page", "before", "after", "because"):
        n.add_argument("--" + k, required=True)
    n.add_argument("--status", choices=["done", "waiting"], required=True)
    pg = sub.add_parser("ping")
    pg.add_argument("--pr", action="append", default=[], help='an open pull request, "PR<n> <title>"; repeat for each')
    a = sub.add_parser("add")
    a.add_argument("--kind", required=True, choices=KINDS)
    a.add_argument("--channel", required=True, choices=CHANNELS)
    a.add_argument("--text", required=True)
    sub.add_parser("unsent")
    args = ap.parse_args()
    now = dt.datetime.strptime(args.now, "%Y-%m-%d %H:%M") if args.now else dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30))).replace(tzinfo=None).replace(second=0, microsecond=0)
    if args.cmd == "notice":
        print("notice", notice(args.root, now, args.page, args.before, args.after, args.because, args.status))
    elif args.cmd == "ping":
        rid = ping(args.root, now, args.pr)
        print(f"ping {rid}" if rid else "nothing waiting: no ping")
    elif args.cmd == "add":
        print("added", add(args.root, now, args.kind, args.channel, args.text))
    else:
        sp = os.path.join(args.root, "reports", "sent.csv")
        sent = {r["id"] for r in csv.DictReader(open(sp, encoding="utf-8"))} if os.path.exists(sp) else set()
        for r in rows(args.root):
            if r["id"] not in sent and r["channel"] in ("whatsapp", "email"):
                print(f"{r['id']}\t{r['channel']}\t{r['text']}")


if __name__ == "__main__":
    main()
