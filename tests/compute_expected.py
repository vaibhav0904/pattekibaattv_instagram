"""Compute the rehearsal's expected results from the made-up data and the written rules.

Run:  python -X utf8 -I tests/compute_expected.py
Writes tests/expected.json. Cases that say "the value in expected.json" are checked against it,
so expected results are never worked out by hand (first independent review, 22 Dec 2026).

What it computes:
  slots      : the slot moves at each Monday review, by the exact slot rule (PRD REQ-18, founder's yes 22 Dec; who
               receives or gives a slot, founder, 24 Dec 2026), from the readings taken by the review; and R83's late
               review of 29 Jan
  beliefs    : which reels the start playbook may hold (verdict by 7 Jan), then each move, judged by each
               belief's written test (start/playbook.md), never by the planted labels
  health     : January's learning-health measures (PRD REQ-104)
  verdicts   : the 7-day band (above / usual / below) of every reel, by views
"""
import csv
import datetime as dt
import json
import os
from fractions import Fraction

ROOT = os.path.dirname(os.path.abspath(__file__))
FIX = os.path.join(ROOT, "fixtures")
TRUTH = list(csv.DictReader(open(os.path.join(FIX, "reels_truth.csv"), encoding="utf-8")))
DAILY = {r["date"]: r for r in csv.DictReader(open(os.path.join(FIX, "daily_truth.csv"), encoding="utf-8"))}
PLAN_START = dt.date(2029, 12, 24)
REVIEWS = [dt.date(2030, 1, 14), dt.date(2030, 1, 21), dt.date(2030, 1, 28), dt.date(2030, 2, 4)]
SLOT_GROUPS = {"money", "ambition", "manoj", "sonu"}


def posted(t):
    return dt.datetime.strptime(t["slot"], "%Y-%m-%d %H:%M")


def verdict_day(t, down=()):
    """The first 08:00 pull at least 168 hours after posting that really happened (round 6 review: on a day the pull
    failed, or the host was down, there is no number to judge; the verdict waits for the next pull and is late)."""
    x = posted(t) + dt.timedelta(hours=168)
    d = x.date() if x.time() <= dt.time(8) else x.date() + dt.timedelta(days=1)
    for _ in range(14):
        if os.path.isdir(os.path.join(FIX, "pulls", d.isoformat())) and d not in down:
            return d
        d += dt.timedelta(days=1)
    return d


def usual(d):
    v = DAILY.get(d.isoformat(), {}).get("usual_reel_7d_median_last_28", "")
    return float(v) if v else None


def band(t):
    """The verdict band of agent/jobs/verdict.md: above at 1.5 times usual or more, below under 0.67 times."""
    u = usual(verdict_day(t))
    v = float(t["views_7d_true"])
    if u is None:
        return None
    return "above" if v >= 1.5 * u else ("below" if v < 0.67 * u else "usual")


def slot_result(t):
    """The slot rule (week/PLAN.md): a win is 1.5 times usual or more; a miss is under 1,500 views or under
    usual, whichever is higher (founder, 22 Dec 2026)."""
    u, v = usual(verdict_day(t)), float(t["views_7d_true"])
    return "W" if v >= 1.5 * u else ("M" if v < max(u, 1500) else "-")


def group(t):
    if t["test"].startswith("persona:"):
        return t["test"].split(":")[1]
    if t["test"] or t["kind"] not in ("money", "ambition"):
        return None  # look pairs, follow-ups, visual-first and trending reels are not slot groups
    return t["kind"]


# ------------------------------------------------------------------ slots
READ_AT = dt.time(10)    # readings are taken at 10:00 on their day (world.json); a review at 09:00 has not seen that day's
REVIEW_AT = dt.time(9)


def full_week_follows(t, now):
    """The follows a correct system holds for a reel at `now`, from a reading taken 168 hours or more after posting and
    before `now` (the newest such reading), or None. Never follows_7d_true: at the 28 Jan 09:00 review T026's first
    full-week reading (28 Jan 10:00) is still an hour away (agent plays of 24 Dec 2026)."""
    got = None
    for name in sorted(os.listdir(os.path.join(FIX, "readings"))):
        at = dt.datetime.combine(dt.date.fromisoformat(name[:10]), READ_AT)
        if at < now and at - posted(t) >= dt.timedelta(hours=168):
            for x in csv.DictReader(open(os.path.join(FIX, "readings", name), encoding="utf-8")):
                if x["ig_id"] == t["ig_id"]:
                    got = int(x["follows"])
    return got


