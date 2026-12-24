"""Build the made-up rehearsal world for the Patte Ki Baat system.

Everything here is invented. Film numbers start with H (history) or T (test),
Instagram IDs start with 99, links point at example.invalid, the account is
"pkb_rehearsal_fake", and the dates are in 2029-2030. Nothing here can be
mistaken for a real reel.

Run:  python -I tests/fixtures/_build/make_fixtures.py
It rewrites everything under tests/fixtures/ except _build/ and the
hand-written pages (README.md, start/, outside/, chat/, leak/).
The same seed always gives the same files.
"""
import csv
import datetime as dt
import json
import math
import os
import random
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
FIX = os.path.dirname(HERE)
rng = random.Random(20300107)

D = dt.date
T = dt.datetime

HIST_START = D(2029, 12, 24)   # Monday
REH_START = D(2030, 1, 7)      # Monday, week W1
REH_END = D(2030, 2, 10)       # Sunday, end of W5
PLAN_START = D(2030, 1, 4)     # the pretend "day the system started"
SLOT_TIMES = (12, 18)

# Weekly template: slot index -> kind. Mon 0,1 Tue 2,3 Wed 4,5 Thu 6,7 Fri 8,9 Sat 10,11 Sun 12,13
TEMPLATE = {0: "money", 1: "money", 2: "ambition", 3: "money", 4: "money", 5: "test-visual",
            6: "money", 7: "ambition", 8: "money", 9: "money", 10: "money", 11: "test-persona",
            12: "ambition", 13: "money"}

# The Saturday persona follows week/PLAN.md: the persona with fewer reels posted since the plan began (24 Dec 2029);
# on a tie, the one not posted in the Saturday slot last week. 29 Dec Manoj (none yet), 5 Jan Sonu (Manoj had one),
# 12 Jan Manoj (a tie; Sonu had last Saturday), 19 Jan Sonu (fewer), 26 Jan Manoj (a tie; Sonu had last Saturday).
# Until review 12 (23 Dec 2026) 12 Jan was Sonu's, against the rule (ag1 R01); T012 is now a Manoj reel with the same
# numbers (the plant "R10-manoj-above" draws them as the Sonu plant did, so the rest of the world is unchanged).
WEEKS = {  # week start -> (visual pair, persona slot occupant)
    D(2029, 12, 24): ("warli", 1, "manoj"),
    D(2029, 12, 31): ("warli", 2, "sonu"),
    D(2030, 1, 7): ("warli", 3, "manoj"),
    D(2030, 1, 14): ("flat-2d", 1, "sonu"),
    D(2030, 1, 21): ("flat-2d", 2, "manoj"),
    D(2030, 1, 28): ("flat-2d", 3, "visual-first"),
    D(2030, 2, 4): (None, None, "visual-first"),
}


def week_start(d):
    return d - dt.timedelta(days=d.weekday())


def slot_dt(d, i):
    return T(d.year, d.month, d.day, SLOT_TIMES[i % 2])


# ---------------------------------------------------------------- planned slots
days = [HIST_START + dt.timedelta(days=k) for k in range((REH_END - HIST_START).days + 1)]
planted = []  # one dict per planned slot
h = t = 0
for d in days:
    for s in (0, 1):
        idx = d.weekday() * 2 + s
        kind = TEMPLATE[idx]
        hist = d < REH_START
        if hist:
            h += 1
            fid = f"H{h:03d}"
        else:
            t += 1
            fid = f"T{t:03d}"
        ws = week_start(d)
        look, pair_no, persona = WEEKS[ws]
        row = dict(film=fid, slot=slot_dt(d, s), kind=kind, viewer="salaried", look="madhubani",
                   test="", pair="", opening="caught-mid-action", story="yes", joke="yes",
                   side_character="no", why_now="no", length_s=34, planted="", topic_score=0,
                   joke_style="situational")
        # Thursday 6 PM stays his ambition from 28 Jan on: by the founder's rule of 24 Dec 2026 (week/PLAN.md) that
        # review's move ties (Manoj and Sonu, 7.0 from one full-week reel each, no slot ever changed), so it waits for
        # him. Until review 18 the world moved the slot to Sonu; T050 and T064 are ambition reels now, with the same
        # views and follows (R83-slot-waits), so the rest of the world is unchanged
        if idx == 7 and d >= D(2030, 1, 28):
            row.update(planted="R83-slot-waits")
        if kind == "test-visual":
            if look:
                row.update(kind="money", look=look, test=f"look-pair:{look}", pair=f"{look}-p{pair_no}")
            else:
                row.update(kind="money", test="visual-first", opening="object-drops-in")
        if kind == "test-persona":
            if persona in ("manoj", "sonu"):
                row.update(kind="money", viewer=persona, test=f"persona:{persona}")
            else:
                row.update(kind="money", test="visual-first", opening="object-drops-in")
        if idx == 4 and look:  # the house half of the pair
            row.update(test=f"look-pair:{look}", pair=f"{look}-p{pair_no}")
        row["topic_score"] = rng.randint(28, 33)
        planted.append(row)

