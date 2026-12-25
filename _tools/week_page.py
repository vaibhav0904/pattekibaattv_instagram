"""The week pages' names and slot films (story W3; review 7, R7-37 and R7-09, 23 Dec 2026). The host runs it.

Usage (from the folder root, or with --root for a copy):
  python -I _tools/week_page.py build   [--today 2026-12-24] [--review]   this week's and next week's pages
  python -I _tools/week_page.py check   [--today 2026-12-24]   names and slot films; exit 1 with the problems
  python -I _tools/week_page.py compare [--from D --to D] [--out week/BOOKED.md]   the old booked reels beside the new choice

A week page is week/weeks/<ISO year>-W<ISO week>.md, named by date.isocalendar() of its Monday: 28 Dec 2026 to
3 Jan 2027 is 2026-W53 (2026 has 53 ISO weeks). Every one of its 14 slots (at week/PLAN.md's two times, 12:00 and 18:00
today; a slot a reel already holds at another time keeps it: ag2, R90) is one row:
  | Slot | Film | Kind | Topic score | Test | Pair | Plan | Note |
Film is the reel that holds the slot: the page's own film (a swap or the founder put it there), else the ledger's
reel scheduled or posted at that time, else the old system's booked reel (data/old_booked.csv), else "empty". Plan is
the kind week/PLAN.md wants there. A reel the page puts in a slot an old booked reel still holds is noted
"replaces old booked <film>: needs DRAFT <film> at the desk" (posting will not take the slot before that yes).

`build` makes next week's page when none exists (review 12; every weekly agent wrote it by hand): from Tuesday on, or on
a Monday with --review (the weekly job, after its 09:00 review): week/PLAN.md's slots and kinds, the reels scheduled or
booked there, the open make requests' target slots, then the shelf for a free money or ambition slot (new_week).
`build` reads every page, also one named wrongly (an older page might call 28 Dec "W52"), keeps its films, its make
requests and its notes, writes the page under its right name and removes the wrong one. A second run with the same
files changes nothing. A follow-up's make request takes its deadline from `_tools/due.py` (`deadline`: 48 hours from
the hit's 48-hour pull), the one source (review 8, R7-09: the page said 25 Dec 09:23, due.py 25 Dec 08:00): `build`
writes it in the request's Lapses cell and in a note's "(<day> <time>)" after "48 hours", and `check` fails a page
whose deadline differs. `compare` is story Z1 (decision 23 Dec 2026): for each old booked reel, its rating (keep or
archive) and what this system would put in that slot instead. It writes only week pages (and --out).
The repeat filter for the old booked reels (review 10, R10-06; topics/RULES.md filter 4): a new reel on the same topic
as an old booked reel (same_topic: `agent/GOLIVE.md`'s "<new> is <old>'s natural replacement" lines, or the same
topic_id in the old reel's `old_tags.json` and the new reel's tags) is offered only for that booked reel's own slot
while it is still booked (not moved to Drafts): `compare` never lists it for another slot, and `check` fails a page that
puts it in one. S194 (TB-05) and S116 "CTC vs in-hand pay" on 23 Dec 2026.
Review 14: an AWAY day is marked "empty: away" only once he has left (today on or after its first day); before that
it is planned as usual, so the batch he approves before leaving has slots (story O5). From the day he leaves, every
slot of those days with no reel scheduled is "empty: away". Next week's kinds come from week/PLAN.md, except a Plan
cell the Monday review marked "<kind> (moved <date>)", which is carried over with its mark.
"""
import argparse
import datetime as dt
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import events as E  # noqa: E402
import ledger as L  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
TIMES = ("12:00", "18:00")
ROW = re.compile(r"^\| (\d{4}-\d\d-\d\d \d\d:\d\d) \| ([^|]*)\|(.*)$")
DAY = re.compile(r"(Mon|Tue|Wed|Thu|Fri|Sat|Sun) (\d{1,2}) (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)")
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
HEAD = "| Slot | Film | Kind | Topic score | Test | Pair | Plan | Note |"


TWIN = re.compile(r"\*\*([A-Z]+\d+[a-z]?) is ([A-Z]+\d+[a-z]?)'s natural replacement")


def same_topic(root):
    """{new film: the old booked film on its topic} (the repeat filter, R10-06)."""
    import json
    out = {}
    gp = os.path.join(root, "agent", "GOLIVE.md")
    if os.path.exists(gp):
        for new, old in TWIN.findall(open(gp, encoding="utf-8").read()):
            out[new] = old

    def topic(film, name):
        try:
            return str(json.load(open(os.path.join(root, "reels", "scripts", film, name), encoding="utf-8")).get("topic_id") or "").strip()
        except (OSError, ValueError, AttributeError):
            return ""
    old = {}
    for b in E.old_booked(root):
        t = topic(b["film"], "old_tags.json")
        if t:
            old.setdefault(t, b["film"])
    if old:
        films = {r["film"]: (r.get("topic_id") or "").strip() for r in L.Ledger(root).rows}
        sd = os.path.join(root, "reels", "scripts")
        for f in sorted(os.listdir(sd)) if os.path.isdir(sd) else []:
            films[f] = films.get(f) or topic(f, "tags.json")
        for f, t in films.items():
            if t in old and old[t] != f:
                out.setdefault(f, old[t])
    return out


