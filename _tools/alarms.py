"""The hourly alarm check on the host, 07:00 to 23:00 (agent/SYNC.md; decisions/PRD.md 5.17).

Usage: python -I _tools/alarms.py [--root <folder>] [--now "YYYY-MM-DD HH:MM"] [--send-log <file>]

Each run works out which alarms are true now, then:
  - a new alarm is sent once (REQ-103n); one still true is sent again only on a later day; one no longer true is
    sent once more as a "fixed" line and closed. The record is reports/ALARMS.csv;
  - the run itself is a line in reports/alarm_checks.log, which the outside watcher reads (REQ-103a);
  - messages go to the outbox, reports/outbox.csv (_tools/outbox.py); in tests --send-log also copies them to a file
    as "<time>\\t<channel>\\t<text>". A "ping" alarm waits for the next collated ping; a "nightly" one for the update.

What it checks: the 08:00 pull failed (103b); the token near expiry, from IG_TOKEN_EXPIRES_ON (103c); a reel with no
yes 2 hours before its deadline, and when the deadline passes (103f); under 4 approved reels on the shelf (103g);
every reel at 0 views, or followers down over 5% in a day (103h); the folder check failing (103k); the month's cost
at 80% and 100% of the limit, from reports/costs.csv (103l); a post this system did not schedule (103o); a computer
job's `failed` event, or 3 days with no push from the computer while reels wait (103p).
Not here: 103a (the outside watcher), 103d and 103e (raised by the pull and the sync step when they happen), 103i,
103j and 103m (the nightly, weekly and monthly jobs).
"""
import argparse
import csv
import datetime as dt
import glob
import json
import os
import subprocess
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import events as E  # noqa: E402
import ledger as L  # noqa: E402
import desk as D  # noqa: E402
import outbox as O  # noqa: E402
import gate as G  # noqa: E402

FIELDS = ["key", "channel", "text", "since", "last_sent", "status"]


def msg(head, happened, why, based, todo):
    """One alarm in the shape of reports/PLAIN.md: a headline (the email's subject), then the four parts."""
    return f"{head}\n\nWhat happened: {happened}\n\nWhy it matters: {why}\n\nWhat it is based on: {based}\n\nWhat you need to do: {todo}"


INFO = "nothing. This is for your information."