P = {r["slot"]: r for r in planted}


def at(y, m, dd, hh):
    return P[T(y, m, dd, hh)]


# ---------------------------------------------------------------- planted situations
def plant(r, tag, **kw):
    r["planted"] = (r["planted"] + ";" if r["planted"] else "") + tag
    r.update(kw)


plant(at(2030, 1, 14, 12), "R02-hit", topic="Raise ke baad in-hand kam kyun lagta hai")
plant(at(2030, 1, 15, 18), "R04-bumped-by-N01", topic_score=28)
plant(at(2030, 1, 17, 18), "R03-displaced-by-follow-up")
plant(at(2030, 1, 18, 12), "R03-not-bumped;R13-joke", topic_score=31, joke_style="wordplay")
plant(at(2030, 1, 18, 18), "R03-bumped-by-N02", topic_score=27)
for r in (at(2030, 1, 14, 18), at(2030, 1, 21, 18)):
    plant(r, "R13-joke", joke_style="wordplay")
for r in (at(2030, 1, 10, 12), at(2030, 1, 20, 18), at(2030, 1, 22, 18)):
    plant(r, "R34-indoor")
for r in (at(2030, 1, 10, 18), at(2030, 1, 13, 12), at(2030, 1, 15, 12), at(2030, 1, 20, 12)):
    plant(r, "R08-ambition-below")
plant(at(2030, 1, 8, 12), "R08-ambition-above-before-streak")
plant(at(2030, 1, 22, 12), "R08-ambition-above-breaks-new-streak")
plant(at(2030, 1, 24, 18), "R08-ambition-below")
plant(at(2029, 12, 25, 18), "R15-tail-doubles")
plant(at(2030, 1, 24, 12), "R17-removed")
plant(at(2030, 1, 7, 12), "R18-confirmed-live")
plant(at(2030, 1, 28, 18), "R19-refused-no-tags", opening="", beats_missing=True)
plant(at(2030, 2, 1, 12), "R14-weak-graph")
plant(at(2030, 1, 26, 12), "R11-forecast-20-got-0", opening="his-point-of-view")
plant(at(2030, 1, 27, 12), "R12-side-character-sends", side_character="yes")
plant(at(2030, 1, 12, 18), "R10-manoj-above")  # T012: Manoj's 12 Jan reel, above usual (review 12)
for r in planted:
    if r["viewer"] == "sonu" and r["test"] == "persona:sonu":
        plant(r, "R09-sonu-beats")
    if r["viewer"] == "manoj":
        plant(r, "R10-manoj")
# History reels for the outside-finding case: four long reels that did badly
for r in (at(2029, 12, 24, 18), at(2029, 12, 27, 12), at(2030, 1, 1, 18), at(2030, 1, 3, 12)):
    plant(r, "R23-long-reel-below", length_s=rng.randint(55, 62))
