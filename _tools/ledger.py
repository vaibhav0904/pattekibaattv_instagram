"""The ledger: one row per reel. Add, fill and check rows.

Usage (from the folder root, or with --root for a sandbox copy):
  python -I _tools/ledger.py add  --film S190 --title "..." --kind money ... [--release-at "2026-12-24 12:00"]
  python -I _tools/ledger.py fill [--today 2026-12-24]     numbers from pulls and readings
  python -I _tools/ledger.py set  --film S190 --col founder_note --value "..."
  python -I _tools/ledger.py apply-events [--now "2030-01-11 08:00"]   the computer's and the desk's events (agent/SYNC.md)
  python -I _tools/ledger.py precheck --film T044            the making job's check before a reel is offered
  python -I _tools/ledger.py check                          every row against reels/TAGS.md and data/COLUMNS.md
  python -I _tools/ledger.py import-booked [--booked data/old_booked.csv]   rows for the old system's booked reels (Z3)

Columns and their owners: data/COLUMNS.md. Allowed tag values: reels/TAGS.md (read from that page,
so the rules live in one place). Never edit data/ledger.csv by hand.
"""
import argparse
import csv
import datetime as dt
import json
import os
import re
import subprocess
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

COLUMNS = [
    "film", "title", "status",
    "kind", "viewer", "profile_line", "test", "pair", "story", "joke", "joke_style", "side_character",
    "opening", "look", "motions", "camera", "pace", "why_now", "length_s", "tags_source",
    "topic_id", "topic_score", "gate1", "gate2", "forecast_followers", "forecast_reason", "tests_beliefs",
    "release_at", "slot", "instagram_id", "link", "confirmed_on",
    "views_48h", "skip_48h", "pull_48h",
    "views_7d", "reach_7d", "skip_7d", "watch_avg_s_7d", "likes_7d", "comments_7d", "shares_7d", "saves_7d", "pull_7d",
    "views_28d", "pull_28d",
    "follows", "profile_visits", "non_follower_pct", "men_18_24_pct", "men_25_34_pct", "reading_on", "reading_source",
    "hold_hook", "hold_worry", "hold_joke", "hold_answer", "hold_end", "drop_second", "drop_beat", "graph_weak",
    "hit", "verdict", "verdict_on", "beliefs", "founder_note", "files_deleted_on", "yes_at",
]
TAG_COLS = ["kind", "viewer", "profile_line", "test", "pair", "story", "joke", "joke_style", "side_character",
            "opening", "look", "motions", "camera", "pace", "why_now", "length_s"]
STATUSES = ["making", "shelf", "scheduled", "released", "confirmed", "dropped", "refused"]
TEXT_FILES = ["script.txt", "shots.md", "research.md", "beats.csv"]
AGES = {"48h": 48, "7d": 168, "28d": 672}
# A number counts for an age only if the pull came soon enough after it (a missed day moves it, a month does not).
LATEST = {"48h": 96, "7d": 240, "28d": 840}
DEFAULT_PULL_HOUR = 8
DEFAULT_READING_HOUR = 10


def die(msg):
    print("ledger: " + msg, file=sys.stderr)
    sys.exit(1)


DATE_COLUMNS = ("release_at", "confirmed_on", "reading_on", "verdict_on", "files_deleted_on", "yes_at")


class LedgerDamaged(SystemExit):
    """The ledger file is damaged (case R61): every job that reads it stops with this message, and nothing is
    written. It is a SystemExit, so a script that does not catch it stops cleanly, naming the problems."""
    def __init__(self, path, problems):
        self.problems = problems
        super().__init__("ledger damaged, nothing written (" + os.path.relpath(path) + "): " + "; ".join(problems))


def damage(path):
    """What is wrong with the ledger file's shape, as a list of plain problems ([] when it is sound): an unknown
    or renamed column, a row with too few or too many fields, a date not in YYYY-MM-DD form."""
    problems = []
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    if not rows:
        return ["the file is empty"]
    head = rows[0]
    unknown = [c for c in head if c not in COLUMNS]
    if unknown or "film" not in head:
        problems.append("the header row is changed (" + ", ".join(f'"{c}"' for c in unknown[:4]) +
                        (" and more" if len(unknown) > 4 else "") + " is not a column; a spreadsheet may have re-saved it)")
    short = [i + 1 for i, r in enumerate(rows[1:], 1) if r and len(r) != len(head)]
    if short:
        problems.append(f"row(s) {', '.join(map(str, short[:5]))} have {len(rows[short[0] - 1])} fields, not {len(head)} (cut off?)")
    bad = set()
    for r in rows[1:]:
        for c, v in zip(head, r):
            if (c in DATE_COLUMNS or c.lower() in DATE_COLUMNS) and v and not re.fullmatch(r"\d{4}-\d\d-\d\d( \d\d:\d\d)?", v):
                bad.add(v)
    if bad:
        problems.append(f"{len(bad)} date(s) not in YYYY-MM-DD form (for example {sorted(bad)[0]})")
    return problems


