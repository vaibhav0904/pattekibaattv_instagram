"""The weekly review's numbers, worked out by script so the agent never counts by hand (host rehearsal, 23 Dec 2026:
the agent counted reels with no 7-day verdict yet and moved a slot that should not have moved).

Usage (from the folder root):
  python -I _tools/slot_count.py --today 2030-01-14 [--since money=2030-01-14 --since ambition=...] [--root <folder>]

Prints:
  - followers gained this week: the newest follower number on or before today, minus the one on or before
    today minus 7 days (data/followers_history.csv);
  - for each slot group (money, ambition, manoj, sonu): its counted reels, oldest first, each marked W (win),
    M (miss) or - (neither), and its last four; under it, each of those four with its views at day 7 and the usual
    reel at its verdict, so the weekly page takes the numbers from here (R08; review 21);
  - the move the fixed rules make (week/PLAN.md "How the split changes"), or "no move".
Rules, from week/PLAN.md: a reel counts once its 7-day verdict exists (ledger `verdict_on` on or before today),
if it was posted since its group's last slot change (--since; default: since the plan began, week/PLAN.md). A win is the verdict band
"above" (1.5 times usual or more). A miss is under 1,500 views at day 7, or under the usual reel at its verdict,
whichever is higher. Gain a slot: 3 wins among the last 4 counted (at least 3 counted). Lose a slot: 4 misses in a
row. At most one move per review. Who receives or gives the slot is named here too: followers per reel over the
last 4 weeks on full-week numbers only, a tie to more such reels, then to the slot changed longer ago (founder, 24 Dec
2026); the agent never picks it by hand. It prints WAITS, and names no group, when even that ties, when the group
losing a slot has only one, and when two groups lose at the same review (the rule does not say which goes first). A
Manoj or Sonu group with no slot of its own on the week page has none to lose or give. Look pairs, follow-ups, trending
and visual-first reels are not slot groups. It only reads.
"""
import argparse
import csv
import datetime as dt
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ledger as L  # noqa: E402

GROUPS = ["money", "ambition", "manoj", "sonu"]


def group(r):
    t = (r.get("test") or "none").strip()
    if t.startswith("persona:"):
        return t.split(":", 1)[1]
    if t not in ("", "none") or r.get("kind") not in ("money", "ambition"):
        return None
    return r["kind"]


def verdict_on(r):
    v = (r.get("verdict_on") or "").strip()
    try:
        return dt.date.fromisoformat(v[:10]) if v else None
    except ValueError:
        return None


def usual_at(rows, day):
    """The usual reel as the scoreboard showed it on that day: reels whose 7-day verdict was in by then."""
    known = [r for r in rows if verdict_on(r) and verdict_on(r) <= day and r.get("views_7d")]
    return L.usual_reel(known)


def result(r, rows):
    if (r.get("verdict") or "").strip() and not L.verdict_form(r["verdict"]):
        sys.exit(f"slot_count: {r['film']}'s verdict cannot be read ({r['verdict'][:60]!r}); no slot moves until it has "
                 "data/COLUMNS.md's form (above/usual)")
    band = (L.verdict_form(r.get("verdict")) or "").split("/")[0]
    v = L.num(r.get("views_7d"))
    u = usual_at(rows, verdict_on(r)) or 0
    if band == "above":
        return "W"
    return "M" if v < max(u, 1500) else "-"


def followers_gained(root, today):
    p = os.path.join(root, "data", "followers_history.csv")
    if not os.path.exists(p):
        return None
    hist = sorted((dt.date.fromisoformat(x["date"][:10]), int(float(x["followers"])))
                  for x in csv.DictReader(open(p, encoding="utf-8")) if x.get("followers"))
    now = [h for h in hist if h[0] <= today]
    before = [h for h in hist if h[0] <= today - dt.timedelta(days=7)]
    if not now or not before:
        return None
    return now[-1], before[-1]