def twin_blocks(root, film, slot, events, twins=None):
    """The old booked film whose topic `film` repeats, if `film` in `slot` would repeat it: it is still booked (not moved
    to Drafts) and `slot` is not its own slot. Else None."""
    old = (twins if twins is not None else same_topic(root)).get(film)
    if not old or old in E.drafted(events):
        return None
    b = next((x for x in E.old_booked(root) if x["film"] == old), None)
    return old if b and b["slot"] != slot else None


def iso_name(monday):
    y, w, _ = monday.isocalendar()
    return f"{y}-W{w:02d}"


def monday_of(d):
    return d - dt.timedelta(days=d.weekday())


def parse(path):
    """One page: {"slots": {slot: {film, kind, topic_score, test, pair, plan, note}}, "rest": [lines], "updated": str}.
    Reads both the row form above and the older grid form (a header of days, rows "12:00" and "6 PM" holding kinds)."""
    name = os.path.basename(path)[:-3]
    m = re.match(r"(\d{4})-W(\d\d)$", name)
    year = int(m.group(1)) if m else dt.date.today().year
    slots, rest, updated, days, in_table, sep = {}, [], "", [], False, False
    other = False  # inside another table (the make requests: "| Requested | Film | ..."), whose rows also start with a time
    for line in open(path, encoding="utf-8").read().splitlines():
        if line.startswith("|") and not line.startswith("| Slot | Film |") and not in_table and not sep \
                and not line.startswith("|---") and not ROW.match(line) and not DAY.findall(line):
            other = True  # a table that is not the slots (ag2, R87: a request "| 2030-01-17 08:05 | ..." was read as a slot)
        if other:
            if line.startswith("|"):
                rest.append(line)
                continue
            other = False
        if line.startswith("| Slot | Film |"):
            sep = True  # the slot table's header (this script's, or the rehearsal's shorter one) and its next line
            continue
        if sep and line.startswith("|---"):
            sep = False
            continue
        sep = False
        if line.startswith("# Week"):
            continue
        if line.startswith("Last updated:"):
            updated = line[len("Last updated:"):].strip()
            continue
        if re.match(r"^(Mon|Tue|Wed|Thu|Fri|Sat|Sun) \d\d \w{3} \d{4} to ", line):
            continue  # the range line this script writes
        r = ROW.match(line)
        if r:
            cells = [("" if c.strip() == "-" else c.strip()) for c in (r.group(2) + "|" + r.group(3)).split("|")]
            cells += [""] * (8 - len(cells))
            film = cells[0]
            slots[r.group(1)] = {"film": "" if film in ("", "empty", "none") or film.startswith("empty") else film,
                                 "kind": cells[1], "topic_score": cells[2], "test": cells[3], "pair": cells[4],
                                 "plan": cells[5] if len(cells) > 6 else "", "note": cells[6] if len(cells) > 6 else ""}
            in_table = True
            continue
        found = DAY.findall(line)
        if line.startswith("|") and len(found) >= 5:  # the grid's header of days
            days = []
            for _, dd, mon in found:
                d = dt.date(year, MONTHS.index(mon) + 1, int(dd))
                if m and abs((d - dt.date.fromisocalendar(year, min(int(m.group(2)), 52), 1)).days) > 180:
                    d = d.replace(year=year + (1 if d.month == 1 else -1))
                days.append(d)
            in_table = True
            continue
        g = re.match(r"^\| (12:00|6 PM|18:00) \|(.*)\|\s*$", line)
        if g and days:
            t = "12:00" if g.group(1) == "12:00" else "18:00"
            for d, kind in zip(days, [c.strip() for c in g.group(2).split("|")]):
                slots.setdefault(f"{d} {t}", {"film": "", "kind": "", "topic_score": "", "test": "", "pair": "", "plan": kind, "note": ""})
            continue
        if in_table and (line.startswith("|---") or line.startswith("| Slot ") or line.startswith("| |")):
            continue
        if line.strip() == "## Slots" or line.strip().startswith("## Slots ("):
            continue
        in_table = in_table and line.startswith("|")
        rest.append(line)
    while rest and not rest[0].strip():
        rest.pop(0)
    return {"slots": slots, "rest": rest, "updated": updated}


def pages(root):
    d = os.path.join(root, "week", "weeks")
    out = {}
    for fn in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if fn.endswith(".md"):
            p = parse(os.path.join(d, fn))
            if p["slots"]:
                first = min(dt.date.fromisoformat(s[:10]) for s in p["slots"])
                out[fn[:-3]] = {**p, "monday": monday_of(first)}
    return out


def occupants(root, events):
    """What holds each slot outside the page: {slot: (film, why)} from the ledger and the old booked reels."""
    led = L.Ledger(root)
    gone = E.drafted(events)
    out = {}
    for b in E.old_booked(root):
        if b["film"] not in gone and b["slot"]:
            out[b["slot"]] = (b["film"], f"old booked, rated {b['verdict']}")
    for r in led.rows:  # the new system's own reels win over a booking at the same time
        if r["release_at"] and r["status"] in ("scheduled", "released", "confirmed") and r["film"] not in gone \
                and r["tags_source"] != "judgement":
            out[r["release_at"][:16]] = (r["film"], "")
    return out, led