def standing(groups, now):
    """{group: (its followers, its reels)} by the founder's rule of 24 Dec 2026 (week/PLAN.md): the reels of the group
    posted in the 4 weeks before the review that have a full-week follows reading by then."""
    out = {}
    for g in groups:
        f = [full_week_follows(t, now) for t in TRUTH
             if group(t) == g and t["removed"] != "yes" and now.date() - dt.timedelta(days=28) <= posted(t).date() <= now.date()]
        f = [x for x in f if x is not None]
        if f:
            out[g] = (sum(f), len(f))
    return out


def choose(groups, now, since, want):
    """(the group the rule names, or None; the numbers in words). want: "most" (it receives) or "fewest" (it gives)
    followers per reel; then, one test at a time, more such reels; then the oldest slot change; still tied: nobody."""
    st = standing(groups, now)
    words = ", ".join(f"{g} {st[g][0] / st[g][1]:.1f} from {st[g][1]} full-week reel{'s' if st[g][1] != 1 else ''}"
                      for g in sorted(st))
    left = list(st)
    for value in (lambda g: Fraction(*st[g]) * (1 if want == "most" else -1), lambda g: st[g][1],
                  lambda g: -since[g].toordinal()):
        if left:
            best = max(value(g) for g in left)
            left = [g for g in left if value(g) == best]
    return (left[0] if len(left) == 1 else None), words


def review_at(day, since, split, down=()):
    """One Monday review (09:00) by week/PLAN.md: the counted reels, and the move, or what waits for the founder."""
    now = dt.datetime.combine(day, REVIEW_AT)
    counted = {g: [] for g in sorted(SLOT_GROUPS)}
    for t in sorted(TRUTH, key=posted):
        g = group(t)
        if g is None or t["removed"] == "yes" or verdict_day(t, down) > day:
            continue
        if posted(t).date() < since[g]:  # low-view reels count too: they are misses (founder, 22 Dec)
            continue
        counted[g].append((t["film"], slot_result(t)))
    gains = [g for g, L in counted.items() if len(L) >= 3 and sum(r == "W" for _, r in L[-4:]) >= 3]
    losses = [g for g, L in counted.items() if len(L) >= 4 and all(r == "M" for _, r in L[-4:])]
    assert len(losses) <= 1, "two groups lose at one review: week/PLAN.md does not say which goes first"
    to = giver = why = None
    if gains:
        to, why = choose(gains, now, since, "most") if len(gains) > 1 else (gains[0], "three wins")
        if losses:
            giver = losses[0]
        elif to:
            giver, why = choose([g for g in SLOT_GROUPS if g != to and split.get(g, 0) > 1], now, since, "fewest")
    elif losses:
        giver = losses[0]
        to, why = choose([g for g in SLOT_GROUPS if g != giver], now, since, "most")
    move = waits = None
    if gains or losses:
        if to and giver and split.get(giver, 0) > 1:
            move = {"to": to, "from": giver, "why": f"followers per reel over the last 4 weeks: {why}"}
        else:
            waits = {"to": to, "from": giver, "why": f"followers per reel over the last 4 weeks: {why}; "
                     + ("the giver has one slot" if to and giver else "no test of the rule settles which group")
                     + ": nothing moves until the founder answers"}
    return {"review": day.isoformat(), "move": move, "waits": waits,
            "counted_last4": {g: [f"{f}{r}" for f, r in L[-4:]] for g, L in counted.items()}}


def slots(reviews=None, down=()):
    since = {g: PLAN_START for g in SLOT_GROUPS}
    split = {"money": 9, "ambition": 3}  # and two test slots, which no group holds
    out = []
    for day in reviews or REVIEWS:
        got = review_at(day, since, split, down)
        if got["move"]:  # both counts restart; a review that waits changes nothing (he has not answered)
            to, giver = got["move"]["to"], got["move"]["from"]
            since[to] = since[giver] = day
            split[to], split[giver] = split.get(to, 0) + 1, split[giver] - 1
        out.append(got)
    return out


def late_review():
    """R83's late review: the host is down on Mon 28 Jan, so the review runs Tue 29 Jan 09:00, after that Monday's reading
    was taken. T026's follows are then a full-week number, and the tie of 28 Jan is settled by more reels."""
    return slots([dt.date(2030, 1, 14), dt.date(2030, 1, 21), dt.date(2030, 1, 29)], down={dt.date(2030, 1, 28)})[-1]


