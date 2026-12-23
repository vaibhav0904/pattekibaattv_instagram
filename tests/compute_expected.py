"""Compute the rehearsal's expected results from the made-up data and the written rules.

Run:  python -X utf8 -I tests/compute_expected.py
Writes tests/expected.json. Cases that say "the value in expected.json" are checked against it,
so expected results are never worked out by hand (first independent review, 22 Dec 2026).

What it computes:
  slots      : the slot moves at each Monday review, by the exact slot rule (PRD REQ-18, founder's yes 22 Dec)
  beliefs    : which reels the start playbook may hold (verdict by 7 Jan), then each move, judged by each
               belief's written test (start/playbook.md), never by the planted labels
  health     : January's learning-health measures (PRD REQ-104)
  verdicts   : the 7-day band (above / usual / below) of every reel, by views
"""
import csv
import datetime as dt
import json
import os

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
def per_reel(review):
    """{group: (followers per reel, reels)} over the 4 weeks before a review: the reels of each slot group posted in
    the 28 days before it whose 7-day number exists by then."""
    out = {}
    for t in TRUTH:
        g = group(t)
        if g is None or t["removed"] == "yes" or verdict_day(t) > review or posted(t).date() < review - dt.timedelta(days=28):
            continue
        out.setdefault(g, []).append(float(t["follows_7d_true"]))
    return {g: (sum(v) / len(v), len(v)) for g, v in out.items()}


def slots():
    since = {g: PLAN_START for g in SLOT_GROUPS}
    split = {"money": 9, "ambition": 3, "tests": 2}
    out = []
    for review in REVIEWS:
        counted = {g: [] for g in SLOT_GROUPS}
        for t in sorted(TRUTH, key=posted):
            g = group(t)
            if g is None or t["removed"] == "yes" or verdict_day(t) > review:
                continue
            if posted(t).date() < since[g]:  # low-view reels count too: they are misses (founder, 22 Dec)
                continue
            counted[g].append((t["film"], slot_result(t)))
        gains = [g for g, L in counted.items() if len(L) >= 3 and sum(r == "W" for _, r in L[-4:]) >= 3]
        losses = [g for g, L in counted.items() if len(L) >= 4 and all(r == "M" for _, r in L[-4:])]
        move = None
        if gains:
            gainer = gains[0]
            giver = losses[0] if losses else None
            move = {"to": gainer, "from": giver or "fewest followers per reel over 4 weeks"}
        elif losses:
            # week/PLAN.md: "Where a lost slot goes, if no group gains: the group with the most followers per reel over
            # the last 4 weeks". On 28 Jan Sonu and Manoj both have 7.0; the tie rule (more reels in those 4 weeks) is
            # Claude's proposal in decisions/LOG.md, Open (review 12), not yet a rule
            fpr = per_reel(review)
            best = sorted((g for g in fpr if g != losses[0]), key=lambda g: (-fpr[g][0], -fpr[g][1], g))
            move = {"to": best[0] if best else "group with the most followers per reel over 4 weeks", "from": losses[0],
                    "why": "no group gained; the lost slot goes to the most followers per reel over the last 4 weeks"
                           + (f" ({', '.join(f'{g} {fpr[g][0]:.1f} from {fpr[g][1]} reels' for g in best)}; on a tie the "
                              f"group with more reels, the proposal in decisions/LOG.md)" if best else "")}
        if move:
            for g in (move["to"], move["from"]):
                if g in since:
                    since[g] = review
        out.append({"review": review.isoformat(), "move": move,
                    "counted_last4": {g: [f"{f}{r}" for f, r in L[-4:]] for g, L in counted.items()}})
    return out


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
        "beliefs": beliefs(),
        "r14_if_low_view_reels_were_counted": beliefs(count_low=True)["P-05"]["moves"][-1:],
        "health_2030_01": health(),
        "score_lines_2030_01": score_lines(),
        "verdict_bands": {t["film"]: band(t) for t in TRUTH if t["removed"] == "no"},
    }
    with open(os.path.join(ROOT, "expected.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, indent=1, ensure_ascii=False)
    for s in result["slots"]:
        print(s["review"], "move:", s["move"])
    for b, v in result["beliefs"].items():
        print(b, "start", v["in_start_playbook"], "->", v["final"],
              [(m["reel"], m["decided_on"], m["for"], m["before"] + ">" + m["after"]) for m in v["moves"]],
              "not counted:", [(x["reel"], x["why"]) for x in v["listed_not_counted"]])
    print("R14 if low-view reels were counted:", result["r14_if_low_view_reels_were_counted"])
    print("health:", {k: v for k, v in result["health_2030_01"].items() if k != "note"})


if __name__ == "__main__":
    main()