def slot_times(root):
    """The two slot times of week/PLAN.md ("two a day, at 12 noon and 6 PM"), as HH:MM; TIMES if it does not say.
    A merged change to that line (R90: the noon slot moved to 12:30) is the next week page's time (ag2, 23 Dec 2026)."""
    p = os.path.join(root, "week", "PLAN.md")
    m = re.search(r"two a day, at ([^.*]+?) and ([^.*]+?)\.", open(p, encoding="utf-8").read()) if os.path.exists(p) else None
    out = []
    for w in (m.groups() if m else ()):
        w = w.strip().lower()
        n = re.match(r"(\d{1,2})(?::(\d\d))?\s*(noon|am|pm|a\.m\.|p\.m\.)?$", w)
        if not n:
            return TIMES
        h, mi, ap = int(n.group(1)), int(n.group(2) or 0), (n.group(3) or "")
        if ap.startswith("p") and h < 12:
            h += 12
        if ap.startswith("a") and h == 12:
            h = 0
        out.append(f"{h:02d}:{mi:02d}")
    return tuple(out) if len(out) == 2 and out[0] < out[1] else TIMES


def nearest(slot, times):
    """The index of the plan time a slot's time is closest to (which of the day's two slots it is)."""
    mins = lambda x: int(x[:2]) * 60 + int(x[3:5])  # noqa: E731
    return min(range(len(times)), key=lambda i: abs(mins(slot[11:16]) - mins(times[i])))


def day_slots(day, times, src, occ):
    """[(slot, the page's own row for it)] for one day: each slot at week/PLAN.md's time, unless a reel already holds
    that slot at another time (posted, scheduled, or an old booked reel): that time stays, as it happened or is booked.
    A row the page holds at an old time (before PLAN.md changed) moves to the new time with its film."""
    out = []
    for i, t in enumerate(times):
        mine = sorted(s for s in set(src) | set(occ) if s[:10] == str(day) and nearest(s, times) == i)
        fixed = [s for s in mine if s in occ]
        slot = fixed[0] if fixed else f"{day} {t}"
        have = src.get(slot) or next((src[s] for s in mine if s in src and src[s].get("film")), None) \
            or next((src[s] for s in mine if s in src), {})
        out.append((slot, have))
    return out


def week_rows(root, monday, src, events, today=None, fills=None):
    occ, led = occupants(root, events)
    away = away_days(root) if today else []
    booked = {b["slot"]: b for b in E.old_booked(root)}
    gone, dyes = E.drafted(events), E.draft_yes(events)
    rows = []
    src = src or {}
    times = slot_times(root)
    for i in range(7):
        for slot, have in day_slots(monday + dt.timedelta(days=i), times, src, occ):
            film = have.get("film", "")
            if film and film in gone:
                film = ""  # an old booked reel that went to Drafts no longer holds the slot
            note = ""
            if not film and slot in occ:
                film, note = occ[slot]
            r = led.get(film) if film else None
            b = booked.get(slot)
            new = (fills or {}).get(slot)
            if new and (not film or (b and film == b["film"] and film in dyes)):
                film, note, r = new, "", led.get(new)
            if b and film and film != b["film"] and b["film"] not in gone:
                note = (f"replaces old booked {b['film']}: " +
                        ("DRAFT given, it goes to Drafts when this reel is scheduled" if b["film"] in dyes else f"needs DRAFT {b['film']} at the desk"))
            elif b and film == b["film"]:
                note = f"old booked, rated {b['verdict']}"
            elif b and b["film"] in gone and film != b["film"]:
                note = f"old booked {b['film']} moved to Drafts"
            if not note and have.get("note", "").startswith("make request"):
                note = have["note"]  # a make request's slot keeps its note (review 12)
            if today and slot not in occ and away_now(away, dt.date.fromisoformat(slot[:10]), today):
                # he has left: a reel not scheduled before he left takes no slot, and the mark stays on later builds
                # (week/SWAP.md). Before he leaves, his days are planned as usual (review 14, MUST 2)
                rows.append({"slot": slot, "film": "empty", "kind": "", "topic_score": "", "test": "", "pair": "",
                             "plan": have.get("plan") or "", "note": "empty: away"})
                continue
            rows.append({"slot": slot, "film": film or "empty",
                         "kind": (r and r["kind"] not in ("", "unknown") and r["kind"]) or have.get("kind") or "",
                         "topic_score": (r and r["topic_score"]) or have.get("topic_score") or "",
                         "test": (r and r["test"] not in ("", "unknown") and r["test"]) or have.get("test") or "",
                         "pair": (r and r["pair"] not in ("", "unknown") and r["pair"]) or have.get("pair") or "",
                         "plan": have.get("plan") or "", "note": note})
    return rows


def hit_deadlines(root):
    """{hit film: its follow-up deadline} from the ledger, by _tools/due.py's own rule."""
    import due as D
    return {r["film"]: D.deadline(r) for r in L.Ledger(root).rows if r.get("hit") == "yes" and r.get("pull_48h")}


NOTE_TIME = re.compile(r"\((\d{1,2} (?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)(?: \d{4})? \d\d:\d\d)\)")