def last_good_commit(root):
    """The last commit whose ledger was sound, for the alarm: the last commit of the file when the damage is not
    committed yet, else the one before it."""
    def git(*a):
        return subprocess.run(["git", *a], cwd=root, capture_output=True, text=True)
    if git("rev-parse", "--is-inside-work-tree").returncode != 0:
        return "not known here (not a git folder)"
    dirty = git("diff", "--quiet", "HEAD", "--", "data/ledger.csv").returncode != 0
    log = git("log", "-2", "--format=%h %ad", "--date=short", "--", "data/ledger.csv").stdout.split("\n")
    log = [x for x in log if x.strip()]
    pick = log[0] if dirty and log else (log[1] if len(log) > 1 else "")
    return pick or "none found"


class Ledger:
    def __init__(self, root):
        self.root = root
        self.path = os.path.join(root, "data", "ledger.csv")
        self.rows = []
        if os.path.exists(self.path):
            problems = damage(self.path)
            if problems:
                raise LedgerDamaged(self.path, problems)
            with open(self.path, encoding="utf-8", newline="") as f:
                self.rows = list(csv.DictReader(f))
        for r in self.rows:
            for c in COLUMNS:
                r.setdefault(c, "")

    def save(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        tmp = self.path + ".new"
        with open(tmp, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=COLUMNS, extrasaction="ignore", lineterminator="\n")
            w.writeheader()
            w.writerows(sorted(self.rows, key=lambda r: (r["release_at"] or "9999", r["film"])))
        os.replace(tmp, self.path)

    def get(self, film):
        return next((r for r in self.rows if r["film"] == film), None)


# ------------------------------------------------------------------ allowed values, read from the pages
def allowed_values(root):
    """Parse reels/TAGS.md into {tag: checker}. Each checker returns True for an allowed value."""
    text = open(os.path.join(root, "reels", "TAGS.md"), encoding="utf-8").read()
    rules = {}
    for tag, values in re.findall(r"^\| `(\w+)` \| ([^|]+) \|", text, re.M):
        values = values.strip()
        if values == "a number":
            rules[tag] = lambda v: re.fullmatch(r"\d+(\.\d+)?", v) is not None
        elif "viewer/VIEWER.md" in values:
            lines = profile_lines(root)
            rules[tag] = lambda v, lines=lines: v in lines
        elif "visuals/styles/" in values:
            rules[tag] = lambda v: skill_exists(root, "styles", v)
        elif "visuals/motion/" in values:
            rules[tag] = lambda v: all(skill_exists(root, "motion", x.strip()) for x in v.split(";") if x.strip())
        else:
            plain, patterns = [], []
            for item in [x.strip() for x in values.split(",")]:
                if "<" in item:
                    patterns.append("^" + re.sub(r"<[^>]+>", r"[a-z0-9-]+", re.escape(item).replace(r"\<", "<").replace(r"\>", ">")) + "$")
                else:
                    plain.append(item)
            rules[tag] = lambda v, plain=plain, patterns=patterns: v in plain or any(re.match(p, v) for p in patterns)
    return rules


def profile_lines(root):
    text = open(os.path.join(root, "viewer", "VIEWER.md"), encoding="utf-8").read()
    part = text.split("## His profile", 1)[-1].split("\n## ", 1)[0]
    return {m.strip() for m in re.findall(r"^\| ([^|]+?) \|", part, re.M)} - {"Line", "---"}


def skill_exists(root, kind, name):
    return os.path.isfile(os.path.join(root, "visuals", kind, name, "SKILL.md"))


def check_row(r, rules, root):
    """Return a list of problems with one row."""
    problems = []
    old = r.get("tags_source") in ("script", "judgement")
    for c in TAG_COLS:
        v = r.get(c, "")
        if not v:
            problems.append(f"{c} is empty")
        elif old and v == "unknown":
            continue
        elif old and c == "viewer" and v == "other":
            continue
        elif old and c == "profile_line" and v == "none":
            continue
        elif c in rules and not rules[c](v):
            problems.append(f"{c} = {v!r} is not allowed by reels/TAGS.md")
    if r.get("status") not in STATUSES:
        problems.append(f"status = {r.get('status')!r} is not one of {STATUSES}")
    if not old:
        for c in ("forecast_followers", "forecast_reason", "topic_score"):
            if not r.get(c):
                problems.append(f"{c} is empty")
        folder = os.path.join(root, "reels", "scripts", r["film"])
        for fn in TEXT_FILES:
            if not os.path.isfile(os.path.join(folder, fn)):
                problems.append(f"reels/scripts/{r['film']}/{fn} is missing")
    if r.get("files_deleted_on") and r.get("status") != "confirmed":
        problems.append("files were deleted but the reel is not confirmed live")
    return problems


# ------------------------------------------------------------------ pulls and readings
def parse_time(s):
    return dt.datetime.strptime(s.strip()[:16], "%Y-%m-%d %H:%M")


SKIPPED = []  # pulls load_pulls left out, with why (cases R67, R69): fill prints them


def load_pulls(root, today):
    """[(pulled_at, {ig_id: row}, account)] for every pull folder up to `today`, oldest first."""
    base = os.path.join(root, "data", "pulls")
    out = []
    if not os.path.isdir(base):
        return out
    for name in sorted(os.listdir(base)):
        folder = os.path.join(base, name)
        media = os.path.join(folder, "instagram_media.csv")
        if not re.fullmatch(r"\d{4}-\d\d-\d\d", name) or not os.path.isfile(media):
            continue
        if dt.date.fromisoformat(name) > today:
            continue
        meta = os.path.join(folder, "pull.json")
        if os.path.isfile(meta):
            pulled = parse_time(json.load(open(meta, encoding="utf-8"))["pulled_at"])
        else:
            d = dt.date.fromisoformat(name)
            pulled = dt.datetime(d.year, d.month, d.day, DEFAULT_PULL_HOUR)
        if os.path.isfile(os.path.join(base, f"FAILED-{name}.txt")):
            SKIPPED.append(f"pull {name}: it failed, so nothing is filled from it")
            continue
        with open(media, encoding="utf-8-sig", newline="") as f:
            rd = csv.DictReader(f)
            rows = {r["ig_id"]: r for r in rd}
        if "views" not in (rd.fieldnames or []):
            SKIPPED.append(f'pull {name}: no "views" column, so nothing is filled from it')
            continue
        if rows and all(num(r.get("views")) in (0, None) for r in rows.values()):
            SKIPPED.append(f"pull {name}: every reel at 0 views (an outage?), so nothing is filled from it")
            continue
        acct_path = os.path.join(folder, "account.json")
        acct = json.load(open(acct_path, encoding="utf-8")) if os.path.isfile(acct_path) else {}
        out.append((pulled, rows, acct))
    return out


def load_readings(root, today):
    base = os.path.join(root, "data", "readings")
    out = []
    if not os.path.isdir(base):
        return out
    for fn in sorted(os.listdir(base)):
        m = re.fullmatch(r"(\d{4}-\d\d-\d\d)\.csv", fn)
        if not m or dt.date.fromisoformat(m.group(1)) > today:
            continue
        d = dt.date.fromisoformat(m.group(1))
        with open(os.path.join(base, fn), encoding="utf-8-sig", newline="") as f:
            out.append((dt.datetime(d.year, d.month, d.day, DEFAULT_READING_HOUR),
                        {r["ig_id"]: r for r in csv.DictReader(f)}))
    return out


COUNTS = (("likes", "likes_7d"), ("comments", "comments_7d"), ("shares", "shares_7d"), ("saved", "saves_7d"))


def slipped(seen, t, src):
    """The last real count before a slip to 0 in the pull taken at `t`, or None when its 0 can be believed.
    An API slip (S134, 24 Dec 2026: 0 shares after 11): the count is 0 after an earlier pull had some, and either
    3 or more vanished at once, or the pull says 0 interactions in all beside likes, comments, shares or saves."""
    x = next((x for u, x in seen if u == t), None)
    if x is None or str(x.get(src, "")).strip() == "" or num(x.get(src)) != 0:
        return None
    before = [y.get(src) for u, y in seen if u < t and num(y.get(src)) > 0]
    if not before:
        return None
    odd = str(x.get("total_interactions", "")).strip() != "" and num(x.get("total_interactions")) == 0 \
        and any(num(x.get(s)) > 0 for s, _ in COUNTS)
    return before[-1] if odd or num(before[-1]) >= 3 else None


def fill(led, today):
    pulls = load_pulls(led.root, today)
    readings = load_readings(led.root, today)
    changed = []
    for r in led.rows:
        if not r["release_at"] or r["status"] in ("making", "shelf", "dropped", "refused"):
            continue
        posted = parse_time(r["release_at"])
        # Find the reel in the pulls: by its ID, or by its posting time.
        if not r["instagram_id"] and r["status"] in ("scheduled", "released"):
            # Match by posting time only when this is the one ledger row planned for that slot,
            # and the post is not already some other row's. A reel moved off a slot must not inherit its post.
            same_slot = [x for x in led.rows if x["release_at"][:16] == r["release_at"][:16]
                         and x["status"] in ("scheduled", "released", "confirmed")]
            used = {x["instagram_id"] for x in led.rows if x["instagram_id"]}
            for _, rows, _ in pulls:
                hit = [x for x in rows.values() if x.get("posted_ist") and x["ig_id"] not in used
                       and abs((parse_time(x["posted_ist"]) - posted).total_seconds()) <= NEAR_S]  # S126: 18:01 for 18:00
                if hit and len(same_slot) == 1:  # the closest post is the booked reel; any other is adopted as unknown
                    r["instagram_id"] = min(hit, key=lambda x: abs((parse_time(x["posted_ist"]) - posted).total_seconds()))["ig_id"]
                    break
        if not r["instagram_id"]:
            continue
        seen = [(t, rows[r["instagram_id"]]) for t, rows, _ in pulls if r["instagram_id"] in rows]
        if not seen:
            continue
        first_live = next(((t, x) for t, x in seen if num(x.get("views")) > 0), None)
        if first_live and not r["confirmed_on"]:
            r["confirmed_on"] = first_live[0].date().isoformat()
            if r["status"] in ("scheduled", "released"):
                r["status"] = "confirmed"
            changed.append(f"{r['film']} confirmed live")
        r["link"] = r["link"] or seen[-1][1].get("permalink", "")
        for age, hours in AGES.items():
            at = next(((t, x) for t, x in seen if (t - posted).total_seconds() >= hours * 3600), None)
            if not at or r[f"pull_{age}"]:
                continue
            t, x = at
            if (t - posted).total_seconds() > LATEST[age] * 3600:
                continue  # the first pull came too late to stand for this age; left blank
            r[f"views_{age}"] = x.get("views", "")
            r[f"pull_{age}"] = t.strftime("%Y-%m-%d %H:%M")
            if age == "48h":
                r["skip_48h"] = x.get("reels_skip_rate", "")
            if age == "7d":
                r["reach_7d"] = x.get("reach", "")
                r["skip_7d"] = x.get("reels_skip_rate", "")
                ms = num(x.get("ig_reels_avg_watch_time"))
                r["watch_avg_s_7d"] = f"{ms / 1000:.1f}" if ms else ""
                for src, dst in COUNTS:
                    r[dst] = x.get(src, "")
            changed.append(f"{r['film']} {age} numbers")
        # A 7-day count that slipped to 0, just filled or stored earlier: keep the last real count before it.
        if r["pull_7d"]:
            for src, dst in COUNTS:
                real = slipped(seen, parse_time(r["pull_7d"]), src) if r[dst] != "" and num(r[dst]) == 0 else None
                if real is not None:
                    r[dst] = real
                    changed.append(f"{r['film']} {dst}: {real}, not 0 (the pull of {r['pull_7d']} slipped)")
        # The latest reading at or after 7 days (or the latest at all, if none is that old).
        reads = [(t, rows[r["instagram_id"]]) for t, rows in readings if r["instagram_id"] in rows]
        if reads:
            late = [(t, x) for t, x in reads if (t - posted).total_seconds() >= 168 * 3600]
            t, x = (late or reads)[-1]
            r["follows"] = x.get("follows", "")
            r["profile_visits"] = ""  # no longer read (founder, 24 Dec 2026)
            r["non_follower_pct"] = x.get("non_follower_pct", "")
            r["men_18_24_pct"] = x.get("men_18-24", "")
            r["men_25_34_pct"] = x.get("men_25-34", "")
            r["reading_on"] = t.date().isoformat()
            r["reading_source"] = r["reading_source"] or "hand reading"
    return changed


def adopt_unknown_posts(led, today, days=14):
    """A post on Instagram that this system never scheduled (case R94: the old folder's jobs): its numbers are kept as a
    row with status `released` and tags_source `judgement`, which moves no belief and no slot (due.py skips it).
    Only posts of the last `days` days in the newest pull, with no ledger row for its ID or its posting time."""
    pulls = load_pulls(led.root, today)
    if not pulls:
        return []
    pulled, rows, _ = pulls[-1]
    added = []
    have_id = {r["instagram_id"] for r in led.rows if r["instagram_id"]}
    have_at = {r["release_at"][:16] for r in led.rows if r["release_at"]}
    first = first_booked(led.root)
    for m in sorted(rows.values(), key=lambda x: x.get("posted_ist", "")):
        at = (m.get("posted_ist") or "")[:16]
        if not at or m["ig_id"] in have_id or at in have_at or num(m.get("views")) <= 0:
            continue
        if (pulled - parse_time(at)).days > days:
            continue
        if booked_row_near(led, at):
            continue  # a booked reel's post, left to `fill` (two posts near one slot: neither is guessed)
        used = {int(r["film"][1:]) for r in led.rows if re.fullmatch(r"X\d{3}", r["film"])}
        film = "X%03d" % next(i for i in range(1, 1000) if i not in used)
        r = {c: "" for c in COLUMNS}
        r.update({c: "unknown" for c in TAG_COLS})
        default = OLD_TITLE if first and at < first else "a post this system did not make"
        r.update({"film": film, "title": (m.get("caption") or default)[:80], "status": "released",
                  "viewer": "other", "profile_line": "none", "tags_source": "judgement", "release_at": at,
                  "instagram_id": m["ig_id"], "link": m.get("permalink", ""), "confirmed_on": pulled.date().isoformat()})
        led.rows.append(r)
        added.append(f"{film} added: a post this system did not make ({at})")
    return added


OLD_TITLE = "an old-system reel, posted as booked before the switch"
NEAR_S = 600  # a booked reel goes up within a minute or two of its time; 10 minutes, and only the closest post (review 19:
# with 30 minutes a stranger's post at 18:25 became the booked 18:00 reel); alarms.py uses the same
BANDS = ("above", "usual", "below")


def verdict_form(text):
    """data/COLUMNS.md's one form of a verdict, `<views band>/<follows band or pending>`, or None. Also reads the
    sentences the host's agent wrote in December 2026 ("views above usual (6.71x), follows usual"), which no script
    could read, so no reel ever counted as a win (review 19)."""
    t = (text or "").strip().lower()
    m = re.fullmatch(r"(above|usual|below)\s*/\s*(above|usual|below|pending)(\s*\(.*\))?", t)  # a note in brackets may follow: "(late: no pull on its day)"
    if not m:
        m = re.match(r"views (above|usual|below)\b.*?\bfollows (above|usual|below|pending)\b", t)
    return f"{m.group(1)}/{m.group(2)}" if m else None


def in_form(v):
    """True when `v` is the form itself, alone or with a note in brackets after it."""
    f = verdict_form(v)
    return bool(f) and (v == f or v.startswith(f + " ("))


def mend_verdicts(led):
    """Before `fill`: a verdict written as a sentence is put in the one form; one with no 7-day views behind it is no
    verdict (S014 and S040, "28-day views 1,948; 7-day views missing") and is cleared."""
    changed = []
    for r in led.rows:
        v = r["verdict"]
        if not v or in_form(v):
            continue
        if verdict_form(v):
            r["verdict"] = verdict_form(v)
        elif not r["views_7d"]:
            r["verdict"], r["verdict_on"] = "", ""
        else:
            changed.append(f"{r['film']}: its verdict cannot be read ({v[:60]}); write it as above/usual/below for views, a slash, then follows")
            continue
        changed.append(f"{r['film']} verdict: {v[:60]!r} -> {r['verdict'] or 'none'!r}")
    return changed


def first_booked(root):
    """The first slot in data/old_booked.csv: a post before it was already up when the old system's list was taken,
    so it is the old system's own (founder, 23 Dec 2026: the old system makes nothing new, its bookings post on their own)."""
    bp = os.path.join(root, "data", "old_booked.csv")
    if not os.path.exists(bp):
        return ""
    return min((b["slot_ist"][:16] for b in csv.DictReader(open(bp, encoding="utf-8"))), default="")


def booked_row_near(led, at, film=None):
    """The `scheduled` row with no Instagram ID whose release time is within NEAR_S of `at`, or None."""
    t = parse_time(at)
    for r in led.rows:
        if r["status"] == "scheduled" and not r["instagram_id"] and r["release_at"] and (film is None or r["film"] == film):
            try:
                if abs((parse_time(r["release_at"][:16]) - t).total_seconds()) <= NEAR_S:
                    return r
            except ValueError:
                continue
    return None


def relink_booked(led):
    """Repairs before `fill`: a post adopted as an X row by mistake (before `fill` matched near times, 24 Dec
    2026: S126 posted 18:01 for 18:00 became X006) gives its ID and link to the booked row, and the X row goes; `fill`
    then fills the booked row's numbers. X rows posted before the old list's first slot are named as the old system's."""
    changed = []
    first = first_booked(led.root)
    for x in [r for r in led.rows if re.fullmatch(r"X\d{3}", r["film"]) and r["tags_source"] == "judgement"]:
        b = booked_row_near(led, x["release_at"][:16]) if x["release_at"] else None
        if b:
            b.update({"instagram_id": x["instagram_id"], "link": x["link"]})
            led.rows.remove(x)
            changed.append(f"{b['film']} linked to its post ({x['release_at'][:16]}); {x['film']} removed (it was {b['film']})")
        elif first and x["release_at"][:16] < first and x["title"] == "a post this system did not make":
            x["title"] = OLD_TITLE
            changed.append(f"{x['film']} named: {OLD_TITLE}")
    return changed


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


def usual_reel(rows, n=28):
    """Median 7-day views of the last n reels that have 7-day numbers."""
    done = sorted([r for r in rows if r["views_7d"]], key=lambda r: r["release_at"])[-n:]
    vals = sorted(num(r["views_7d"]) for r in done)
    if not vals:
        return None
    k = len(vals)
    return vals[k // 2] if k % 2 else (vals[k // 2 - 1] + vals[k // 2]) / 2


def import_booked(led, root, booked_path=None):
    """Story Z3 (decision 23 Dec 2026): every reel the old system booked in Business Suite gets a ledger row before the
    switch, not when it posts. One row per film in data/old_booked.csv that has none yet: status `scheduled`, release_at
    its booked time, tags_source `judgement` (it moves no belief and no slot). Its tags come from
    reels/scripts/<film>/old_tags.json where the computer wrote one from the old folder's files (read only); a tag the
    old files do not give is `unknown` (viewer `other`, profile_line `none`), as for the other old reels. The founder's
    rating (keep or archive) goes in founder_note. A film that already has a row is left alone, so a second run adds
    nothing. Returns the lines it adds."""
    import events as E
    if booked_path:
        tmp = {"film": "", "slot": "", "title": "", "verdict": ""}
        rows = []
        for b in csv.DictReader(open(booked_path, encoding="utf-8")):
            v = (b.get("verdict") or "").lower()
            rows.append({**tmp, "film": b["film"], "slot": (b.get("slot_ist") or "")[:16], "title": b.get("title", ""),
                         "verdict": "archive" if "archive" in v else "keep" if "keep" in v else v})
    else:
        rows = E.old_booked(root)
    lines = []
    for b in rows:
        if not b["film"] or led.get(b["film"]):
            continue
        r = {c: "" for c in COLUMNS}
        r.update({c: "unknown" for c in TAG_COLS})
        r.update({"viewer": "other", "profile_line": "none"})
        tp = os.path.join(root, "reels", "scripts", b["film"], "old_tags.json")
        src = "none: no tag sheet from the old folder"
        if os.path.isfile(tp):
            t = json.load(open(tp, encoding="utf-8"))
            for k, v in t.items():
                if k in COLUMNS and k not in ("film", "status", "release_at", "tags_source") and str(v) != "":
                    r[k] = str(v)
            src = "reels/scripts/" + b["film"] + "/old_tags.json"
        r.update({"film": b["film"], "title": r.get("title") or b["title"], "status": "scheduled", "release_at": b["slot"],
                  "slot": ("noon" if b["slot"][11:13] < "15" else "evening") if b["slot"] else "", "tags_source": "judgement",
                  "founder_note": f"old system's booking; rated {b['verdict']} (data/old_booked.csv)"})
        led.rows.append(r)
        lines.append(f"{b['film']} added: booked by the old system for {b['slot']}, tags from {src}")
    return lines


# ------------------------------------------------------------------ events (agent/SYNC.md section 4)
def row_from_made(root, f):
    """A new row as the making job's files describe it: reels/scripts/<film>/tags.json (reels/MAKING.md step 10)."""
    r = {c: "" for c in COLUMNS}
    r.update({"film": f, "status": "shelf", "tags_source": "made"})
    tags = os.path.join(root, "reels", "scripts", f, "tags.json")
    if os.path.isfile(tags):
        for k, v in json.load(open(tags, encoding="utf-8")).items():
            if k in COLUMNS and k not in ("film", "status"):
                r[k] = str(v)
    return r


def apply_events(led, root, now):
    """Apply the computer's and the desk's events to the ledger. Safe to run twice: the ledger columns are worked
    out from the whole event history each time (events.state), so a second run changes nothing; APPLIED.csv lists
    each applied id once. Returns a list of lines saying what changed, and writes data/events/STATE.json for the
    other jobs (held, ignored, away, failed, rule and list answers)."""
    import events as E
    lines = []
    known = {r["film"] for r in led.rows}
    st = E.state(root, known)
    # a yes made stale by a re-cut is voided by the host: kept, never deleted (R40)
    for yid in st["stale_yes"]:
        y = next(e for e in st["events"] if e["id"] == yid)
        name = E.write(root, now, "host", "void", y["film"], "ledger.py", detail={"voids": yid, "why": "re-cut after the yes"})
        lines.append(f"void {y['film']}: its yes {yid} is for an older cut ({name})")
    if st["stale_yes"]:
        st = E.state(root, known)
    refused = {}
    for f, s in sorted(st["films"].items()):
        r = led.get(f)
        if not r or (r["status"] == "refused" and s["made"]):
            if not s["made"]:
                continue
            new_row = row_from_made(root, f)
            problems = check_row(new_row, allowed_values(root), root)
            if r:  # refused before: tried again from its files, in case the computer has fixed them
                if problems:
                    refused[f] = problems
                    continue
                r.update(new_row)
                lines.append(f"{f}: no longer refused; its files now pass, it waits at the desk")
            else:
                if problems:  # E3: a reel with tags or its beat map missing never reaches the desk
                    new_row["status"] = "refused"
                    refused[f] = problems
                    lines.append(f"refused {f}: " + "; ".join(problems))
                led.rows.append(new_row)
                r = new_row
                if not problems:
                    lines.append(f"new row {f} from its made event")
            if r["status"] == "refused":
                continue
        before = dict(r)
        r["yes_at"] = s["yes"]["at"] if s["yes"] else ""
        e = s["status_event"]
        if e and r["status"] in ("making", "shelf", "scheduled", "dropped"):
            d = e.get("detail") or {}
            if e["type"] == "scheduled":
                r["status"], r["release_at"] = "scheduled", (d.get("slot") if isinstance(d, dict) else "") or r["release_at"]
            elif e["type"] == "unscheduled" and isinstance(d, dict) and d.get("to") == "drafts":
                # an old booked reel moved to Business Suite's Drafts (founder's DRAFT at the desk): kept there, never posted by us
                r["status"], r["release_at"] = "dropped", ""
                note = f"moved to Drafts in Business Suite on {e['at']} (was booked for {d.get('slot', '')}; replaced by {d.get('for', '')})"
                if note not in r["founder_note"]:
                    r["founder_note"] = "; ".join(x for x in (r["founder_note"], note) if x)
            elif e["type"] == "unscheduled":
                r["status"], r["release_at"] = "shelf", ""
            elif e["type"] == "no":
                to = (d.get("to") if isinstance(d, dict) else "") or ("drop" if "drop" in (e.get("words") or "").lower() else "shelf")
                r["status"] = "dropped" if to == "drop" else "shelf"
                if r["status"] == "shelf":
                    r["release_at"] = ""
        if s["deleted"] and r["status"] == "confirmed":
            r["files_deleted_on"] = s["deleted"]["at"][:10]
        if s["notes"]:
            r["founder_note"] = "; ".join(n for n in s["notes"] if n)
        changed = [c for c in COLUMNS if before.get(c, "") != r.get(c, "")]
        if changed and before.get("film"):
            lines.append(f"{f}: " + ", ".join(f"{c} {before.get(c, '')!r} -> {r[c]!r}" for c in changed))
    # the record of what was applied
    ap = os.path.join(E.folder(root), "APPLIED.csv")
    seen = set()
    if os.path.exists(ap):
        seen = {x["id"] for x in csv.DictReader(open(ap, encoding="utf-8"))}
    held, ignored = set(st["held"]), dict(st["ignored"])
    new = [e for e in st["events"] if e["id"] not in seen and e["id"] not in held]
    if new:
        first = not os.path.exists(ap)
        with open(ap, "a", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh, lineterminator="\n")
            if first:
                w.writerow(["id", "applied_at", "result"])
            for e in new:
                w.writerow([e["id"], now.strftime("%Y-%m-%d %H:%M"), "ignored: " + ignored[e["id"]] if e["id"] in ignored else "applied"])
        lines.append(f"{len(new)} events applied")
    for i in st["held"]:
        lines.append(f"held {i}: its film is not known yet")
    for i, why in st["ignored"]:
        lines.append(f"ignored {i}: {why}")
    for b in st["broken"]:
        lines.append(f"broken {b}: does not read as an event")

    def mended(e):  # the same reel's job worked later: an agent reading this page must not tell it as a failure (25 Dec 2026)
        good = st["films"].get(e["film"], {}).get("last_good")
        return bool(good and (good["at"], good["id"]) > (e["at"], e["id"]))
    summary = {"refused": refused, "approved": {f: s["yes"]["at"] for f, s in st["films"].items() if s["yes"]},
               "held": st["held"], "ignored": st["ignored"], "broken": st["broken"],
               "away": [{"from": (e.get("detail") or {}).get("from"), "to": (e.get("detail") or {}).get("to"), "id": e["id"]} for e in st["away"]],
               "failed": [{"film": e["film"], "at": e["at"], "detail": e.get("detail"), "id": e["id"]}
                          for e in st["failed"] if not mended(e)],
               "rule_yes": [e["film"] for e in st["rule_yes"]], "rule_no": [e["film"] for e in st["rule_no"]],
               "list_yes": [{"at": e["at"], "detail": e.get("detail")} for e in st["list_yes"]],
               "last_computer_event": st["last_computer_at"]}
    os.makedirs(E.folder(root), exist_ok=True)
    with open(os.path.join(E.folder(root), "STATE.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=1, ensure_ascii=False)
    return lines


# ------------------------------------------------------------------ commands
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add")
    for c in COLUMNS:
        a.add_argument("--" + c.replace("_", "-"), dest=c, default="")
    f = sub.add_parser("fill")
    f.add_argument("--today", default=dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30))).date().isoformat())
    s = sub.add_parser("set")
    s.add_argument("--film", required=True)
    s.add_argument("--col", required=True)
    s.add_argument("--value", required=True)
    sub.add_parser("check")
    ib = sub.add_parser("import-booked")
    ib.add_argument("--booked")
    pc = sub.add_parser("precheck")
    pc.add_argument("--film", required=True)
    e = sub.add_parser("apply-events")
    e.add_argument("--now", default=dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30))).replace(tzinfo=None).strftime("%Y-%m-%d %H:%M"))
    args = ap.parse_args(argv)
    led = Ledger(args.root)

    if args.cmd == "add":
        row = {c: getattr(args, c) for c in COLUMNS}
        if not row["film"]:
            die("--film is required")
        if led.get(row["film"]):
            die(f"{row['film']} is already in the ledger")
        row["status"] = row["status"] or "making"
        row["tags_source"] = row["tags_source"] or "made"
        problems = check_row(row, allowed_values(args.root), args.root)
        if problems:
            die(f"refused {row['film']}:\n  - " + "\n  - ".join(problems))
        led.rows.append(row)
        led.save()
        print(f"added {row['film']}")
    elif args.cmd == "fill":
        changed = mend_verdicts(led) + relink_booked(led)
        changed += fill(led, dt.date.fromisoformat(args.today))
        changed += adopt_unknown_posts(led, dt.date.fromisoformat(args.today))
        led.save()
        print(f"filled {len(changed)} items" + ("".join(f"\n  {c}" for c in changed[:40])))
        for s in dict.fromkeys(SKIPPED):
            print("  skipped " + s)
    elif args.cmd == "set":
        r = led.get(args.film)
        if not r:
            die(f"{args.film} is not in the ledger")
        if args.col not in COLUMNS:
            die(f"{args.col} is not a ledger column (data/COLUMNS.md)")
        if args.col == "verdict" and args.value and not in_form(args.value):
            die(f"a verdict has one form (data/COLUMNS.md): views band / follows band, each above, usual or below, or pending "
                f"for follows, for example above/usual; {args.value!r} is not in it. The numbers go in learning/verdicts/.")
        r[args.col] = args.value
        led.save()
        print(f"{args.film}.{args.col} = {args.value}")
    elif args.cmd == "apply-events":
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        lines = apply_events(led, args.root, parse_time(args.now))
        led.save()
        print("apply-events: " + ("\n  ".join([""] + lines) if lines else "nothing new"))
    elif args.cmd == "import-booked":
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        lines = import_booked(led, args.root, args.booked)
        rules = allowed_values(args.root)
        bad = [f"{r['film']}: " + "; ".join(p) for r in led.rows if r["tags_source"] == "judgement" and r["status"] == "scheduled"
               for p in [check_row(r, rules, args.root)] if p]
        if bad:
            die("import-booked: rows would not pass the check, nothing written:\n  " + "\n  ".join(bad))
        led.save()
        print("import-booked: " + ("\n  ".join([""] + lines) if lines else "nothing new"))
    elif args.cmd == "precheck":
        problems = check_row(row_from_made(args.root, args.film), allowed_values(args.root), args.root)
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import gate1  # gate 1: advice, a party named, a number with one source (reels/FACTS.md)
        problems += gate1.check_film(args.root, args.film)
        if problems:
            die(f"refused {args.film} (fix these before its made event):\n  - " + "\n  - ".join(problems))
        print(f"{args.film}: tags and text files complete; it may be offered")
    elif args.cmd == "check":
        rules = allowed_values(args.root)
        bad = 0
        for r in led.rows:
            if r["status"] == "refused":
                print(f"{r['film']}: refused (never reached the desk); waits for its files to be fixed")
                continue
            p = check_row(r, rules, args.root)
            if p:
                bad += 1
                print(f"{r['film']}: " + "; ".join(p))
        print(f"{len(led.rows)} rows, {bad} with problems")
        sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