def current_split(root):
    """The split on the latest week page, as {group: slots}: its line "Split this week: 9 money, 3 ambition, 2 tests.",
    else its Plan column counted (`week_page.py build` writes no such line, so on the real pages a group at one slot was
    never seen; review 18): "money (house half of a look pair)" is money, "Sonu (moved 2030-01-28)" is sonu."""
    import re
    d = os.path.join(root, "week", "weeks")
    pages = sorted(f for f in os.listdir(d) if f.endswith(".md")) if os.path.isdir(d) else []
    for f in reversed(pages):
        text = open(os.path.join(d, f), encoding="utf-8").read()
        m = re.search(r"Split this week: ([^\n]+?)\.?\s*$", text, re.M)
        if m:
            return {name.strip().lower(): int(n) for n, name in re.findall(r"(\d+) ([A-Za-z ]+)", m.group(1))}
        out, col = {}, None
        for line in text.splitlines():
            c = [x.strip() for x in line.strip().strip("|").split("|")]
            if line.startswith("| Slot |"):
                col = c.index("Plan") if "Plan" in c else None
            elif col is not None and re.match(r"\| \d{4}-\d\d-\d\d ", line) and len(c) > col:
                k = re.split(r"[ :(]", c[col].lower())[0]
                k = "tests" if k == "test" else k
                out[k] = out.get(k, 0) + 1
        if any(g in out for g in GROUPS):
            return out
    return {}


def per_reel(rows, g, today):
    """(followers per reel, reels) for group g over the last 4 weeks, counting only reels whose follows come from a
    reading at least 7 days after posting, on or before today (founder, 24 Dec 2026: full-week numbers only). Seven
    days are 168 hours to the reading's usual hour, as in ledger.py: a reel of Thu 18:00 read the next Thu 10:00 is
    six days old (review 18)."""
    vals = []
    for r in rows:
        if group(r) != g or not r.get("reading_on") or r.get("follows") in (None, ""):
            continue
        posted = L.parse_time(r["release_at"])
        read = dt.date.fromisoformat(r["reading_on"][:10])
        aged = dt.datetime.combine(read, dt.time(L.DEFAULT_READING_HOUR)) - posted >= dt.timedelta(hours=168)
        if posted.date() < today - dt.timedelta(days=28) or read > today or not aged:
            continue
        vals.append(L.num(r["follows"]))
    return (sum(vals) / len(vals), len(vals)) if vals else (None, 0)


def plan_start(root):
    """The day the plan began (week/PLAN.md, "**The plan began:** 24 Dec 2026"): a group's count starts there when its
    slots never changed (review 19: reels of the old system were counted), or None when the page does not say."""
    import re
    p = os.path.join(root, "week", "PLAN.md")
    m = re.search(r"\*\*The plan began:\*\* (\d{1,2} \w{3} \d{4})", open(p, encoding="utf-8").read()) if os.path.exists(p) else None
    return dt.datetime.strptime(m.group(1), "%d %b %Y").date() if m else None