FOLLOW_OF = re.compile(r"follow-up (?:to|of) (?:the hit )?([A-Z]\d{2,3}(?:R|[a-z])?)\b")


def fix_deadlines(rest, hits):
    """The page's other lines with each follow-up request's deadline set from due.py (Lapses cell, and a note's time
    after "48 hours"). Returns the new lines."""
    out, col = [], None
    for line in rest:
        if line.startswith("| Requested |"):
            col = [c.strip() for c in line.strip().strip("|").split("|")]
            out.append(line)
            continue
        if col and line.startswith("|") and not line.startswith("|---") and "Lapses" in col and "Film" in col:
            c = [x.strip() for x in line.strip().strip("|").split("|")]
            hit = None
            if len(c) == len(col):
                # the hit is named in Film ("T015", or "follow-up to T015" until made, week/CONTEXT.md) or in What once
                # the follow-up carries its own number (F001); ag2, 23 Dec 2026: the agent had to put the hit's number
                # in Film, against week/CONTEXT.md, for its deadline to be kept
                film, what = c[col.index("Film")], c[col.index("What")]
                m = FOLLOW_OF.search(film) or FOLLOW_OF.search(what)
                hit = film if film in hits else (m.group(1) if m and m.group(1) in hits else None)
            if hit and (c[col.index("What")].lower().startswith("follow-up") or c[col.index("Film")].lower().startswith("follow-up")):
                c[col.index("Lapses")] = f"{hits[hit]:%d %b %Y %H:%M} (48 hours from the flag, `_tools/due.py`)"
                line = "| " + " | ".join(c) + " |"
            out.append(line)
            continue
        if not line.startswith("|"):
            col = None
        for f, t in hits.items():
            if re.search(rf"\b{re.escape(f)}\b", line) and "48 hours" in line:
                line = NOTE_TIME.sub(f"({t:%d %b %H:%M}, `_tools/due.py`)", line)
        out.append(line)
    return out


def made_followups(events, hits):
    """{hit: the follow-up made for it in time} from the `made` events with `follow_up_of` (as _tools/due.py followups)."""
    out = {}
    for e in sorted((e for e in events if e.get("type") == "made" and e.get("follow_up_of") in hits), key=lambda e: e["at"]):
        if L.parse_time(e["at"]) <= hits[e["follow_up_of"]]:
            out.setdefault(e["follow_up_of"], e["film"])
    return out


def follow_requests(rest, hits):
    """[(line number, cells, columns, hit)] of every follow-up make request in a page's lines."""
    out, col = [], None
    for i, line in enumerate(rest):
        if line.startswith("| Requested |"):
            col = [c.strip() for c in line.strip().strip("|").split("|")]
        elif not line.startswith("|"):
            col = None
        elif col and not line.startswith("|---") and "Film" in col and "What" in col and "Status" in col:
            c = [x.strip() for x in line.strip().strip("|").split("|")]
            if len(c) != len(col):
                continue
            film, what = c[col.index("Film")], c[col.index("What")]
            m = FOLLOW_OF.search(film) or FOLLOW_OF.search(what)
            hit = m.group(1) if m and m.group(1) in hits else film if film in hits and what.lower().startswith("follow-up") else None
            if hit:
                out.append((i, c, col, hit))
    return out


def fix_status(rest, hits, made, today):
    """Each open follow-up request marked `made: <film>` once its follow-up exists, or `lapsed` the day after its deadline
    (review 19: S182's request stayed open after S195 was made for it, so the making job could have made a second one)."""
    rest = list(rest)
    for i, c, col, hit in follow_requests(rest, hits):
        k = col.index("Status")
        if c[k].lower() in ("open", "waiting") and (hit in made or hits[hit].date() < today):
            c[k] = f"made: {made[hit]}" if hit in made else "lapsed"
            rest[i] = "| " + " | ".join(c) + " |"
    return rest


def open_request(root):
    """True when any week page holds a make request still open (the local runner's reason to start making)."""
    for p in pages(root).values():
        col = None
        for line in p["rest"]:
            if line.startswith("| Requested |"):
                col = [c.strip() for c in line.strip().strip("|").split("|")]
            elif not line.startswith("|"):
                col = None
            elif col and "Status" in col and not line.startswith("|---"):
                c = [x.strip() for x in line.strip().strip("|").split("|")]
                if len(c) == len(col) and c[col.index("Status")].lower() in ("open", "waiting"):
                    return True
    return False