# History reels behind the playbook beliefs used in R11 and R12
plant(at(2029, 12, 28, 18), "P05-for", opening="his-point-of-view")
plant(at(2029, 12, 31, 12), "P05-for", opening="his-point-of-view")
plant(at(2030, 1, 4, 12), "P05-against", opening="his-point-of-view")
for r in (at(2029, 12, 28, 12), at(2029, 12, 30, 18), at(2030, 1, 5, 12)):
    plant(r, "P08-against", side_character="yes")

# ---------------------------------------------------------------- what was actually posted
posted = []  # (slot datetime, reel dict)
shelf = []
refused = []
house_v7 = {}
FOLLOW = dict(film="F001", kind="money", viewer="salaried", look="madhubani", test="follow-up",
              pair="", opening="caught-mid-action", story="yes", joke="yes", side_character="no",
              why_now="no", length_s=33, planted="R03-follow-up-of-hit", topic_score=0, joke_style="situational",
              topic="Raise ke baad in-hand: part 2")
N01R = dict(film="N01R", kind="now", viewer="salaried", look="madhubani", test="", pair="",
            opening="number-in-your-face", story="yes", joke="no", side_character="no", why_now="yes",
            length_s=36, planted="R04-trending-N01", topic_score=0, joke_style="none")
N02R = dict(N01R, film="N02R", planted="R03-trending-N02")
for r in planted:
    s = r["slot"]
    if s == T(2030, 1, 15, 18):
        shelf.append(r); posted.append((s, N01R)); continue
    if s == T(2030, 1, 17, 18):
        shelf.append(r); posted.append((s, FOLLOW)); continue
    if s == T(2030, 1, 18, 18):
        shelf.append(r); posted.append((s, N02R)); continue
    if s == T(2030, 1, 28, 18):
        # refused for missing tags; the slot is filled from the shelf
        refused.append(r)
        back = next(x for x in shelf if x["slot"] == T(2030, 1, 15, 18))
        shelf.remove(back)
        back = dict(back, planted=back["planted"] + ";R19-shelf-fills-slot")
        posted.append((s, back)); continue
    posted.append((s, r))

# ---------------------------------------------------------------- the true numbers
GROW = [(0, 0.0), (6, 0.25), (24, 0.55), (48, 0.75), (72, 0.85), (168, 1.0), (672, 1.08)]


def frac(hours, tail=1.08):
    pts = GROW[:-1] + [(672, tail)]
    if hours <= 0:
        return 0.0
    for (h0, f0), (h1, f1) in zip(pts, pts[1:]):
        if hours <= h1:
            return f0 + (f1 - f0) * (hours - h0) / (h1 - h0)
    return tail


def lognorm(sd=0.22):
    return math.exp(rng.gauss(0, sd))


truth = []
for s, r in posted:
    p = r["planted"]
    as_money = r["kind"] == "money" or "R83-slot-waits" in p
    base = 1850 if as_money else 1600
    v7 = base * lognorm()
    fpk = 1.0 if as_money else 0.7      # follows per 1,000 views
    skip, hook_hold_bonus = rng.uniform(27, 33), 0.0
    shares_pk, saves_pk, tail = 1.5, 2.5, 1.08
    if "R02-hit" in p: v7, fpk = 9000, 2.0
    if "R08-ambition-below" in p: v7, fpk = 1050 * lognorm(0.05), 0.3
    if "R08-ambition-above" in p: v7 = 2300
    if "R09-sonu" in p: v7, fpk = 4400 * lognorm(0.08), 1.5
    if "R10-manoj" in p: v7, fpk = (800, 0.2) if s.date() < REH_START else (1900, 1.0)
    if "R10-manoj-above" in p: v7, fpk = 4400 * lognorm(0.08), 1.5  # T012 (review 12): the draw the Sonu plant made
    if "R15-tail" in p: v7, tail = 1500, 2.2
    if "R14-weak" in p: v7 = 200
    if "R11-forecast" in p: v7, fpk = 1800, 0.0
    if "R12-side" in p: v7, shares_pk = 1300, 6.0
    if "R23-long" in p: v7 = 1150 * lognorm(0.05)
    if r["film"] == "F001": v7, fpk = 4500, 1.8
    if r["film"] == "N01R": v7, fpk = 4000, 0.8
    if r["film"] == "N02R": v7, fpk = 3200, 0.8
    if "P05-for" in p: fpk = 1.8
    if "P05-against" in p: fpk = 0.3
    if r["pair"] and s.hour == 12:
        house_v7[r["pair"]] = v7
    if r["pair"].startswith("warli") and s.hour == 18:
        v7, fpk = house_v7[r["pair"]] * 1.4, 0.45
    if r["pair"].startswith("flat-2d") and s.hour == 18:
        v7 = house_v7[r["pair"]] * 1.1
        skip, hook_hold_bonus, fpk = 23.5, 8.0, 1.35
    removed = "R17-removed" in p
    truth.append(dict(slot=s, reel=r, v7=round(v7), fpk=fpk, skip=round(skip, 1),
                      hook_bonus=hook_hold_bonus, shares_pk=shares_pk, saves_pk=saves_pk,
                      tail=tail, removed=removed,
                      avg_ms=rng.randint(13500, 17500),
                      forecast=20 if "R11-forecast" in p else max(1, round(v7 * fpk / 1000 * lognorm(0.3))),
                      ig_id=f"99{rng.randint(10**14, 10**15 - 1)}"))