def active(root, now):
    """{key: (channel, text)} for every alarm true now."""
    out = {}
    day = now.date().isoformat()
    pulls = os.path.join(root, "data", "pulls")
    led = L.Ledger(root)
    title = {r["film"]: r["title"] for r in led.rows}

    def name(f):
        return f"{f} · {title[f]}" if title.get(f) else f

    # 103b: the 08:00 pull failed
    if now.time() >= dt.time(8, 30):
        failed = os.path.join(pulls, f"FAILED-{day}.txt")
        if os.path.exists(failed) or not os.path.isdir(os.path.join(pulls, day)):
            why = open(failed, encoding="utf-8").read().strip()[:320] if os.path.exists(failed) else "no numbers arrived at all today"
            hint = "" if "token" in why or "column" in why else " If it fails again tomorrow, ask Claude to check the Instagram key on the host."
            out["pull-failed"] = ("whatsapp", msg(
                "ALARM: today's Instagram numbers did not arrive",
                f"Every morning at 08:00 the host asks Instagram for the numbers of every reel. Today ({now:%a %d %b}) that failed: {why}.",
                "Without today's numbers, the checks of each reel 2 and 7 days after posting wait, and today's reel email is not sent. "
                "No number is ever guessed.",
                "the host's record of this morning's request to Instagram.",
                "nothing yet; tomorrow's 08:00 request fills in what is missing." + hint))
    # 103h: numbers that look wrong
    media = os.path.join(pulls, day, "instagram_media.csv")
    if os.path.exists(media):
        rows = list(csv.DictReader(open(media, encoding="utf-8")))
        if rows and "views" in rows[0] and all(L.num(r.get("views")) in (0, None) for r in rows):
            out[f"zero-views-{day}"] = ("whatsapp", msg(
                "ALARM: Instagram reported 0 views for every reel today",
                "This morning's numbers from Instagram show 0 views for all reels.",
                "That is almost surely a fault at Instagram, not real. If it were used, every reel would look like a failure.",
                f"today's numbers ({len(rows)} posts, all at 0).",
                "nothing. Today's numbers are set aside and not used; tomorrow's are used as normal."))
    fh = os.path.join(root, "data", "followers_history.csv")
    if os.path.exists(fh):
        h = [r for r in csv.DictReader(open(fh, encoding="utf-8")) if r.get("followers")]
        if len(h) >= 2 and h[-1]["date"] == day:
            a, b = L.num(h[-2]["followers"]), L.num(h[-1]["followers"])
            if a and b is not None and b < a * 0.95:
                out[f"followers-drop-{day}"] = ("whatsapp", msg(
                    f"ALARM: followers fell from {a:.0f} to {b:.0f} in a day",
                    f"The page had {a:.0f} followers on {h[-2]['date']} and {b:.0f} today, a fall of more than 5% in one day.",
                    "A fall this fast usually means a reel upset people, or Instagram removed fake accounts. It is worth a look.",
                    "the follower count Instagram gives each morning.",
                    "have a look at the latest reel's comments on Instagram. Nothing changes by itself."))
    # 103d: the API version Meta retires (case R67): the host sets IG_API_RETIRES_ON from Meta's changelog
    ret = os.environ.get("IG_API_RETIRES_ON")
    if ret:
        import pull_instagram as P
        ver = P.GRAPH.rsplit("/", 1)[-1]
        left = (dt.date.fromisoformat(ret) - now.date()).days
        if left <= 90:
            out["api-version"] = ("whatsapp", msg(
                f"ALARM: Instagram retires the way we read numbers in {left} days",
                f"The host reads reel numbers through Instagram's system version {ver}, which Instagram switches off on {ret}.",
                "After that date no numbers arrive, so nothing can be learned from new reels.",
                "Instagram's published list of retirement dates.",
                "ask Claude to move the numbers script to the next version before then. It is a small change that comes to you for a yes."))
    # 103c: the token
    exp = os.environ.get("IG_TOKEN_EXPIRES_ON")
    if exp:
        left = (dt.date.fromisoformat(exp) - now.date()).days
        state = "has expired" if left < 0 else "expires today" if left == 0 else f"expires in {left} days"
        out_text = msg(
            f"ALARM: the Instagram key {state}",
            f"The key that lets the host read your reel numbers from Instagram {state} ({exp}).",
            "Without it, no numbers arrive and nothing can be learned from new reels. It cannot post anything; it only reads.",
            "the expiry date stored with the key.",
            "make a new key in Meta's developer pages and paste it into the host's private settings. Ask Claude to open the pages "
            "and show you where; you paste the key yourself.")
        if left <= 10:
            out["token-expiry"] = ("whatsapp", out_text)
    # 103f, 103g: reels waiting for a yes; the shelf
    items, st = D.waiting(root)
    for w in items:
        if not w["due"] or L.parse_time(w["slot"]) <= now:
            continue
        slot = L.parse_time(w["slot"])
        if now >= w["due"]:
            spare = [r["film"] for r in led.rows if r.get("status") == "shelf" and r["film"] != w["film"]
                     and r["film"] in st["films"] and st["films"][r["film"]]["yes"]]
            fill = ("another reel you have already said yes to takes its place" if spare else
                    "no other reel has your yes, so nothing posts at that time unless you approve one")
            out[f"no-yes-passed-{w['film']}"] = ("whatsapp", msg(
                f"ALARM: {w['film']} missed its deadline for your yes",
                f"{name(w['film'])} was planned to post {slot:%a %d %b at %H:%M}. Your yes was needed by {w['due']:%a %d %b %H:%M}, and that time has passed.",
                f"A reel is never posted without your yes. So {fill}.",
                "the week's posting plan and your answers on the approval screen.",
                f"nothing, unless you still want it posted: then give the yes now. "
                + O.how(f"YES {w['film']}")))
        elif now >= w["due"] - dt.timedelta(hours=2):
            out[f"no-yes-{w['film']}"] = ("whatsapp", msg(
                f"Needs your decision: {w['film']} has no yes; it is due by {w['due']:%a %d %b %H:%M}",
                f"{name(w['film'])} is planned to post {slot:%a %d %b at %H:%M}, and you have not said yes yet. "
                f"The deadline for your yes is {w['due']:%a %d %b %H:%M}, under 2 hours from now.",
                "A reel is never posted without your yes. If you do nothing, it does not post, and another reel you have approved "
                "takes its time, if there is one.",
                "the week's posting plan and your answers on the approval screen.",
                "watch the reel, then say yes or no. " + O.how(f"YES {w['film']}  (or NO {w['film']} shelf <why>)")))
    # 103g: the shelf is the finished reels waiting for a slot (week/SHELF.md); reels already scheduled are not on it (case R68)
    approved_shelf = [r["film"] for r in led.rows if r["film"] in st["films"] and st["films"][r["film"]]["yes"]
                      and r["status"] == "shelf"]
    if len(approved_shelf) < 4:
        k = len(approved_shelf)
        names = ", ".join(name(f) for f in approved_shelf)
        have = (f"Only {k} finished reel{'' if k == 1 else 's'} with your yes {'is' if k == 1 else 'are'} waiting to be posted ({names})"
                if k else "No finished reel with your yes is waiting to be posted; those already booked on Instagram are not counted")
        out["shelf-low"] = ("ping", f"{have}. The system likes to keep at least 4, so that a day "
                            "without your computer costs nothing, because a waiting reel can fill any empty time. New reels are made on your "
                            "computer and offered to you on the approval screen; nothing for you to do beyond your usual yes.")
    # 103k: the folder check
    r = subprocess.run([sys.executable, "-X", "utf8", "-I", "-B", os.path.join(root, "_tools", "check_folder.py"),
                        "--root", root], capture_output=True, text=True)
    if r.returncode != 0:
        out["folder-check"] = ("nightly", "The folder check failed: " + "; ".join(r.stdout.strip().splitlines()[:2])[:200])
    # 103l: cost
    cp = os.path.join(root, "reports", "costs.csv")
    if os.path.exists(cp):
        # The limit is what the founder has approved (REQ-109, founder 22 Dec): 0 until he approves a spend.
        limit = G.limit()
        spent = G.month_spend(root, day)
        if limit <= 0 and spent > 0:
            out[f"cost-unapproved-{day[:7]}"] = ("whatsapp", msg(
                f"ALARM: ${spent:.2f} was spent this month without an approved budget",
                f"The system's running costs this month come to ${spent:.2f}, and you have not approved any monthly spend.",
                "Nothing that costs money should run without your yes. Paid steps stop until you decide.",
                "the system's own record of each paid run this month.",
                "decide a monthly limit and tell Claude in the project chat; it is set on the host for you."))
        for pct in (100, 80) if limit > 0 else ():
            if spent >= round(limit * pct / 100, 2):
                out[f"cost-{pct}-{day[:7]}"] = ("whatsapp", msg(
                    f"ALARM: {pct}% of this month's budget is used",
                    f"This month's costs are ${spent:.2f} of the ${limit:.2f} you approved.",
                    "At 100% paid steps stop until next month or until you raise the limit." if pct < 100 else
                    "Paid steps now stop until next month, unless you raise the limit.",
                    "the system's own record of each paid run this month.",
                    "nothing, or raise the limit by telling Claude in the project chat."))
                break
    # 103o: posts this system did not schedule: one message for all of them (case R94). The morning fill adds each such
    # post to the ledger (status released, tags_source judgement) on the day it is first seen; the alarm is true on that
    # day only, so it is sent once, and again only when another such post appears. Before the fill has run, the posts
    # still in the newest pull with no ledger row count too.
    latest = sorted(d for d in os.listdir(pulls) if d[:4].isdigit() and d <= day) if os.path.isdir(pulls) else []
    lmedia = os.path.join(pulls, latest[-1], "instagram_media.csv") if latest else ""
    if lmedia and os.path.exists(lmedia):
        ids = {x["instagram_id"] for x in led.rows if x["instagram_id"]}
        sched = {x["release_at"][:16] for x in led.rows if x["release_at"] and x["tags_source"] != "judgement"}
        adopted = {x["instagram_id"] for x in led.rows if x["tags_source"] == "judgement" and x["film"].startswith("X")
                   and x["confirmed_on"] == latest[-1]}
        cutoff = (now - dt.timedelta(days=14)).strftime("%Y-%m-%d")
        # data/old_booked.csv: what the old system booked before the switch (founder, 23 Dec 2026: it makes nothing new).
        # Those posts, and anything older than the list or its first slot (24 Dec 2026: the 23 Dec 12:01 reel was the old
        # system's, already up when the list was taken), are expected; only a post nobody planned is an alarm.
        bp = os.path.join(root, "data", "old_booked.csv")
        booked = list(csv.DictReader(open(bp, encoding="utf-8"))) if os.path.exists(bp) else []
        bslots = {b["slot_ist"][:16] for b in booked if b["verdict"] != "archived"}
        listed = min((b["listed_on"] for b in booked), default="")
        first = min((b["slot_ist"][:16] for b in booked), default="")  # a post before the first booked slot was already up

        # a booked slot excuses one post only, the closest within ledger.py's NEAR_S (review 19: with 30 minutes and any
        # number of posts, a stranger's post beside a booked slot raised no alarm)
        media = list(csv.DictReader(open(lmedia, encoding="utf-8")))
        posted = []
        for m in media:
            try:
                posted.append((m.get("ig_id") or m.get("id") or "",
                               dt.datetime.strptime((m.get("posted_ist") or m.get("timestamp") or "")[:16], "%Y-%m-%d %H:%M")))
            except ValueError:
                pass
        excused = set()
        for s in bslots:
            t = dt.datetime.strptime(s, "%Y-%m-%d %H:%M")
            by = sorted((abs((p - t).total_seconds()), i) for i, p in posted)
            if by and by[0][0] <= L.NEAR_S:
                excused.add(by[0][1])
        found = []
        for m in media:
            mid = m.get("ig_id") or m.get("id") or ""
            when = (m.get("posted_ist") or m.get("timestamp") or "")[:16]
            if listed and (when[:10] < listed or (first and when < first) or mid in excused):
                continue
            if mid and (mid in adopted or (mid not in ids and when[:16] not in sched)) and when[:10] >= cutoff and L.num(m.get("views")) > 0:
                found.append((when, m.get("permalink", ""), L.num(m.get("views")), (m.get("caption") or "")[:60]))
        if found:
            found.sort()
            lines = "; ".join(f"{dt.datetime.strptime(w, '%Y-%m-%d %H:%M'):%a %d %b at %H:%M} \"{cap}\" ({v:,.0f} views so far, {link})"
                              for w, link, v, cap in found)
            out["unscheduled-posts"] = ("whatsapp", msg(
                f"ALARM: {len(found)} reel{'s' if len(found) != 1 else ''} went up on Instagram that no system planned",
                f"{len(found)} reel{'s' if len(found) != 1 else ''} went up that neither this system nor the old system's "
                f"booked list (data/old_booked.csv) has: {lines}.",
                "Nothing should post without your yes. Someone, or a tool, may be posting to the page, or a booking was missed "
                "when the old system's list was taken.",
                "this morning's list of posts from Instagram, compared with this system's reels and the old system's booked list.",
                "check the posts in Meta Business Suite (Content, then Published). If you posted them yourself, tell Claude in the "
                "project chat so it adds them; if not, change your Instagram password.\nYou will not get this message again for these reels; it comes again only when another such reel appears."))
    # 103p: a computer job failed; the computer silent
    last_fail = {}
    for e in st["failed"]:
        last_fail[e["film"]] = e
    for f, e in last_fail.items():
        good = st["films"].get(f, {}).get("last_good")
        if not (good and (good["at"], good["id"]) > (e["at"], e["id"])):
            d = e.get("detail")
            out[f"failed-{f}"] = ("whatsapp", msg(
                f"ALARM: a job on your computer failed for {f}",
                f"On your computer, {e.get('by') or 'a job'} failed for {name(f)} at {e['at']}.",
                "That reel is not ready until the job runs again without the error.",
                f"the job's own report: {json.dumps(d, ensure_ascii=False) if isinstance(d, dict) else d}.",
                "ask Claude in the project chat on your computer to look at it and run the job again."))
    last = st["last_computer_at"]
    if items and last and now - L.parse_time(last) >= dt.timedelta(days=3):
        out["computer-silent"] = ("whatsapp", msg(
            "ALARM: your computer has pushed nothing for 3 days",
            f"Your computer has pushed nothing since {last} (3 days or more), and "
            f"{', '.join(name(w['film']) for w in items)} wait(s) for your yes on the approval screen.",
            "Your yes, and new reels, are given on your computer. While it is off, reels can miss their posting times.",
            "the last time your computer sent anything to the shared folder.",
            "switch the computer on, open the project, and give your answers on the approval screen. " + O.how("YES <film>")))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--now")
    ap.add_argument("--send-log")
    ap.add_argument("--test", action="store_true", help="send one test alarm on WhatsApp (case R96, REQ-103q) to prove the road to the founder works")
    a = ap.parse_args()
    now = dt.datetime.strptime(a.now, "%Y-%m-%d %H:%M") if a.now else dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30))).replace(tzinfo=None).replace(second=0, microsecond=0)
    rep = os.path.join(a.root, "reports")
    os.makedirs(rep, exist_ok=True)
    path = os.path.join(rep, "ALARMS.csv")
    rec = {r["key"]: r for r in csv.DictReader(open(path, encoding="utf-8"))} if os.path.exists(path) else {}
    now_s = now.strftime("%Y-%m-%d %H:%M")
    send = []
    lp = os.path.join(a.root, "data", "ledger.csv")
    dmg = L.damage(lp) if os.path.exists(lp) else []
    if dmg:
        # R61: a damaged ledger is the one alarm; every other check reads the ledger and would be wrong, so they
        # wait (and their open alarms are not marked fixed) until it is mended
        act = {"ledger-damaged": ("whatsapp", msg(
            "ALARM: the sheet of reels is damaged; the host has paused its work",
            "The sheet that holds every reel and its numbers is damaged: " + "; ".join(dmg) + ".",
            "Every job reads that sheet, so none that writes runs until it is mended. Nothing is lost: today's numbers from "
            "Instagram are still saved.",
            f"the host's check of the sheet. The last good copy is saved (version {L.last_good_commit(a.root)}).",
            "ask Claude in the project chat on your computer to mend it from the last good copy."))}
    else:
        act = active(a.root, now)
    for key, (channel, text) in act.items():
        r = rec.get(key)
        if not r or r["status"] == "fixed":
            rec[key] = {"key": key, "channel": channel, "text": text, "since": now_s, "last_sent": now_s, "status": "open"}
            send.append((channel, text))
        elif r["last_sent"][:10] < now_s[:10]:
            r["last_sent"] = now_s
            head, _, rest = text.replace("ALARM: ", "", 1).partition("\n")
            send.append((channel, f"Still true since {r['since'][:10]}: {head}\n{rest}"))
    for key, r in rec.items():
        if r["status"] == "open" and key not in act and (not dmg or key == "ledger-damaged"):
            r["status"] = "fixed"
            r["last_sent"] = now_s
            if key.startswith("cost-80-") and any(k.startswith("cost-100-") for k in act):
                continue  # the 80% warning is replaced by the 100% alarm: not "fixed"
            if key == "unscheduled-posts" or key.startswith("unscheduled-post-"):
                continue  # an announcement, not a condition: it is never "fixed"
            head, _, rest = r["text"].replace("ALARM: ", "", 1).partition("\n")
            send.append((r["channel"], f"FIXED (no longer true): {head}\n\nThis problem has gone away by itself. Nothing for you to do."
                         + (f"\n\nThe earlier message said:{rest}" if rest.strip() else "")))
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rec.values())
    if a.test:
        send.append(("whatsapp", msg("This is a test alarm; nothing is wrong",
                                     f"You asked for a test of the alarm road at {now_s}. If you can read this, alarms reach you.",
                                     "A real alarm must reach you the same way, so this proves it does.",
                                     "nothing: it is only a test.", "nothing, except to tell Claude in the project chat that this test arrived.")))
    if a.send_log:
        with open(a.send_log, "a", encoding="utf-8") as f:
            for channel, text in send:
                f.write(f"{now_s}\t{channel}\t{' / '.join(x for x in text.splitlines() if x.strip())}\n")
    for channel, text in send:  # every message goes through the one outbox (_tools/outbox.py)
        O.add(a.root, now, "alarm", channel, text)
    with open(os.path.join(rep, "alarm_checks.log"), "a", encoding="utf-8") as f:
        f.write(f"{now_s}\t{len(act)} true, {len(send)} sent\n")
    for channel, text in send:
        print(f"[{channel}] {text}")
    print(f"alarm check {now_s}: {len(act)} true, {len(send)} sent")


if __name__ == "__main__":
    main()
