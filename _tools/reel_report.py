"""The morning email of reel numbers, in plain words (reports/PLAIN.md): the page, then every reel of the last 14 days.

Usage: python -I _tools/reel_report.py [--root <folder>] [--today YYYY-MM-DD] [--days 14] [--outbox]

Last updated: 23 Dec 2026 · first version (founder: "I thought I would get some data related to my videos")

Reads only: data/ledger.csv (titles, film numbers, posting times), the two newest pulls in data/pulls/, and
data/followers_history.csv. Every number is counted here, never by the AI. Without --outbox it prints the email;
with --outbox it adds it to the outbox as one email row (kind summary), which the sender sends with the rest.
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
import ledger as L  # noqa: E402

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))


def n(v):
    return f"{v:,.0f}"


def judge(ratio):
    if ratio >= 3:
        return "a hit"
    if ratio >= 1.5:
        return "well above normal"
    if ratio >= 0.75:
        return "about normal"
    if ratio >= 0.4:
        return "below normal"
    return "far below normal"


def build(root, today, days=14):
    led = L.Ledger(root)
    by_id = {r["instagram_id"]: r for r in led.rows if r["instagram_id"]}
    posted = [r for r in led.rows if r["status"] in ("confirmed", "released") and r["release_at"]]
    usual = L.usual_reel(posted)
    pulls = L.load_pulls(root, today)
    if not pulls:
        return None, "reel_report: no pull yet, nothing to report"
    t_now, now_rows, _ = pulls[-1]
    if t_now.date() != today:
        # yesterday's numbers again would look like today's; the failed-pull alarm tells him instead (case U-J6)
        return None, f"reel_report: no good pull on {today:%d %b} (the newest is {t_now:%d %b}), so no reel email"
    prev = pulls[-2] if len(pulls) > 1 else None
    out = []

    # the page
    hist = []
    fh = os.path.join(root, "data", "followers_history.csv")
    if os.path.exists(fh):
        hist = sorted((dt.date.fromisoformat(r["date"]), int(float(r["followers"])))
                      for r in csv.DictReader(open(fh, encoding="utf-8")) if r.get("followers"))
        hist = [h for h in hist if h[0] <= today]
    out.append("YOUR PAGE")
    if hist:
        d, f = hist[-1]
        line = f"Followers: {f}"
        bits = []
        before = [h for h in hist if h[0] < d]
        if before:
            bits.append(f"{f - before[-1][1]:+d} since {before[-1][0]:%a %d %b}")
        week = [h for h in hist if h[0] <= d - dt.timedelta(days=7)]
        if week:
            # the nearest count at least 7 days old: some days have none, so the day itself is named (25 Dec 2026)
            bits.append(f"{f - week[-1][1]:+d} since {week[-1][0]:%a %d %b}")
        out.append(line + (f" ({', '.join(bits)})." if bits else "."))
    total = sum(L.num(x.get("views")) for x in now_rows.values())
    out.append(f"All your reels together: {n(total)} views, across {len(now_rows)} posts.")
    if usual:
        out.append(f"A normal reel of ours gets about {n(usual)} views in its first week (the middle of our last 28 reels). "
                   "Every reel below is compared to that.")
    out.append(f"Numbers from Instagram at {t_now:%a %d %b, %H:%M}"
               + (f"; \"since the last numbers\" means since {prev[0]:%a %d %b, %H:%M}." if prev else "."))
    out.append("")

    # the reels of the last `days` days, newest first: the last 7 days in full, the days before in one line each
    recent = []
    for ig, x in now_rows.items():
        p = (x.get("posted_ist") or "")[:16]
        if not p:
            continue
        pt = dt.datetime.strptime(p, "%Y-%m-%d %H:%M")
        if (today - pt.date()).days <= days:
            recent.append((pt, ig, x))
    recent.sort(reverse=True)
    full = [z for z in recent if (t_now.date() - z[0].date()).days <= 7]
    short = [z for z in recent if (t_now.date() - z[0].date()).days > 7]
    out.append(f"YOUR REELS FROM THE LAST 7 DAYS: {len(full)} reels, newest first")
    if any(by_id.get(ig) is None for _, ig, _ in full):
        out.append("\"Old system\" means the old reel system on your computer, which still posts by itself. This system did "
                   "not make those reels, so it has no title for them.")
    out.append("")
    week_done, young = [], []
    for pt, ig, x in full:
        r = by_id.get(ig)
        age_d = (t_now.date() - pt.date()).days
        v = L.num(x.get("views"))
        out.append(f"{r['film']} · {r['title']}" if r else f"Untitled reel from the old system, {pt:%a %d %b}")
        ago = "today" if age_d == 0 else "yesterday" if age_d == 1 else f"{age_d} days ago"
        out.append(f"Posted: {pt:%a %d %b, %H:%M} ({ago})")
        line = f"Views: {n(v)}"
        if prev and ig in prev[1]:
            line += f" ({v - L.num(prev[1][ig].get('views')):+,.0f} since the last numbers)"
        elif prev:
            line += " (new since the last numbers)"
        out.append(line)
        if usual:
            short_name = r["film"] if r else f"the old system's reel of {pt:%d %b}"
            if r and r.get("views_7d"):
                ratio = L.num(r["views_7d"]) / usual
                out.append(f"First week: {n(L.num(r['views_7d']))} views, {ratio:.1f} times a normal reel: {judge(ratio)}.")
                week_done.append((ratio, short_name))
            else:
                ratio = v / usual
                left = max(7 - age_d, 0)
                days_left = f"with {left} day{'s' if left != 1 else ''} of its first week left" if left else "its first week ends today"
                if ratio >= 1:
                    out.append(f"Already {ratio:.1f} times what a normal reel gets in its whole first week, {days_left}: "
                               f"{'a hit' if ratio >= 3 else 'doing well'}.")
                else:
                    out.append(f"So far {ratio * 100:.0f}% of what a normal reel gets in its first week, {days_left}.")
                young.append((ratio, short_name))
        skip = x.get("reels_skip_rate")
        watch = L.num(x.get("ig_reels_avg_watch_time")) / 1000
        length = L.num(r.get("length_s")) if r else 0
        bits = []
        if skip not in (None, ""):
            bits.append(f"{L.num(skip):.0f}% of viewers swiped away in the first seconds")
        if watch:
            bits.append(f"on average people watched {watch:.0f} seconds" + (f" of {length:.0f}" if length else ""))
        if bits:
            out.append(bits[0][0].upper() + bits[0][1:] + ("; " + "; ".join(bits[1:]) if bits[1:] else "") + ".")
        out.append(f"Likes {n(L.num(x.get('likes')))} · comments {n(L.num(x.get('comments')))} · "
                   f"shares {n(L.num(x.get('shares')))} · saves {n(L.num(x.get('saved')))}")
        if r and r.get("follows"):
            out.append(f"New followers from this reel (read by hand on {r.get('reading_on') or 'an earlier day'}): {r['follows']}")
        if x.get("permalink"):
            out.append(x["permalink"])
        out.append("")

    if short:
        out.append(f"THE 7 DAYS BEFORE THAT: {len(short)} reels, first-week views")
        for pt, ig, x in short:
            r = by_id.get(ig)
            v7 = L.num(r["views_7d"]) if r and r.get("views_7d") else L.num(x.get("views"))
            name = f"{r['film']} · {r['title'][:45]}" if r else f"untitled, old system ({pt:%d %b})"
            ratio = v7 / usual if usual else 0
            out.append(f"- {pt:%d %b} {name}: {n(v7)} ({ratio:.1f} times normal, {judge(ratio)})" if usual else f"- {pt:%d %b} {name}: {n(v7)}")
            week_done.append((ratio, r["film"] if r else f"the old system's reel of {pt:%d %b}"))
        out.append("")

    if week_done or young:
        out.append("IN SHORT")
        if week_done:
            week_done.sort(reverse=True)
            hits = [f for q, f in week_done if q >= 3]
            out.append(f"Of the {len(week_done)} reels with a full first week: {len(hits)} hit{'s' if len(hits) != 1 else ''} "
                       f"(3 times normal or more{': ' + ', '.join(hits) if hits else ''}); best {week_done[0][1]} "
                       f"({week_done[0][0]:.1f} times), weakest {week_done[-1][1]} ({week_done[-1][0]:.1f} times).")
        if young:
            young.sort(reverse=True)
            out.append(f"Of the {len(young)} newer reels, still in their first week: doing best so far {young[0][1]} "
                       f"({young[0][0]:.1f} times a normal week already).")
        out.append("")
    out.append("What you need to do: nothing. This is for your information; it comes every morning after Instagram's numbers arrive.")
    out.append("Instagram does not tell this system how many followers each reel brought. That number appears only where it "
               "was read by hand, so it is missing for most reels.")
    subject = f"Your reels this morning, {today:%a %d %b}: {hist[-1][1] if hist else '?'} followers"
    return subject, "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--today")
    ap.add_argument("--days", type=int, default=14)
    ap.add_argument("--outbox", action="store_true")
    ap.add_argument("--now", help="YYYY-MM-DD HH:MM, the outbox row's time (host_run.sh passes its own; default now)")
    a = ap.parse_args()
    today = dt.date.fromisoformat(a.today) if a.today else dt.datetime.now(IST).date()
    subject, body = build(a.root, today, a.days)
    if subject is None:
        print(body)
        return 0
    if a.outbox:
        import outbox as O
        now = (dt.datetime.strptime(a.now, "%Y-%m-%d %H:%M") if a.now
               else dt.datetime.now(IST).replace(tzinfo=None, second=0, microsecond=0))
        rid = O.add(a.root, now, "summary", "email", f"{subject}\n\n{body}")
        print(f"reel_report: added {rid}")
    else:
        print(subject)
        print()
        print(body)
    return 0


if __name__ == "__main__":
    sys.exit(main())