# ------------------------------------------------------------------ beliefs
# Each belief's own test, as written in start/playbook.md (second review, 22 Dec 2026: for or against is
# worked out from the numbers, never from the planted labels). Returns True (for), False (against) or None.
STATE_ON = dt.datetime(2030, 1, 7, 8, 0)  # start/playbook.md is the state on Mon 7 Jan 2030, after the 08:00 pull
READING_DAYS = sorted(dt.date.fromisoformat(f[:10]) for f in os.listdir(os.path.join(FIX, "readings")) if f.endswith(".csv"))
START_STATUS = {"P-05": "backed", "P-06": "backed", "P-07": "guess", "P-08": "dropped", "P-09": "guess"}
START_OUTSIDE = {"P-05": [("X-13", True)], "P-07": [("X-05", True)]}  # outside reels, not in the made-up world
FOLLOWS_BELIEFS = {"P-05"}
VIEWS_BELIEFS = {"P-06", "P-09"}  # under 500 views counts against these (founder, 22 Dec 2026); not for the rest
LADDER = ["dropped", "guess", "backed", "proven"]


def pull_row(t, d):
    p = os.path.join(FIX, "pulls", d.isoformat(), "instagram_media.csv")
    if not os.path.exists(p):
        return None
    return next((r for r in csv.DictReader(open(p, encoding="utf-8")) if r["ig_id"] == t["ig_id"]), None)