def replacements(root, have, events, hits, times, today):
    """{slot: film}: the approved shelf reel that takes a slot still to come: a follow-up made in time takes its request's
    target slot, and a new reel on an old booked reel's topic takes that reel's slot once he said DRAFT (review 19: his
    DRAFT S035g for 28 Dec 12:00 never reached the week page, so S035g would have posted). week_rows uses it only where
    the slot is empty or the old booked reel in it has his DRAFT; it never moves another reel."""
    led = L.Ledger(root)
    placed = {v.get("film") for p in have.values() for v in p["slots"].values() if v.get("film")}
    ready = lambda f: (led.get(f) or {}).get("status") == "shelf" and led.get(f).get("yes_at") and f not in placed  # noqa: E731
    out, made = {}, made_followups(events, hits)
    for p in have.values():
        for _, c, col, hit in follow_requests(p["rest"], hits):
            if hit in made and ready(made[hit]) and "Target slot" in col:
                s = target_slot(c[col.index("Target slot")], p["monday"], times)
                if s:
                    out.setdefault(s, made[hit])
    dyes, slot_of = E.draft_yes(events), {b["film"]: b["slot"] for b in E.old_booked(root)}
    for new, old in same_topic(root).items():
        if old in dyes and slot_of.get(old) and ready(new) and new not in out.values():
            out.setdefault(slot_of[old], new)
    # today's slot too, when his DRAFT for it came 1 hour or more before it (founder, 25 Dec 2026: S196 "live today")
    in_time = {slot_of[o] for o, e in dyes.items() if slot_of.get(o)
               and dt.datetime.fromisoformat(slot_of[o]) - dt.datetime.fromisoformat(e["at"]) >= dt.timedelta(hours=1)}
    return {s: f for s, f in out.items() if s[:10] > today.isoformat() or (s[:10] == today.isoformat() and s in in_time)}


FILM_ID = re.compile(r"^[A-Z]{1,3}\d{2,3}(?:R|[a-z])?$")


def plan_kinds(root):
    """{(weekday 0-6, slot index 0-1): kind} from week/PLAN.md's default layout (its rows "12 noon" and "6 PM")."""
    p = os.path.join(root, "week", "PLAN.md")
    out, days = {}, None
    for line in (open(p, encoding="utf-8").read().splitlines() if os.path.exists(p) else []):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("|") and cells[1:8] == ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]:
            days, n = cells[1:8], 0
            continue
        if days is not None and line.startswith("|") and not line.startswith("|---") and len(cells) >= 8:
            for i, k in enumerate(cells[1:8]):
                out[(i, n)] = k
            n += 1
            if n == 2:
                break
        elif days is not None and not line.startswith("|"):
            days = None
    return out


def target_slot(cell, monday, times):
    """A make request's Target slot ("2030-01-28 12:00", "Mon 28 Jan 12:00", "Mon 28 Jan 2030 12 noon") as "YYYY-MM-DD HH:MM"."""
    m = re.search(r"(\d{4}-\d\d-\d\d) (\d\d:\d\d)", cell)
    if m:
        return f"{m.group(1)} {m.group(2)}"
    m = re.search(r"(\d{1,2}) (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)(?: (\d{4}))?,? (\d{1,2}(?::\d\d)?\s*(?:noon|AM|PM|am|pm)?)", cell)
    if not m:
        return ""
    y = int(m.group(3)) if m.group(3) else monday.year
    d = dt.date(y, MONTHS.index(m.group(2)) + 1, int(m.group(1)))
    if not m.group(3) and abs((d - monday).days) > 180:
        d = d.replace(year=y + (1 if d.month == 1 else -1))
    t = m.group(4).strip().lower()
    hh = int(re.match(r"\d+", t).group(0))
    hh += 12 if "pm" in t and hh < 12 else 0
    return f"{d} {times[nearest(f'{d} {hh:02d}:00', times)]}"


def open_requests(have, monday, times):
    """{slot: (film cell, what)} of every open make request on any page whose target slot is in the week of `monday`."""
    out = {}
    for p in have.values():
        col = None
        for line in p["rest"]:
            if line.startswith("| Requested |"):
                col = [c.strip() for c in line.strip().strip("|").split("|")]
                continue
            if not (col and line.startswith("|")) or line.startswith("|---"):
                col = col if line.startswith("|") else None
                continue
            c = [x.strip() for x in line.strip().strip("|").split("|")]
            if len(c) != len(col) or "Target slot" not in col or "Film" not in col:
                continue
            st = c[col.index("Status")].lower() if "Status" in col else "open"
            slot = target_slot(c[col.index("Target slot")], monday, times)
            if st in ("open", "waiting") and slot and monday <= dt.date.fromisoformat(slot[:10]) < monday + dt.timedelta(days=7):
                out.setdefault(slot, (c[col.index("Film")], c[col.index("What")] if "What" in col else ""))
    return out


MOVED = re.compile(r"\s*\(moved\b[^)]*\)\s*$", re.I)


def plain_kind(plan):
    """A Plan cell's kind without its move mark: "Sonu (moved 27 Jan)" -> "Sonu"."""
    return MOVED.sub("", plan or "").strip()


def page_kinds(have, monday):
    """{(weekday 0-6, slot index 0-1): kind} of the slot moves on the page of the week before `monday` (review 13): only
    a Plan cell the Monday review marked as moved, "<kind> (moved <date>)" (agent/jobs/weekly.md step 2), is carried
    over, with its mark, so the move lasts. Every other cell comes from week/PLAN.md's default layout, so a change to
    PLAN.md he approved reaches the next page (review 14, SHOULD 3)."""
    prev, by_day = monday - dt.timedelta(days=7), {}
    for p in have.values():
        if p["monday"] == prev:
            for s, v in p["slots"].items():
                by_day.setdefault(dt.date.fromisoformat(s[:10]), []).append((s, v))
    out = {}
    for d, got in by_day.items():
        for n, (_, v) in enumerate(sorted(got)[:2]):
            if MOVED.search(v.get("plan") or ""):
                out.setdefault(((d - prev).days, n), v["plan"])
    return out


