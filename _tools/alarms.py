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

FIELDS = ["key", "channel", "text", "since", "last_sent", "status"]


def active(root, now):
    """{key: (channel, text)} for every alarm true now."""
    out = {}
    day = now.date().isoformat()
    pulls = os.path.join(root, "data", "pulls")
    # 103b: the 08:00 pull failed
    if now.time() >= dt.time(8, 30):
        failed = os.path.join(pulls, f"FAILED-{day}.txt")
        if os.path.exists(failed) or not os.path.isdir(os.path.join(pulls, day)):
            why = open(failed, encoding="utf-8").read().strip()[:320] if os.path.exists(failed) else "no pull folder for today"
            hint = "" if "token" in why or "column" in why else " You can check the token on the host."
            out["pull-failed"] = ("whatsapp", f"ALARM: the 08:00 Instagram pull of {day} failed ({why}). No numbers are "
                                         "guessed; the next pull fills them in." + hint)
    # 103h: numbers that look wrong
    media = os.path.join(pulls, day, "instagram_media.csv")
    if os.path.exists(media):
        rows = list(csv.DictReader(open(media, encoding="utf-8")))
        if rows and "views" in rows[0] and all(L.num(r.get("views")) in (0, None) for r in rows):
            out[f"zero-views-{day}"] = ("whatsapp", "ALARM: today's pull has every reel at 0 views. Nothing is filled "
                                        "from it; it is kept for a look.")
    fh = os.path.join(root, "data", "followers_history.csv")
    if os.path.exists(fh):
        h = [r for r in csv.DictReader(open(fh, encoding="utf-8")) if r.get("followers")]
        if len(h) >= 2 and h[-1]["date"] == day:
            a, b = L.num(h[-2]["followers"]), L.num(h[-1]["followers"])
            if a and b is not None and b < a * 0.95:
                out[f"followers-drop-{day}"] = ("whatsapp", f"ALARM: followers fell from {a:.0f} to {b:.0f} in a day (over 5%).")
    # 103d: the API version Meta retires (case R67): the host sets IG_API_RETIRES_ON from Meta's changelog
    ret = os.environ.get("IG_API_RETIRES_ON")
    if ret:
        import pull_instagram as P
        ver = P.GRAPH.rsplit("/", 1)[-1]
        left = (dt.date.fromisoformat(ret) - now.date()).days
        if left <= 90:
            out["api-version"] = ("whatsapp", f"ALARM: the Instagram API {ver} that the pull uses is retired on {ret} "
                                  f"({left} days). Move _tools/pull_instagram.py to the next version before then, by a pull request.")
    # 103c: the token
    exp = os.environ.get("IG_TOKEN_EXPIRES_ON")
    if exp:
        left = (dt.date.fromisoformat(exp) - now.date()).days
        if left <= 10:
            out["token-expiry"] = ("whatsapp", f"ALARM: the Instagram token {'expired' if left < 0 else 'expires today' if left == 0 else f'expires in {left} days'} "
                                   f"({exp}). Renew it in the host's private settings.")
    # 103f, 103g: reels waiting for a yes; the shelf
    items, st = D.waiting(root)
    led = L.Ledger(root)
    for w in items:
        if not w["due"] or L.parse_time(w["slot"]) <= now:
            continue
        if now >= w["due"]:
            spare = [r["film"] for r in led.rows if r.get("status") == "shelf" and r["film"] != w["film"]
                     and r["film"] in st["films"] and st["films"][r["film"]]["yes"]]
            fill = ("an approved reel from the shelf takes it (week/SWAP.md)" if spare else
                    "no approved reel is on the shelf, so the slot stays empty unless you approve one at the desk")
            out[f"no-yes-passed-{w['film']}"] = ("whatsapp", f"ALARM: {w['film']} has no yes and its deadline "
                                                 f"({w['due']:%a %d %b %H:%M}) has passed; for its slot {w['slot']}, {fill}.")
        elif now >= w["due"] - dt.timedelta(hours=2):
            out[f"no-yes-{w['film']}"] = ("whatsapp", f"ALARM: {w['film']} has no yes; its deadline is {w['due']:%a %d %b %H:%M}. "
                                          "Give it at the desk on your computer.")
    approved_shelf = [r["film"] for r in led.rows if r["film"] in st["films"] and st["films"][r["film"]]["yes"]
                      and (r["status"] == "shelf" or (r["status"] == "scheduled" and r["release_at"]
                                                      and L.parse_time(r["release_at"]) > now))]
    if len(approved_shelf) < 4:
        out["shelf-low"] = ("ping", f"The shelf has {len(approved_shelf)} approved reel(s), under 4.")
    # 103k: the folder check
    r = subprocess.run([sys.executable, "-X", "utf8", "-I", "-B", os.path.join(root, "_tools", "check_folder.py"),
                        "--root", root], capture_output=True, text=True)
    if r.returncode != 0:
        out["folder-check"] = ("nightly", "The folder check failed: " + "; ".join(r.stdout.strip().splitlines()[:2])[:200])
    # 103l: cost
    cp = os.path.join(root, "reports", "costs.csv")
    if os.path.exists(cp):
        # The limit is what the founder has approved (REQ-109, founder 22 Dec): 0 until he approves a spend.
        limit = float(os.environ.get("COST_LIMIT_USD", "0"))
        spent = round(sum(float(x["usd"]) for x in csv.DictReader(open(cp, encoding="utf-8")) if x["when"][:7] == day[:7]), 2)
        if limit <= 0 and spent > 0:
            out[f"cost-unapproved-{day[:7]}"] = ("whatsapp", f"ALARM: {spent:.2f} was spent this month and no spend is approved. Nothing that costs money runs without your yes at the desk.")
        for pct in (100, 80) if limit > 0 else ():
            if spent >= round(limit * pct / 100, 2):
                out[f"cost-{pct}-{day[:7]}"] = ("whatsapp", f"ALARM: this month's cost is {spent:.2f} of {limit:.2f} ({pct}% reached).")
                break
    # 103o: a post this system did not schedule
    if os.path.exists(media):
        ids = {x["instagram_id"] for x in led.rows if x["instagram_id"]}
        sched = {x["release_at"] for x in led.rows if x["release_at"]}
        for m in csv.DictReader(open(media, encoding="utf-8")):
            mid = m.get("ig_id") or m.get("id") or ""
            when = (m.get("posted_ist") or m.get("timestamp") or "")[:16]
            if mid and mid not in ids and when not in sched:
                out[f"unscheduled-post-{mid}"] = ("whatsapp", f"ALARM: a post at {when or 'an unknown time'} (id {mid}) was not "
                                                  "scheduled by this system. If the old folder's jobs still post, stop them.")
    # 103p: a computer job failed; the computer silent
    last_fail = {}
    for e in st["failed"]:
        last_fail[e["film"]] = e
    for f, e in last_fail.items():
        good = st["films"].get(f, {}).get("last_good")
        if not (good and (good["at"], good["id"]) > (e["at"], e["id"])):
            d = e.get("detail")
            out[f"failed-{f}"] = ("whatsapp", f"ALARM: on the computer, {e.get('by') or 'a job'} failed for {f} at {e['at']}: "
                                  f"{json.dumps(d, ensure_ascii=False) if isinstance(d, dict) else d}.")
    last = st["last_computer_at"]
    if items and last and now - L.parse_time(last) >= dt.timedelta(days=3):
        out["computer-silent"] = ("whatsapp", f"ALARM: the computer has pushed nothing since {last} (3 days or more) and "
                                  f"{', '.join(w['film'] for w in items)} wait(s) at the desk.")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--now")
    ap.add_argument("--send-log")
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
        act = {"ledger-damaged": ("whatsapp", "ALARM: the ledger is damaged, so no job that writes runs until it is "
                                  "mended: " + "; ".join(dmg) + f". Last good commit of data/ledger.csv: "
                                  f"{L.last_good_commit(a.root)}. The day's pull is still saved in data/pulls/.")}
    else:
        act = active(a.root, now)
    for key, (channel, text) in act.items():
        r = rec.get(key)
        if not r or r["status"] == "fixed":
            rec[key] = {"key": key, "channel": channel, "text": text, "since": now_s, "last_sent": now_s, "status": "open"}
            send.append((channel, text))
        elif r["last_sent"][:10] < now_s[:10]:
            r["last_sent"] = now_s
            send.append((channel, f"ALARM (still true since {r['since']}): " + text.replace("ALARM: ", "", 1)))
    for key, r in rec.items():
        if r["status"] == "open" and key not in act and (not dmg or key == "ledger-damaged"):
            r["status"] = "fixed"
            r["last_sent"] = now_s
            send.append((r["channel"], f"FIXED (no longer true): {r['text'].replace('ALARM: ', '')}"))
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rec.values())
    if a.send_log:
        with open(a.send_log, "a", encoding="utf-8") as f:
            for channel, text in send:
                f.write(f"{now_s}\t{channel}\t{text}\n")
    for channel, text in send:  # every message goes through the one outbox (_tools/outbox.py)
        O.add(a.root, now, "alarm", channel, text)
    with open(os.path.join(rep, "alarm_checks.log"), "a", encoding="utf-8") as f:
        f.write(f"{now_s}\t{len(act)} true, {len(send)} sent\n")
    for channel, text in send:
        print(f"[{channel}] {text}")
    print(f"alarm check {now_s}: {len(act)} true, {len(send)} sent")


if __name__ == "__main__":
    main()