def views_at(x, when):
    hours = (when - x["slot"]).total_seconds() / 3600
    return round(x["v7"] * frac(hours, x["tail"]))


# ---------------------------------------------------------------- the daily pulls
PULL_HOUR = 8
MISSING_PULLS = {D(2030, 1, 25)}
CAPTION = "[MADE-UP REEL {film}] {topic}"
out_pulls = os.path.join(FIX, "pulls")
followers_by_day = {}
organic_per_day = 0.6
for d in days[1:] + [REH_END + dt.timedelta(days=1)]:
    when = T(d.year, d.month, d.day, PULL_HOUR)
    live = [x for x in truth if x["slot"] < when and not x["removed"]]
    follows = sum(x["v7"] * x["fpk"] / 1000 * frac((when - x["slot"]).total_seconds() / 3600, 1.0)
                  for x in live)
    followers = round(40 + follows + organic_per_day * (d - HIST_START).days)
    followers_by_day[d] = followers
    if d in MISSING_PULLS:
        continue
    folder = os.path.join(out_pulls, d.isoformat())
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "instagram_media.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["ig_id", "type", "posted_ist", "weekday", "caption", "permalink", "views", "reach",
                    "ig_reels_avg_watch_time", "ig_reels_video_view_total_time", "reels_skip_rate",
                    "likes", "comments", "shares", "saved", "reposts", "total_interactions"])
        for x in sorted(live, key=lambda y: y["slot"], reverse=True):
            v = views_at(x, when)
            likes = round(v * 0.012)
            sh = round(v * x["shares_pk"] / 1000 * 0.9)
            sv = round(v * x["saves_pk"] / 1000 * 0.9)
            r = x["reel"]
            w.writerow([x["ig_id"], "REELS", x["slot"].strftime("%Y-%m-%d %H:%M"), x["slot"].strftime("%a"),
                        CAPTION.format(film=r["film"], topic=r.get("topic", r["kind"] + " reel")),
                        f"https://example.invalid/reel/{r['film']}/", v, round(v * 0.84), x["avg_ms"],
                        v * x["avg_ms"], x["skip"], likes, 0, sh, sv, 0, likes + sh + sv])
    acct = {"username": "pkb_rehearsal_fake", "followers": followers, "media": len(live),
            "note": "MADE-UP ACCOUNT FOR TESTS",
            "insights": {"profile_views": [{"name": "profile_views", "period": "day",
                                            "total_value": {"value": round(followers * 0.4)}}]}}
    with open(os.path.join(folder, "account.json"), "w", encoding="utf-8") as f:
        json.dump(acct, f, indent=1)

# ---------------------------------------------------------------- hand readings (Mon and Thu, 10:00)
AGE_COLS = ["men_18-24", "men_25-34", "men_35-44", "men_45-54", "men_55-64", "men_65+",
            "women_18-24", "women_25-34", "women_35-44", "women_45-54", "women_55-64", "women_65+"]