def pick(rows, today, since, among, most=True):
    """The group that receives (most=True) or gives (most=False) a slot by week/PLAN.md: followers per reel over 4 weeks
    on full-week numbers; a tie goes to the group with more such reels, then to the one whose slot changed longer ago
    (founder, 24 Dec 2026). (group, why), or (None, why) when no group has a full-week reel or the tie still stands."""
    scored = [(g, *per_reel(rows, g, today)) for g in among]
    scored = [x for x in scored if x[1] is not None]
    if not scored:
        return None, "no group has a reel with full-week numbers in the last 4 weeks: the founder decides at the desk"
    far = dt.date(1900, 1, 1)
    key = lambda x: ((x[1] if most else -x[1]), x[2], -(since.get(x[0], far)).toordinal())  # noqa: E731
    scored.sort(key=key, reverse=True)
    why = ", ".join(f"{g} {v:.1f} from {n} reel{'s' if n != 1 else ''}" for g, v, n in scored)
    if len(scored) > 1 and key(scored[0]) == key(scored[1]):
        return None, f"a tie that the rule cannot break ({why}): the founder decides at the desk"
    return scored[0][0], f"followers per reel over 4 weeks, full-week numbers: {why}"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--today", required=True)
    ap.add_argument("--since", action="append", default=[], help="group=YYYY-MM-DD, its last slot change")
    a = ap.parse_args(argv)
    today = dt.date.fromisoformat(a.today)
    since = {}
    for s in a.since:
        g, d = s.split("=", 1)
        since[g.strip()] = dt.date.fromisoformat(d.strip())
    rows = [r for r in L.Ledger(a.root).rows if r.get("release_at") and r.get("status") != "dropped"]

    fg = followers_gained(a.root, today)
    if fg:
        (d1, f1), (d0, f0) = fg
        print(f"followers gained: {f1 - f0} ({f0} on {d0} to {f1} on {d1})")
    else:
        print("followers gained: not known (no follower numbers a week apart)")

    counted, views, start = {g: [] for g in GROUPS}, {}, plan_start(a.root)
    for r in sorted(rows, key=lambda r: r["release_at"]):
        g = group(r)
        vo = verdict_on(r)
        if g is None or vo is None or vo > today:
            continue
        if since.get(g, start) and dt.date.fromisoformat(r["release_at"][:10]) < since.get(g, start):
            continue
        counted.setdefault(g, []).append((r["film"], result(r, rows)))
        views[r["film"]] = (L.num(r.get("views_7d")), usual_at(rows, vo))
    for g in GROUPS:
        L4 = counted[g][-4:]
        print(f"{g}: {len(counted[g])} counted; last 4: " + (" ".join(f"{f}{x}" for f, x in L4) or "none"))
        if L4:
            print("  views at day 7: " + ", ".join(
                f"{f} {views[f][0]:,.0f} ({dict(W='win', M='miss').get(x, 'neither')}; usual then "
                + (f"{views[f][1]:,.0f})" if views[f][1] else "not known)") for f, x in L4))
    gains = [g for g in GROUPS if len(counted[g]) >= 3 and sum(x == "W" for _, x in counted[g][-4:]) >= 3]
    losses = [g for g in GROUPS if len(counted[g]) >= 4 and all(x == "M" for _, x in counted[g][-4:])]
    split = current_split(a.root)
    slots = lambda g: split.get(g, 0) if split else 2  # noqa: E731  (no week page yet: nothing is known to be at one)
    for g in [g for g in losses if slots(g) < 1]:
        print(f"{g}: four misses in a row, but it has no slot of its own to lose")
        losses.remove(g)
    below_one = lambda g: (f"WAITS for the founder's yes at the desk: {g} has 1 slot, so losing one would take it "  # noqa: E731
                           "below one. Keep the split as it is; ask in the next ping.")
    if len(losses) > 1:  # week/PLAN.md: one slot moves per review; it does not say which of two losing groups goes first
        print(f"move: {' and '.join(losses)} each qualify to lose a slot, and only one slot moves per review; WAITS for "
              "the founder's yes at the desk on which group gives it")
        return
    if gains:
        gainer = gains[0]
        if len(gains) > 1:
            gainer, why = pick(rows, today, since, gains, most=True)
            print(f"two groups qualify to gain ({', '.join(gains)}): {gainer or 'none chosen'}; {why}")
            if not gainer:
                print("move: WAITS for the founder's yes at the desk")
                return
        donor = losses[0] if losses else None
        if not donor:
            donor, why = pick(rows, today, since, [g for g in GROUPS if g != gainer and slots(g) >= 1], most=False)
            print(f"giver: {why}")
        if not donor:
            print(f"move: {gainer} gains a slot; WAITS for the founder's yes at the desk on which group gives it")
            return
        print(f"move: {gainer} gains a slot, from {donor}")
        if slots(donor) <= 1:  # week/PLAN.md: no group goes below one slot without the founder's yes
            print(below_one(donor))
    elif losses:
        to, why = pick(rows, today, since, [g for g in GROUPS if g != losses[0]], most=True)
        print(f"receiver: {why}")
        print(f"move: {losses[0]} loses a slot, to {to}" if to else
              f"move: {losses[0]} loses a slot; WAITS for the founder's yes at the desk on which group gets it")
        if slots(losses[0]) <= 1:
            print(below_one(losses[0]))
    else:
        print("move: no move")


if __name__ == "__main__":
    main()