def away_days(root):
    """[(from, to)] of his counted AWAY answers (dates), as outbox.py reads them (week/SWAP.md, story O5)."""
    out = []
    for e in E.state(root)["away"]:
        d = e.get("detail") if isinstance(e.get("detail"), dict) else {}
        try:
            out.append((dt.date.fromisoformat(d["from"]), dt.date.fromisoformat(d["to"])))
        except (KeyError, TypeError, ValueError):
            pass
    return out


def away_now(away, day, today):
    """Is `day` in an away period that has begun (today on or after its first day)? Before he leaves, his days are
    planned as usual, so the batch he approves for them has slots (review 14, MUST 2; story O5)."""
    return any(a <= day <= b and today >= a for a, b in away)


def new_week(root, monday, have, events, today):
    """The slots of a week no page holds yet (review 12: every weekly agent wrote next week's page by hand): each slot at
    week/PLAN.md's time with its kind from PLAN.md's default layout; a reel scheduled there or an old booked reel holds
    it (week_rows); an open make request names its slot; a free money or ambition slot takes a finished reel from the
    shelf (ledger status shelf with a yes, never one without: week/SWAP.md; then the higher topic score, `week/SHELF.md` "Order"), never one another
    page already places, never a booked reel's topic twice (R10-06). The Monday review may then change it.
    Review 13: each slot's kind is a slot move marked on this week's page, else PLAN.md's default (review 14); a free
    slot on a day he is away is "empty: away" once he has left (week/SWAP.md: only reels scheduled before he left post
    then); before he leaves the slots are filled as usual (review 14)."""
    times, kinds = slot_times(root), {**plan_kinds(root), **page_kinds(have, monday)}
    away = away_days(root)
    occ, led = occupants(root, events)
    reqs = open_requests(have, monday, times)
    placed = {v.get("film") for p in have.values() for v in p["slots"].values() if v.get("film")}
    # only an approved reel (a yes at the desk) takes a slot; with none, the slot stays empty (week/SWAP.md; agent play
    # of 24 Dec 2026: T024, with no yes, was placed)
    shelf = sorted((r for r in led.rows if r["status"] == "shelf" and r.get("yes_at") and r["film"] not in placed),
                   key=lambda r: (not r.get("yes_at"), -int(r["topic_score"] or 0) if str(r["topic_score"] or "0").isdigit() else 0, r["film"]))
    twins = same_topic(root)
    src = {}
    for i in range(7):
        day = monday + dt.timedelta(days=i)
        for n, t in enumerate(times):
            slot, kind = f"{day} {t}", kinds.get((i, n), "")
            row = {"film": "", "kind": "", "topic_score": "", "test": "", "pair": "", "plan": kind, "note": ""}
            if slot in occ:
                pass
            elif away_now(away, day, today):
                row["note"] = "empty: away"
            elif slot in reqs:
                film, what = reqs[slot]
                row["film"] = film if FILM_ID.match(film) else ""
                row["note"] = f"make request: {what or film} (open)"
            else:
                want = plain_kind(kind).lower()  # only a plain money or ambition slot: never a test or a look pair's half
                pick = next((r for r in shelf if want in ("money", "ambition") and r["kind"] == want and not twin_blocks(root, r["film"], slot, events, twins)), None)
                if pick:
                    shelf.remove(pick)
                    row["film"] = pick["film"]
            src[slot] = row
    return src


def render(monday, rows, rest, updated, today):
    sunday = monday + dt.timedelta(days=6)
    was = f" · before: {updated}" if updated and "week_page.py" not in updated else ""
    out = [f"# Week {iso_name(monday)}", "",
           f"Last updated: {today:%d %b %Y} · written by `_tools/week_page.py`: the ISO week name, a film in every slot, "
           f"the old booked reels as occupants{was}"[:400], "",
           f"{monday:%a %d %b %Y} to {sunday:%a %d %b %Y}.", "", "## Slots", "", HEAD, "|---|---|---|---|---|---|---|---|"]
    out += [f"| {r['slot']} | {r['film']} | {r['kind'] or '-'} | {r['topic_score'] or '-'} | {r['test'] or 'none'} | "
            f"{r['pair'] or 'none'} | {r['plan'] or '-'} | {r['note'] or '-'} |" for r in rows]
    body = list(rest)
    while body and not body[-1].strip():
        body.pop()
    return "\n".join(out + ([""] + body if body else [])) + "\n"