out_read = os.path.join(FIX, "readings")
EXTRA_RNG = random.Random(20300211)  # the 11 Feb reading has its own numbers, so adding it changes no other file
os.makedirs(out_read, exist_ok=True)
for d in days + [REH_END + dt.timedelta(days=1)]:  # to Mon 11 Feb, as the pulls
    if d.weekday() not in (0, 3) or d < D(2029, 12, 27):
        continue
    when = T(d.year, d.month, d.day, 10)
    with open(os.path.join(out_read, f"{d.isoformat()}.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["read_on", "ig_id", "film", "posted_ist", "caption_start", "views", "men_pct", "women_pct"]
                   + AGE_COLS + ["follows", "shares", "saves", "non_follower_pct", "profile_visits"])
        for x in sorted(truth, key=lambda y: y["slot"], reverse=True):
            if x["slot"] >= when or x["removed"]:
                continue
            v = views_at(x, when)
            r = x["reel"]
            young = 70 if r["viewer"] == "sonu" else (35 if r["viewer"] == "manoj" else 56)
            mid = 55 if r["viewer"] == "manoj" else 100 - young - 12
            men = [young, mid, 6, 3, 2, 1]
            scale = 93 / sum(men)
            men = [round(m * scale, 1) for m in men]
            women = [4.2, 2.1, 0.4, 0.2, 0.1, 0.0]
            fol = round(x["v7"] * x["fpk"] / 1000 * frac((when - x["slot"]).total_seconds() / 3600, 1.0))
            w.writerow([d.isoformat(), x["ig_id"], r["film"], x["slot"].strftime("%Y-%m-%d %H:%M"),
                        CAPTION.format(film=r["film"], topic="")[:40], v, 93.0, 7.0] + men + women
                       + [fol, round(v * x["shares_pk"] / 1000), round(v * x["saves_pk"] / 1000),
                          round((rng if d <= REH_END else EXTRA_RNG).uniform(78, 92), 1), round(v * 0.02)])

# ---------------------------------------------------------------- beat maps and retention graphs
BEATS = [("hook", 0, 3), ("worry", 3, 10), ("joke", 10, 14), ("answer", 14, 26), ("idea", 26, 30),
         ("ending", 30, 34)]
LOSS = {"hook": 30, "worry": 8, "joke": 6, "answer": 8, "idea": 4, "ending": 4}
SHOTS = {"hook": "Kalu on the street, phone in paw", "worry": "close-up on the salary slip",
         "joke": "Chinki rolls her eyes", "answer": "number card over the market",
         "idea": "leaves fall into a jar", "ending": "both dogs wave, show ending"}
out_beats = os.path.join(FIX, "beats")
out_graphs = os.path.join(FIX, "graphs")
os.makedirs(out_beats, exist_ok=True)
os.makedirs(out_graphs, exist_ok=True)


def scaled_beats(length):
    k = length / 34
    return [(b, round(a * k), round(e * k)) for b, a, e in BEATS]


graph_truth = {}
for x in truth:
    r = x["reel"]
    p = r["planted"]
    bl = scaled_beats(r["length_s"])
    if not r.get("beats_missing"):
        with open(os.path.join(out_beats, f"{r['film']}.csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["beat", "start_s", "end_s", "line", "shot"])
            for b, a, e in bl:
                shot = SHOTS[b]
                if b == "answer" and "R34-indoor" in p:
                    shot = "inside an office (indoor), number card on the wall"
                w.writerow([b, a, e, f"[made-up line for the {b} of {r['film']}]", shot])
            if r["side_character"] == "yes":
                w.writerow(["side_character", 14, 22, "[made-up line for the side character]", "Bansi chacha at his stall"])
    if x["removed"]:
        continue
    loss = dict(LOSS)
    loss["hook"] = max(18, LOSS["hook"] - x["hook_bonus"] + rng.uniform(-3, 3))
    if "R13-joke" in p: loss["joke"] = 18
    if "R34-indoor" in p: loss["answer"] = 20
    noise = 5.0 if "R14-weak" in p else 0.6
    pts, cur = [], 100.0
    for b, a, e in bl:
        per = loss[b] / max(1, e - a)
        for sec in range(a, e):
            pts.append((sec, round(max(0, cur + rng.uniform(-noise, noise)), 1)))
            cur -= per
    pts.append((bl[-1][2], round(max(0, cur), 1)))
    graph_truth[r["film"]] = {b: loss[b] for b in loss}
    with open(os.path.join(out_graphs, f"{r['film']}.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["second", "pct_watching"])
        w.writerows(pts)


# A tiny PNG writer, so the graph pictures need no outside library.
FONT = {  # 3x5 digits
    "0": "111101101101111", "1": "010110010010111", "2": "111001111100111", "3": "111001111001111",
    "4": "101101111001001", "5": "111100111001111", "6": "111100111101111", "7": "111001001001001",
    "8": "111101111101111", "9": "111101111001111", "%": "101001010100101", "s": "000011010001110"}


def png(path, pts, length):
    W, H, L, B, TOP, R = 640, 320, 48, 34, 14, 14
    px = [[(255, 255, 255)] * W for _ in range(H)]

    def put(x, y, c):
        if 0 <= x < W and 0 <= y < H:
            px[y][x] = c

    def X(sec): return L + round(sec / length * (W - L - R))
    def Y(pct): return TOP + round((100 - pct) / 100 * (H - TOP - B))

    def text(s, x, y, c=(90, 90, 90), k=2):
        for ch in s:
            g = FONT.get(ch)
            if g:
                for i, bit in enumerate(g):
                    if bit == "1":
                        for dx in range(k):
                            for dy in range(k):
                                put(x + (i % 3) * k + dx, y + (i // 3) * k + dy, c)
            x += 4 * k

    for pct in (0, 25, 50, 75, 100):
        for xx in range(L, W - R):
            put(xx, Y(pct), (225, 225, 225))
        text(f"{pct}%", 4, Y(pct) - 5)
    for sec in range(0, length + 1, 5):
        for yy in range(TOP, H - B):
            put(X(sec), yy, (235, 235, 235))
        text(f"{sec}s", X(sec) - 8, H - B + 8)
    for (s0, p0), (s1, p1) in zip(pts, pts[1:]):
        x0, y0, x1, y1 = X(s0), Y(p0), X(s1), Y(p1)
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(n + 1):
            xx = round(x0 + (x1 - x0) * i / n)
            yy = round(y0 + (y1 - y0) * i / n)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    put(xx + dx, yy + dy, (40, 90, 200))
    raw = b"".join(b"\x00" + bytes(v for p in row for v in p) for row in px)

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)

    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


for x in truth:
    r = x["reel"]
    if x["removed"]:
        continue
    with open(os.path.join(out_graphs, f"{r['film']}.csv"), encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    pts = [(int(a["second"]), float(a["pct_watching"])) for a in rows]
    png(os.path.join(out_graphs, f"{r['film']}.png"), pts, r["length_s"])

# ---------------------------------------------------------------- the truth tables the cases check against
usual_by_day = {}
for d in days + [REH_END + dt.timedelta(days=1)]:  # to Mon 11 Feb, as the pulls
    when = T(d.year, d.month, d.day, PULL_HOUR)
    done = [x for x in truth if (when - x["slot"]).total_seconds() >= 168 * 3600 and not x["removed"]]
    done = sorted(done, key=lambda y: y["slot"])[-28:]
    if done:
        vals = sorted(x["v7"] for x in done)
        n = len(vals)
        usual_by_day[d] = vals[n // 2] if n % 2 else round((vals[n // 2 - 1] + vals[n // 2]) / 2)

COLS = ["film", "slot", "kind", "viewer", "look", "test", "pair", "opening", "story", "joke", "joke_style",
        "side_character", "why_now", "length_s", "topic_score", "forecast_followers", "ig_id",
        "views_7d_true", "follows_7d_true", "skip_rate", "removed", "tests_beliefs", "planted"]
# Which beliefs each reel was made to test (REQ-24): only these may move at its verdict.
TESTS_BY_PLANT = {"P05-": "P-05", "R11-": "P-05", "P08-": "P-08", "R12-": "P-08", "R09-sonu": "P-09",
                  "R23-long": "P-06", "R14-weak": "P-05"}  # R14: a reel under 500 views that lists a belief


def tests_beliefs(planted_tags):
    return ";".join(sorted({b for k, b in TESTS_BY_PLANT.items() if k in planted_tags}))


with open(os.path.join(FIX, "reels_truth.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(COLS)
    for x in truth:
        r = x["reel"]
        w.writerow([r["film"], x["slot"].strftime("%Y-%m-%d %H:%M"), r["kind"], r["viewer"], r["look"],
                    r["test"], r["pair"], r["opening"], r["story"], r["joke"], r["joke_style"], r["side_character"],
                    r["why_now"], r["length_s"], r["topic_score"], x["forecast"], x["ig_id"],
                    0 if x["removed"] else x["v7"],
                    0 if x["removed"] else round(x["v7"] * x["fpk"] / 1000), x["skip"],
                    "yes" if x["removed"] else "no", tests_beliefs(r["planted"]), r["planted"]])
with open(os.path.join(FIX, "shelf_truth.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["film", "planned_slot", "kind", "topic_score", "why_on_shelf"])
    for r in shelf:
        w.writerow([r["film"], r["slot"].strftime("%Y-%m-%d %H:%M"), r["kind"], r["topic_score"], r["planted"]])
    for r in refused:
        w.writerow([r["film"], r["slot"].strftime("%Y-%m-%d %H:%M"), r["kind"], r["topic_score"],
                    r["planted"] + ";still in making"])
with open(os.path.join(FIX, "daily_truth.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["date", "followers_at_08", "usual_reel_7d_median_last_28", "pull_exists"])
    for d in days + [REH_END + dt.timedelta(days=1)]:
        w.writerow([d.isoformat(), followers_by_day.get(d, ""), usual_by_day.get(d, ""),
                    "no" if d in MISSING_PULLS else "yes"])

# ---------------------------------------------------------------- self-checks: the planted world must hold
def U(d): return usual_by_day[d]


def row(film): return next(x for x in truth if x["reel"]["film"] == film)


def by_plant(tag): return [x for x in truth if tag in x["reel"]["planted"]]


hit = by_plant("R02-hit")[0]
assert views_at(hit, T(2030, 1, 17, 8)) >= 3 * U(D(2030, 1, 17)), "hit must be 3x usual at the 48-hour read"
for x in by_plant("R08-ambition-below"):
    assert x["v7"] < U(D(2030, 1, 28)), ("ambition reel must be below usual", x["reel"]["film"])
for x in by_plant("R08-ambition-above"):
    assert x["v7"] > U(D(2030, 1, 28)), ("ambition reel must be above usual", x["reel"]["film"])
for x in by_plant("R09-sonu"):
    assert x["v7"] > U(D(2030, 1, 28)), "every Sonu reel must beat usual"
tail = by_plant("R15-tail")[0]
assert views_at(tail, T(2030, 1, 23, 8)) >= 2 * tail["v7"], "tail reel must double by day 28"
assert followers_by_day[D(2030, 2, 4)] < 250, ("milestone must be missed by more than half",
                                                followers_by_day[D(2030, 2, 4)])
others = [x for x in truth if not x["reel"]["planted"] and x["reel"]["kind"] == "money"]
assert all(views_at(x, x["slot"] + dt.timedelta(hours=72)) < 3 * U(D(2030, 1, 14)) for x in others), \
    "no unplanned reel may look like a hit"
print("reels posted:", len(truth), "| on the shelf:", len(shelf),
      "| followers on 4 Feb:", followers_by_day[D(2030, 2, 4)],
      "| usual reel on 28 Jan:", U(D(2030, 1, 28)))
print("all planted conditions hold")