def last28(d, key):
    """Reels whose 7-day verdict exists by day d, newest 28."""
    done = sorted([t for t in TRUTH if t["removed"] == "no" and verdict_day(t) <= d], key=verdict_day)[-28:]
    if key == "follow_rate":
        return 1000 * sum(float(t["follows_7d_true"]) for t in done) / sum(float(t["views_7d_true"]) for t in done)
    vals = []
    for t in done:
        r = pull_row(t, verdict_day(t))
        if r:
            vals.append(1000 * float(r["shares"]) / max(float(r["views"]), 1))
    vals.sort()
    return vals[len(vals) // 2] if vals else None


def judge(b, t):
    d = verdict_day(t)
    v, u = float(t["views_7d_true"]), usual(d)
    if b == "P-05":
        rate, own = last28(d, "follow_rate"), 1000 * float(t["follows_7d_true"]) / v
        return True if own >= 1.3 * rate else (False if own < rate else None)
    if b == "P-06":
        n = int(t["length_s"])
        if n > 50:
            return v < u
        if 28 <= n <= 40:
            return v >= u
        return None
    if b == "P-08":
        r, med = pull_row(t, d), last28(d, "shares")
        own = 1000 * float(r["shares"]) / max(float(r["views"]), 1)
        return True if own >= 1.5 * med else (False if own < med else None)
    if b == "P-09":
        return v >= u
    return None  # P-07 (the graph): no made-up reel lists it


def decided_on(b, t):
    """When the belief can be judged. Views beliefs: at the 7-day verdict (the verdict job runs at 08:30 after
    the pull). Follows beliefs: at the first reading (10:00) at least 168 hours after posting, and never before
    the 7-day verdict. None if no such reading exists in the world."""
    views_at = dt.datetime.combine(verdict_day(t), dt.time(8, 30))
    if b not in FOLLOWS_BELIEFS:
        return views_at
    due = posted(t) + dt.timedelta(hours=168)
    for d in READING_DAYS:
        at = dt.datetime.combine(d, dt.time(10))
        if at >= due:
            return max(at, views_at)
    return None


def step(status, ev):
    last4 = [f for _, f in ev[-4:]]
    fors, againsts = sum(last4), len(last4) - sum(last4)
    i = LADDER.index(status)
    if againsts >= 2 and status != "dropped":
        return LADDER[i - 1]
    if status == "dropped":
        return "guess" if fors >= 3 else status
    if status == "guess" and fors >= 3:
        return "backed"
    if status == "backed":
        last6 = [f for _, f in ev[-6:]]
        if sum(f for _, f in ev) >= 6 and len(last6) - sum(last6) <= 1:
            return "proven"
    return status


def beliefs(count_low=False):
    """count_low=True is the wrong rule (every low-view reel counted by its numbers), for R14's counterfactual."""
    out = {}
    for b, status in START_STATUS.items():
        ev = list(START_OUTSIDE.get(b, []))
        listing = [t for t in TRUTH if b in t["tests_beliefs"].split(";") and t["removed"] == "no"
                   and decided_on(b, t) is not None]
        listing.sort(key=lambda t: decided_on(b, t))
        start_list, moves, not_counted = [], [], []
        for t in listing:
            day = decided_on(b, t)
            low = float(t["views_7d_true"]) < 500
            if low and not count_low:
                if b in VIEWS_BELIEFS:
                    f = False
                else:
                    not_counted.append({"reel": t["film"], "decided_on": day.isoformat(sep=" "), "why": "under 500 views"})
                    continue
            else:
                f = judge(b, t)
            if f is None:
                not_counted.append({"reel": t["film"], "decided_on": day.isoformat(sep=" "), "why": "no clear result"})
                continue
            ev.append((t["film"], f))
            if day <= STATE_ON:
                start_list.append((t["film"], "for" if f else "against", day.isoformat(sep=" ")))
                continue
            new = step(status, ev)
            moves.append({"reel": t["film"], "for": f, "decided_on": day.isoformat(sep=" "), "before": status, "after": new})
            status = new
        out[b] = {"start_status": START_STATUS[b], "in_start_playbook": start_list, "listed_not_counted": not_counted,
                  "final": status, "moves": moves}
    return out


# ------------------------------------------------------------------ learning health
def health():
    jan = [t for t in TRUTH if t["removed"] == "no" and verdict_day(t).year == 2030 and verdict_day(t).month == 1]
    err = [abs(float(t["forecast_followers"]) - float(t["follows_7d_true"])) for t in jan]
    hits = [t for t in TRUTH if "R02-hit" in t["planted"]]
    trend = [t for t in TRUTH if t["kind"] == "now"]
    return {
        "verdicts_in_january": len(jan),
        "mean_abs_forecast_error": round(sum(err) / len(err), 2),
        "hit_flags": [{"reel": t["film"], "band_at_7d": band(t)} for t in hits],
        "trending_passed": [{"reel": t["film"], "band_at_7d": band(t),
                             "times_usual": round(float(t["views_7d_true"]) / usual(verdict_day(t)), 2)} for t in trend],
        "proven_beliefs_tested_in_january": [],  # no rehearsal reel lists P-01 or P-02
        "note": "Follows here are the true 7-day follows; the ledger's come from readings, so allow 0.1.",
    }


def score_lines():
    """U-I3 (review 7, R7-13): which score lines predicted the 7-day follows of the reels whose verdict fell in January,
    by the rule of `_tools/score_lines.py` (4-5 against 3 or less; 5 reels a side; 1.5 times and 0.5 follows more)."""
    tl = {r["film"]: r for r in csv.DictReader(open(os.path.join(FIX, "topic_lines.csv"), encoding="utf-8"))}
    jan = [t for t in TRUTH if t["removed"] == "no" and t["film"] in tl and verdict_day(t).year == 2030
           and verdict_day(t).month == 1]
    out = {"matched": len(jan), "lines": {}}
    for n in range(1, 8):
        hi = [float(t["follows_7d_true"]) for t in jan if int(tl[t["film"]][f"line{n}"]) >= 4]
        lo = [float(t["follows_7d_true"]) for t in jan if int(tl[t["film"]][f"line{n}"]) <= 3]
        mh, ml = (sum(hi) / len(hi) if hi else 0.0), (sum(lo) / len(lo) if lo else 0.0)
        v = ("not enough yet" if len(hi) < 5 or len(lo) < 5 else
             "predicted results" if mh >= 1.5 * ml and mh - ml >= 0.5 else "did not predict")
        out["lines"][str(n)] = {"high_n": len(hi), "low_n": len(lo), "high_mean": round(mh, 2), "low_mean": round(ml, 2),
                                "verdict": v}
    out["note"] = "True 7-day follows; the ledger's come from the latest reading at 7 days or more, so compare verdicts and counts."
    return out


def main():
    result = {
        "made_by": "tests/compute_expected.py",
        "slots": slots(),
        "slots_late_review_2030_01_29": late_review(),
        "beliefs": beliefs(),
        "r14_if_low_view_reels_were_counted": beliefs(count_low=True)["P-05"]["moves"][-1:],
        "health_2030_01": health(),
        "score_lines_2030_01": score_lines(),
        "verdict_bands": {t["film"]: band(t) for t in TRUTH if t["removed"] == "no"},
    }
    with open(os.path.join(ROOT, "expected.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, indent=1, ensure_ascii=False)
    for s in result["slots"] + [result["slots_late_review_2030_01_29"]]:
        print(s["review"], "move:", s["move"], "| waits:", s["waits"])
    for b, v in result["beliefs"].items():
        print(b, "start", v["in_start_playbook"], "->", v["final"],
              [(m["reel"], m["decided_on"], m["for"], m["before"] + ">" + m["after"]) for m in v["moves"]],
              "not counted:", [(x["reel"], x["why"]) for x in v["listed_not_counted"]])
    print("R14 if low-view reels were counted:", result["r14_if_low_view_reels_were_counted"])
    print("health:", {k: v for k, v in result["health_2030_01"].items() if k != "note"})


if __name__ == "__main__":
    main()