def build(root, today, review=False):
    events = E.read_all(root)[0]
    have = pages(root)
    d = os.path.join(root, "week", "weeks")
    os.makedirs(d, exist_ok=True)
    lines, writes, removes = [], [], []
    this = monday_of(today)
    booked_weeks = {monday_of(dt.date.fromisoformat(b["slot"][:10])) for b in E.old_booked(root) if b["slot"]}
    hits = hit_deadlines(root)
    made, fills = made_followups(events, hits), replacements(root, have, events, hits, slot_times(root), today)
    for monday in (this, this + dt.timedelta(days=7)):
        srcs = [(n, p) for n, p in have.items() if p["monday"] == monday]
        # next week's page, when none exists, from Tuesday on, or on Monday once the review has run (--review; the
        # weekly job runs it after its review, at 09:00, so the host's 08:00 build never makes it before the review)
        fresh = not srcs and monday != this and (today.weekday() > 0 or review)
        if not srcs and monday not in booked_weeks and not fresh:
            continue
        right = iso_name(monday)
        if fresh:
            srcs = [(right, {"slots": new_week(root, monday, have, events, today), "updated": "", "monday": monday,
                             "rest": ["## Notes", "", f"- Made by `_tools/week_page.py build` on {today:%d %b %Y} from "
                                      f"`week/PLAN.md`'s slots, the reels already scheduled or booked, the open make "
                                      f"requests and the shelf; the Monday review may change it."]})]
            lines.append(f"made week/weeks/{right}.md: no page held {monday:%d %b} to {monday + dt.timedelta(days=6):%d %b %Y}")
        srcs.sort(key=lambda x: x[0] != right)  # the rightly named page first; a wrongly named one adds what it holds
        slots, rest, updated = {}, [], ""
        for n, p in srcs:
            for s, v in p["slots"].items():
                cur = slots.setdefault(s, dict(v))
                for k, x in v.items():
                    cur[k] = cur.get(k) or x
            rest += [x for x in p["rest"] if x not in rest or not x.strip()]
            updated = updated or p["updated"]
        rest = fix_status(fix_deadlines(rest, hits), hits, made, today)
        writes.append((right, render(monday, week_rows(root, monday, slots, events, today, fills), rest, updated, today)))
        for n, _ in srcs:
            if n != right:
                removes.append(n)
                lines.append(f"removed week/weeks/{n}.md: its slots are {monday:%d %b} to "
                             f"{monday + dt.timedelta(days=6):%d %b %Y}, ISO week {right}; its rows and notes are in {right}.md")
    olds = {n: open(os.path.join(d, n + ".md"), encoding="utf-8").read() for n, _ in writes if os.path.exists(os.path.join(d, n + ".md"))}
    for n in removes:  # first take away the wrongly named pages (one may carry the name another week needs)
        os.remove(os.path.join(d, n + ".md"))
    for n, text in writes:
        old = olds.get(n) if n not in removes else None
        if old is None or old.split("\n", 3)[3:] != text.split("\n", 3)[3:]:
            open(os.path.join(d, n + ".md"), "w", encoding="utf-8", newline="\n").write(text)
            lines.insert(0, f"wrote week/weeks/{n}.md")
        else:
            open(os.path.join(d, n + ".md"), "w", encoding="utf-8", newline="\n").write(old)
    return lines


def check(root, today):
    events = E.read_all(root)[0]
    gone = E.drafted(events)
    problems = []
    have = pages(root)
    for n, p in have.items():
        if n != iso_name(p["monday"]):
            problems.append(f"week/weeks/{n}.md holds {p['monday']:%d %b %Y} onward, ISO week {iso_name(p['monday'])}: wrong name")
    by_week = {p["monday"]: p for n, p in have.items() if n == iso_name(p["monday"])}
    hits = hit_deadlines(root)
    for n, p in have.items():
        if fix_deadlines(p["rest"], hits) != p["rest"]:
            problems.append(f"week/weeks/{n}.md: a follow-up's deadline differs from _tools/due.py's "
                            + ", ".join(f"{f} {t:%d %b %Y %H:%M}" for f, t in hits.items() if f in "\n".join(p["rest"])))
    times, occ = slot_times(root), occupants(root, events)[0]
    for n, p in have.items():  # a slot still to come is at week/PLAN.md's time, unless a reel already holds it (R90)
        for slot in sorted(p["slots"]):
            if slot[:10] >= today.isoformat() and slot[11:16] not in times and slot not in occ:
                problems.append(f"week/weeks/{n}.md {slot}: week/PLAN.md's slots are at {' and '.join(times)}; no reel "
                                f"is scheduled or booked at {slot[11:16]}, so this slot moves to {times[nearest(slot, times)]}")
    twins = same_topic(root)
    for n, p in have.items():
        for slot, v in sorted(p["slots"].items()):
            old = twin_blocks(root, v.get("film"), slot, events, twins) if v.get("film") else None
            if old:
                problems.append(f"week/weeks/{n}.md {slot}: {v['film']} repeats the topic of the old booked reel {old}, which is "
                                f"still booked; it goes only in {old}'s slot (after DRAFT {old}) or waits (agent/GOLIVE.md; R10-06)")
    for b in E.old_booked(root):
        if not b["slot"] or b["film"] in gone or b["slot"][:10] < today.isoformat():
            continue
        p = by_week.get(monday_of(dt.date.fromisoformat(b["slot"][:10])))
        if not p:
            if monday_of(dt.date.fromisoformat(b["slot"][:10])) <= monday_of(today) + dt.timedelta(days=7):
                problems.append(f"no week page shows {b['slot']}, which the old booked reel {b['film']} holds")
            continue
        s = p["slots"].get(b["slot"], {})
        if s.get("film") == b["film"] and b["film"] in E.draft_yes(events) and b["slot"][:10] > today.isoformat():
            problems.append(f"{iso_name(p['monday'])} {b['slot']}: the founder said DRAFT {b['film']}, but the page still "
                            f"shows it and names no reel to take its place, so it would post")
        if s.get("film") != b["film"] and b["film"] not in s.get("note", ""):
            problems.append(f"{iso_name(p['monday'])} {b['slot']}: shows {s.get('film') or 'no film'}, but the old booked reel "
                            f"{b['film']} holds it and is not named")
    return problems


def compare(root, start=None, end=None):
    """Story Z1: [{slot, booked, rated, booked_kind, new, new_kind, call, kind_differs}] and the page text."""
    events = E.read_all(root)[0]
    led = L.Ledger(root)
    have = pages(root)
    booked = [b for b in E.old_booked(root) if (not start or b["slot"][:10] >= start) and (not end or b["slot"][:10] <= end)]
    old_films = {b["film"] for b in E.old_booked(root)}
    twins = same_topic(root)
    rows = []
    for b in booked:
        p = next((p for n, p in have.items() if p["monday"] == monday_of(dt.date.fromisoformat(b["slot"][:10]))), None)
        s = (p or {"slots": {}})["slots"].get(b["slot"], {})
        new = s.get("film") if s.get("film") and s.get("film") not in old_films else ""
        nr = led.get(new) if new else None
        new_kind = (nr and nr["kind"]) or (s.get("kind") if new else "") or s.get("plan") or ""
        br = led.get(b["film"])
        bk = br["kind"] if br else ""
        if not bk:
            tp = os.path.join(root, "reels", "scripts", b["film"], "old_tags.json")
            if os.path.exists(tp):
                import json
                bk = json.load(open(tp, encoding="utf-8")).get("kind", "")
        # an approved reel waiting on the shelf is a candidate for an archived slot (review 8, R8-13: S193 to S195)
        ready = [r["film"] for r in led.rows if r["status"] == "shelf" and r.get("yes_at")
                 and (not new_kind or r["kind"] in ("", "unknown") or r["kind"] == new_kind.split(" ")[0])
                 and not twin_blocks(root, r["film"], b["slot"], events, twins)]  # never a booked reel's topic twice (R10-06)
        mine = [f for f, o in twins.items() if o == b["film"] and b["film"] not in E.drafted(events)]
        call = ("keep" + (f"; same topic as {', '.join(mine)}: it may replace this reel here only (DRAFT {b['film']}), "
                          f"or waits" if mine else "")) if b["verdict"] == "keep" else ("replace with " + new if new else
                                                         (f"replace with a new {new_kind} reel" if new_kind else "replace")
                                                         + (f": approved on the shelf, not yet placed: {', '.join(ready)}" if ready else
                                                            " (none made yet)" if new_kind else "; archive, nothing planned"))
        unknown = not bk or bk == "unknown"
        rows.append({"slot": b["slot"], "booked": b["film"], "title": b["title"], "rated": b["verdict"], "booked_kind": bk or "unknown",
                     "new": new or "-", "new_kind": new_kind or "-", "call": call,
                     "kind_differs": bool(new_kind and not unknown and new_kind.split(" ")[0] != bk),
                     "kind_unknown": bool(new_kind and unknown),  # the old files do not say: not counted as a difference
                     "moved": b["film"] in E.drafted(events)})
    keep = sum(r["call"] == "keep" for r in rows)
    diff = [r["slot"] for r in rows if r["kind_differs"]]
    unk = [r["slot"] for r in rows if r["kind_unknown"]]
    text = ["# The old booked reels against this system's choice", "",
            "Last updated: written by `_tools/week_page.py compare` (story Z1, decision 23 Dec 2026)", "",
            f"{len(rows)} booked slots: keep {keep}, replace {len(rows) - keep}. The kind differs from this system's plan on "
            f"{len(diff)}" + (": " + ", ".join(diff) if diff else "") + "; kind unknown (the old files do not say) on "
            f"{len(unk)}" + (": " + ", ".join(unk) if unk else "") + ".", "",
            "| Slot | Booked reel | Rated | Its kind | This system's choice | Its kind | Call | Moved to Drafts |",
            "|---|---|---|---|---|---|---|---|"]
    text += [f"| {r['slot']} | {r['booked']} \"{r['title']}\" | {r['rated']} | {r['booked_kind']} | {r['new']} | {r['new_kind']} | "
             f"{r['call']} | {'yes' if r['moved'] else 'no'} |" for r in rows]
    return rows, "\n".join(text) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["build", "check", "compare"])
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--today", default=dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30))).date().isoformat())
    ap.add_argument("--from", dest="start")
    ap.add_argument("--to", dest="end")
    ap.add_argument("--out")
    ap.add_argument("--review", action="store_true", help="build: the Monday review has run (makes next week's page on a Monday)")
    a = ap.parse_args()
    today = dt.date.fromisoformat(a.today)
    if a.cmd == "build":
        lines = build(a.root, today, a.review)
        print("week_page: " + ("\n  ".join([""] + lines) if lines else "nothing to change"))
    elif a.cmd == "check":
        p = check(a.root, today)
        print("\n".join(p) if p else "week pages: names and slot films fine")
        sys.exit(1 if p else 0)
    else:
        rows, text = compare(a.root, a.start, a.end)
        if a.out:
            open(os.path.join(a.root, a.out) if not os.path.isabs(a.out) else a.out, "w", encoding="utf-8", newline="\n").write(text)
        print(text)


if __name__ == "__main__":
    main()
