"""The nightly update: a script counts every fact and writes the draft; the AI only adds what it found (reports/FORMATS.md).

Usage (from the folder root; --root <folder> for a test folder):
  python -I _tools/nightly.py draft --now "YYYY-MM-DD HH:MM"   write reports/daily/<day>.md, all seven parts, and print the
                                                               jobs' own notes, which are for the agent, not for the founder
  python -I _tools/nightly.py check --now "..."                say what is wrong with the page as it stands (exit 1)
  python -I _tools/nightly.py send --now "..."                 check it, then add it to the outbox, once a day
  python -I _tools/nightly.py send --now "..." --or-draft      the host's last step (host_run.sh): if no update was sent
                                                               today, send the page if it passes, else the script's own draft

Last updated: 24 Dec 2026 · first version (founder, 24 Dec 2026: the update of 23 Dec named the wrong weekday and wrong
posting days, sent him the job notes, and said "nothing for now" beside a request for his yes)

Every line of the draft stays as the script wrote it. The agent may only ADD lines starting "- " to parts 3, 4 and 7, and
each added line is held to reports/PLAIN.md: no word from the system's insides, a reel named with its title, a weekday
that fits its date, a posting day and an age that fit the reel. Dates are India time.
"""
import argparse
import csv
import datetime as dt
import json
import os
import re
import subprocess
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
import build_scoreboard as B  # noqa: E402
import desk as D  # noqa: E402
import events as E  # noqa: E402
import ledger as L  # noqa: E402
import outbox as O  # noqa: E402
import week_page as W  # noqa: E402

PARTS = ["1. Today's reels", "2. The page", "3. Reels that reached a check today", "4. What the agent did today",
         "5. What it needs from you", "6. Tomorrow", "7. What failed"]
OPEN_PARTS = (3, 4, 7)  # the parts the agent may add lines to
MONTHS = "jan feb mar apr may jun jul aug sep oct nov dec".split()
DAYS = "mon tue wed thu fri sat sun".split()
# the "Never" column of reports/PLAIN.md: what a line may not say, and what the script says instead in lines it takes over
WORDS = [
    (r"\bthe desk\b", "the approval screen on your computer"), (r"\b(outbox|sent\.csv)( row)?s?\b", "message list"),
    (r"\bledger\b", "list of reels"), (r"\b(48-hour|early) read\b", "check 2 days after posting"),
    (r"\b7-day verdict\b", "check 7 days after posting"), (r"\b28-day check\b", "check 4 weeks after posting"),
    (r"\busual reel\b", "normal reel"), (r"\b(\d+(?:\.\d+)?)x usual\b", r"\1 times a normal reel"),
    (r"\b(belief )?P-\d+\b", "one lesson we are testing"), (r"\bbelief(s?)\b", r"lesson\1 we are testing"), (r"\b(make|follow-up) request\b", "plan for a new reel"),
    (r"\bfollow-up\b", "new reel on the same subject"), (r"\bapproved shelf\b", "reels you have said yes to"),
    (r"\bshelf\b", "finished reels waiting"), (r"\bslot(s?)\b", r"posting time\1"), (r"\bskip rate\b", "share who swiped away"),
    (r"\bthe old folder\b", "the old reel system"), (r"\bpull request\b", "proposed change"),
]
JOB_LOG = re.compile(r"^\W*(the )?(daily|verdict|early[- ]read|weekly|monthly|graph|readings?|scouting|ping|sources)\b.{0,12}\b"
                     r"(run|job|\d{4}-\d\d-\d\d)", re.I)
TROUBLE = re.compile(r"\b(fail\w*|could not|cannot|error|refused|missing|not reached|flagged|did not)\b", re.I)


def day(d):
    return f"{d:%a} {d.day} {d:%b}"


def when(t):
    return f"{day(t)}, {t:%H:%M}"


def title_of(r):
    """The film number and title; a title the old system cut at 60 characters ends at its last whole word."""
    t = (r.get("title") or "").strip()
    if len(t) >= 60 and t[-1] not in ".?!…":
        t = t.rsplit(" ", 1)[0] + "…"
    return f"{r['film']} · {t}" if t else f"{r['film']} · (no title yet)"


def humanize(text, titles):
    """A line another job wrote, in words he can read: dates, reels and the system's own words."""
    def d(m):
        x = dt.datetime(*map(int, m.group(1, 2, 3)))
        return day(x) + (f", {m.group(4)}" if m.group(4) else "")
    t = re.sub(r"(\d{4})-(\d\d)-(\d\d)(?:[ T](\d\d:\d\d))?", d, " ".join(text.split()))
    for f, name in titles.items():
        t = re.sub(rf"\b{re.escape(f)}(?! ·)(?!\w)('s)?", lambda m, n=name: n + (":" if m.group(1) else ""), t) if f in t else t
    for a, b in WORDS:
        t = re.sub(a, b, t, flags=re.I)
    return t


def why_refused(why, titles):
    """The ledger's reasons for refusing a reel, in one short phrase (R19): the count of empty details, the files by name."""
    empty = [x.split(" is empty")[0].replace("_", " ") for x in why if " is empty" in x]
    files = [m.group(1) for x in why for m in [re.search(r"(\w+)\.\w+ is missing", x)] if m]
    rest = [x for x in why if " is empty" not in x and not re.search(r"\.\w+ is missing", x)]
    some = lambda xs: ", ".join(xs[:3]) + (f" and {len(xs) - 3} more" if len(xs) > 3 else "")  # noqa: E731
    out = [f"{len(empty)} detail{'s' if len(empty) != 1 else ''} about it {'are' if len(empty) != 1 else 'is'} not filled in ({some(empty)})"] if empty else []
    if files:
        out.append(f"{len(files)} of its text files {'are' if len(files) != 1 else 'is'} missing ({', '.join(files)})")
    for x in rest[:2]:
        out.append(humanize(re.sub(r"\b[\w./-]+/([\w-]+)\.\w+", r"its file \1", x), titles)[:150])
    return "; ".join(out + ([f"and {len(rest) - 2} more reasons"] if len(rest) > 2 else []))


def is_update(r):
    return r["kind"] == "update" and r["channel"] != "nightly" and "nightly update" in r["text"].strip().splitlines()[0].lower()


def tool(root, script, *a):
    r = subprocess.run([sys.executable, "-X", "utf8", "-I", "-B", os.path.join(root, "_tools", script), *a],
                       capture_output=True, text=True, encoding="utf-8")
    return [x.strip() for x in r.stdout.splitlines() if x.strip()] if r.returncode == 0 else []


def facts(root, now):
    """(headline, {part number: [lines]}, last line, the jobs' notes for the agent)."""
    today, led = now.date(), L.Ledger(root)
    st = E.state(root, {r["film"] for r in led.rows})
    titles = {r["film"]: title_of(r) for r in led.rows if r["film"]}
    for b in E.old_booked(root):
        titles.setdefault(b["film"], title_of(b))
    name = lambda f: titles.get(f, f"{f} · (no title yet)")  # noqa: E731
    posted = [r for r in led.rows if r["status"] in ("confirmed", "released") and r["release_at"]]
    usual = L.usual_reel(posted)
    normal = f"a normal reel of ours gets about {usual:,.0f} in its first week" if usual else "no normal reel to compare with yet"
    pulls = L.load_pulls(root, today)
    pull = pulls[-1] if pulls and pulls[-1][0].date() == today else None
    ob = O.rows(root)
    last = max((r["when"] for r in ob if is_update(r) and r["when"][:10] < today.isoformat()), default="")
    since = max(last, f"{now - dt.timedelta(days=7):%Y-%m-%d %H:%M}") if last else f"{now - dt.timedelta(days=1):%Y-%m-%d %H:%M}"
    new = [r for r in ob if since < r["when"] <= f"{now:%Y-%m-%d %H:%M}"]
    p, notes = {i: [] for i in range(1, 8)}, []

    def times(v):
        return f"about {v / usual:.1f} times a normal reel's whole first week" if usual else "with nothing to compare it to yet"

    # 1. today's reels, and the first numbers of yesterday's
    gone = E.drafted(st["events"])
    for r in sorted(led.rows, key=lambda r: r["release_at"]):
        if r["release_at"][:10] == today.isoformat() and r["status"] in ("scheduled", "released", "confirmed") and r["film"] not in gone:
            t = L.parse_time(r["release_at"])
            p[1].append(f"{name(r['film'])}: " + (f"planned for {t:%H:%M} today." if t <= now else f"still to come, at {t:%H:%M} today."))
    if p[1]:
        p[1].append("Whether each one went up, and its first numbers, come with tomorrow's 08:00 numbers.")
    else:
        p[1].append("No reel was planned for today.")
    if pull:
        for r in posted:
            x = pull[1].get(r["instagram_id"])
            if x and r["release_at"][:10] == (today - dt.timedelta(days=1)).isoformat():
                v = L.num(x.get("views"))
                p[1].append(f"{name(r['film'])} (posted {when(L.parse_time(r['release_at']))}): {v:,.0f} views by {pull[0]:%H:%M} today; {normal}.")

    # 2. the page
    hist = B.followers(root, today)
    f_now = hist[-1][1] if hist else None
    if hist:
        d, _ = hist[-1]
        line = f"{f_now:,} followers" + ("" if d == today else f" on {day(d)}; no new number has come since")
        change = lambda h: f"{f_now - h[1]:+d} since {day(h[0])}" if f_now != h[1] else f"no change since {day(h[0])}"  # noqa: E731
        bits = [change(hist[-2])] if len(hist) > 1 else []
        week = [h for h in hist if h[0] <= today - dt.timedelta(days=7)]
        if week:
            bits.append(change(week[-1]))
        p[2].append(line + (f" ({', '.join(bits)})." if bits else "."))
        nxt = next(((n, e, t) for n, e, t in B.milestones(root)[1] if e >= today), None)
        if nxt:
            left = max((nxt[1] - today).days, 1)
            need = (nxt[2] - f_now) / left
            line = f"The next goal is {nxt[2]:,} followers by {day(nxt[1])} {nxt[1].year}, {left} day{'s' if left != 1 else ''} from now. "
            if need <= 0:
                line += "It is already reached."
            else:
                line += f"That needs about {need:,.0f} new followers a day"
                if week:
                    per = (f_now - week[-1][1]) / max((d - week[-1][0]).days, 1)
                    line += f"; the last week brought {per:.1f} a day, so we are {'on pace' if per >= need else 'behind'}"
                line += "."
            p[2].append(line)
    else:
        p[2].append("No follower number has come yet.")

    # 3. the reels whose check came with today's numbers
    for col, pc, words, due in (("views_48h", "pull_48h", "2 days", 2), ("views_7d", "pull_7d", "7 days", 7), ("views_28d", "pull_28d", "4 weeks", 28)):
        for r in led.rows:
            if r.get(pc, "")[:10] == today.isoformat() and r.get(col) and r["release_at"]:
                v = L.num(r[col])
                up = L.parse_time(r["release_at"])
                got = L.parse_time(r[pc]) if len(r[pc]) >= 16 else dt.datetime.combine(today, dt.time(8))
                late = got - up > dt.timedelta(days=due + 1)  # the first morning after it was due had no numbers (R16)
                p[3].append(f"{name(r['film'])} (posted {when(up)}): {v:,.0f} views at the check {words} "
                            f"after posting{' (done late)' if late else ''}, {times(v)}." + (" That is a hit." if col == "views_48h" and r.get("hit") == "yes" else ""))
    if not p[3]:
        p[3].append("No reel reached its 2-day, 7-day or 4-week check today.")

    # 4. what the agent did
    if pull:
        p[4].append(f"Took the numbers of {len(pull[1])} reels from Instagram at {pull[0]:%H:%M}.")
    src = [r for r in new if r["channel"] == "nightly" and r["when"][:10] == today.isoformat() and re.match(r"sources\b", r["text"], re.I)]
    failed = p[7]
    if src:
        m = re.search(r"\bread\s*:(.*?)(?:;\s*not reached\s*:(.*))?$", " ".join(src[-1]["text"].split()), re.I)
        got = [(x or "").strip(" .;") for x in (m.groups() if m else ("", ""))]
        nothing = re.compile(r"^(none\b.*|nothing|-|)$", re.I)
        if not nothing.match(got[0]):
            p[4].append(f"Read these outside pages for new topics: {humanize(got[0], titles)}.")
        if not nothing.match(got[1]):
            everything = re.match(r"all\b", got[1], re.I)
            failed.append("No outside page could be read for new topics today." if everything else
                          f"These outside pages could not be read for new topics: {humanize(got[1], titles)}.")
    said = {"yes": "yes", "no": "no", "change": "change"}
    for e in st["events"]:
        if e["at"][:10] == today.isoformat() and e["type"] in said and e.get("film") in titles and not E.founder_origin(e):
            p[4].append(f"Took your answer on {name(e['film'])}: {said[e['type']]}.")
    for e in st["events"]:  # what the posting run did on Instagram, with his yes
        d = e.get("detail") if isinstance(e.get("detail"), dict) else {}
        if e["at"][:10] == today.isoformat() and e["type"] == "scheduled" and e.get("film") in titles and d.get("slot"):
            p[4].append(f"Booked on Instagram: {name(e['film'])}, for {when(L.parse_time(d['slot']))}.")
        elif e["at"][:10] == today.isoformat() and e["type"] == "unscheduled" and d.get("to") == "drafts":
            p[4].append(f"Moved to Drafts on Instagram: {name(e['film'])}.")
    seen = set()
    for r in new:
        if r["kind"] == "notice":
            h = r["text"].strip().splitlines()[0]
            if h not in seen and not h.startswith("CHANGE ·"):  # that old form has no headline to quote
                seen.add(h)
                p[4].append(f"Told you: \"{humanize(h, titles)}\".")
    if not p[4]:
        p[4].append("Nothing beyond its checks.")

    # 5. what waits for him, counted the way the approval screen counts it
    items, _ = D.waiting(root)
    n = 0
    for w in items:
        t = L.parse_time(w["slot"]) if w["slot"] else None
        if t and t <= now:
            continue
        n += 1
        p[5].append(f"The reel {name(w['film'])} is finished. " + (
            f"Your yes is needed by {when(w['due'])}; with it the reel posts on {when(t)}, without it that time goes to another reel or stays empty."
            if t else "It has no posting time yet, so there is no deadline; with your yes it can be given one.")
            + f" Type: YES {w['film']}, or NO {w['film']} shelf <why>.")
    for b, other, said in D.booked_asks(root, now, st):
        if not said:
            n += 1
            p[5].append(f"The older reel {name(b['film'])} is booked for {when(L.parse_time(b['slot']))}, where {name(other[0])} is planned. "
                        f"With your answer the older one goes to Drafts on Instagram; without it the older one posts. Type: DRAFT {b['film']}")
    listed = O.cleanup_waiting(root)
    if listed:
        n += 1
        p[5].append(f"The video files of {len(listed['detail']['folders'])} reels already live on Instagram can be deleted from your computer; "
                    f"until you answer they stay. Type: YES LIST {listed['detail']['date']}")
    if n:
        p[5].append(O.how("the line shown"))
    else:
        p[5].append("Nothing needs your decision.")

    # 6. tomorrow, from the week page
    tom = today + dt.timedelta(days=1)
    slots = {s: c for pg in W.pages(root).values() for s, c in pg["slots"].items() if s[:10] == tom.isoformat()}
    away = O.is_away(root, dt.datetime.combine(tom, dt.time(12)))
    p[6].append(f"{tom:%A} {tom.day} {tom:%B}:")
    waits = {w["film"] for w in items}
    for s in sorted(slots) or [f"{tom} {t}" for t in W.TIMES]:
        c = slots.get(s, {"film": "", "note": ""})
        f, r = c["film"], led.get(c["film"]) or {} if c["film"] else {}
        if f:
            state = ("it still needs your yes, see part 5" if f in waits else "booked on Instagram" if r.get("status") == "scheduled"
                     else "you said yes; it is not booked on Instagram yet" if r.get("yes_at") else "planned")
            p[6].append(f"{s[11:]}: {name(f)} ({state}).")
        else:
            p[6].append(f"{s[11:]}: empty, " + ("because you are away." if away else "because no finished reel with your yes fits it."))

    # 7. every failure
    ask = False
    base = os.path.join(root, "data", "pulls")
    if not pull:
        failed.append("This morning's numbers from Instagram did not arrive, so the checks due today wait. No number was guessed.")
    for r in led.rows:
        if pull and r["status"] == "scheduled" and r["release_at"] and r["film"] not in gone and not r["confirmed_on"]:
            t = L.parse_time(r["release_at"])
            if t < pull[0] and pull[0] - t < dt.timedelta(days=7):  # R17
                failed.append(f"{name(r['film'])} was planned for {when(t)}, but this morning's numbers from Instagram do not show it. "
                              "Look at your page: if it is not there, ask Claude in the project chat.")
                ask = True
    for i in st["held"]:  # R91
        e = next((x for x in st["events"] if x["id"] == i), None)
        if e and e.get("film"):
            failed.append(f"An answer or a step for {name(e['film'])} came before the reel itself was known here. It is kept, and counts once the reel arrives.")
    first = min((f[:10] for f in os.listdir(os.path.join(root, "reports", "daily")) if re.match(r"\d{4}-\d\d-\d\d\.md$", f)), default="") \
        if os.path.isdir(os.path.join(root, "reports", "daily")) else ""
    for i in range(7, 0, -1):
        x = (today - dt.timedelta(days=i)).isoformat()
        page = os.path.join(root, "reports", "daily", x + ".md")
        text = open(page, encoding="utf-8").read() if os.path.exists(page) else ""
        ran = os.path.isdir(os.path.join(base, x)) or os.path.exists(os.path.join(base, f"FAILED-{x}.txt"))
        if first and x > first and not ran and (not text or f"written on {today}" in text or f"written on {day(today)}" in text):
            failed.append(f"The machine that runs the agent was down all of {day(dt.date.fromisoformat(x))}, so that day has no numbers of its own.")
            if not text:
                notes.append(f"write the late page of {x} (agent/jobs/nightly.md, 'A day the host was down')")
    if os.path.exists(os.path.join(root, "PAUSE")):
        failed.append("The system is paused: only the morning numbers, this update and the alarms run.")
    lc = st.get("last_computer_at")
    shelf = [r for r in led.rows if r["status"] == "shelf" and r["yes_at"]]
    if lc and not O.is_away(root, now) and lc[:10] < today.isoformat():
        ready = [r for r in led.rows if r["status"] == "scheduled" and r["release_at"] > f"{now:%Y-%m-%d %H:%M}" and r["film"] not in gone]
        failed.append(f"Your computer has sent nothing since {when(L.parse_time(lc))}, so it may have been off. "
                      + f"{len(shelf)} finished reel{'s' if len(shelf) != 1 else ''} with your yes {'are' if len(shelf) != 1 else 'is'} waiting for a posting time. "
                      + (f"{len(ready)} reel{'s are' if len(ready) != 1 else ' is'} already booked on Instagram, {'the last ' if len(ready) != 1 else ''}for {when(L.parse_time(max(r['release_at'] for r in ready)))}; {'those post' if len(ready) != 1 else 'it posts'} without it."
                         if ready else "No reel is booked on Instagram ahead, so nothing new posts until it is on."))
    sp = os.path.join(root, "data", "events", "STATE.json")
    for f, why in (json.load(open(sp, encoding="utf-8")).get("refused", {}) if os.path.exists(sp) else {}).items():
        failed.append(f"The reel {name(f)} was not accepted, because {why_refused(why if isinstance(why, list) else [str(why)], titles)}. Ask Claude in the project chat to mend it.")
        ask = True
    ap = os.path.join(root, "reports", "ALARMS.csv")
    over = [x["text"] for x in csv.DictReader(open(ap, encoding="utf-8")) if x["status"] == "fixed"] if os.path.exists(ap) else []
    done = {}
    for e in st["events"]:
        if e["type"] in ("scheduled", "unscheduled"):
            done[e["film"]] = max(done.get(e["film"], ""), e["at"])
    for e in st["failed"]:
        if e["at"] > since and done.get(e["film"], "") <= e["at"]:
            failed.append(f"A posting step for {name(e['film'])} did not finish on {when(L.parse_time(e['at']))}. Ask Claude in the project chat what is left to do.")
            ask = True
    for r in new:
        t = r["text"].strip()
        m = re.match(r"The (\S+) job wrote more than its job allows", t)
        if m:
            failed.append(f"The work of one job ({m.group(1)}, {when(L.parse_time(r['when']))}) went past what it may write, so it was put aside and is not live. Ask Claude in the project chat.")
            ask = True
        elif r["kind"] == "alarm" and r["channel"] != "nightly":
            h = re.sub(r"^(ALARM: |Still true since [\d-]+: )+", "", t.splitlines()[0])
            h = re.split(r"(?<=[.)])\.? (?=The |This |If )", h)[0].rstrip(".")  # its first sentence; he has the message itself
            if not h.startswith("FIXED") and h not in seen:
                seen.add(h)
                failed.append(f"An alarm at {when(L.parse_time(r['when']))}: {humanize(h, titles)}."
                              + (" It is no longer true." if any(h in x for x in over) else ""))
        elif r["channel"] == "nightly" and r not in src:
            m = re.match(r"A page needs mending.*?: ([\w./-]+\.md) (.*?)\. The host", t, re.S)
            if m:
                failed.append(f"One of the system's pages needs mending: it {humanize(m.group(2), titles)}. The day's numbers were still saved. "
                              f"Nothing mends it by itself: ask Claude in the project chat. ({m.group(1)})")
                ask = True
            elif t.startswith("The folder check failed: ") and any(x["text"].startswith("A page needs mending") for x in new):
                notes.append(t)  # the same page, told above in plain words
            elif JOB_LOG.match(t):
                notes.append(("SOUNDS LIKE A FAILURE: " if TROUBLE.search(t) else "") + t)
            else:
                line = humanize(t.replace("\n", " "), titles)
                line = line[:1].upper() + line[1:]
                ask = ask or "tell Claude" in line or "ask Claude" in line
                (failed.append(line) if not problems_in(line, now, led, titles) else notes.append("SOUNDS LIKE A FAILURE: " + t))
    last_day = last[:10] or (today - dt.timedelta(days=1)).isoformat()
    for x in tool(root, "old_folder.py", "report", "--root", root, "--since", last_day):
        if re.search(r"\d\d:\d\d", x):
            failed.append(humanize(x, titles))
    for x in tool(root, "send_outbox.py", "--root", root, "--fallbacks", (today - dt.timedelta(days=1)).isoformat()):
        if re.search(r"\d\d:\d\d", x):
            failed.append("A message could not be sent on WhatsApp and went by email instead: " + humanize(x, titles))
    p[7] = list(dict.fromkeys(failed)) or ["Nothing."]
    p = {i: [x if len(x) <= 500 else x[:480].rsplit(" ", 1)[0] + " …" for x in xs] for i, xs in p.items()}
    ask = ask and p[7] != ["Nothing."]

    head = f"Nightly update, {day(today)} {today.year}"
    head = f"Needs your decision: {n} thing{'s' if n != 1 else ''} ({head[0].lower() + head[1:]})" if n else head
    end = (f"What you need to do: your decision is needed on {n} thing{'s' if n != 1 else ''}. Part 5 says what and how to answer."
           + (" Also ask Claude in the project chat about what part 7 names." if ask else "") if n else
           "What you need to do: ask Claude in the project chat about what part 7 names. Nothing needs your decision." if ask else
           "What you need to do: nothing. This is for your information.")
    return head, p, end, notes


def problems_in(line, now, led=None, titles=None):
    """What reports/PLAIN.md holds against one line."""
    out = [f'"{m.group(0)}" is a word from the system\'s insides' for a, _ in WORDS for m in [re.search(a, line, re.I)] if m]
    body = re.sub(r"\s*\([\w./-]+\)\s*$", "", line)  # one path may stand in brackets at the very end
    out += [f"a file name ({x})" for x in re.findall(r"[\w/-]+\.(?:md|py|csv|json|sh|txt)\b", body)]
    for w, d, mon, y in ((m.group(1), m.group(2), m.group(3), m.group(4)) for m in re.finditer(
            r"\b(Mon|Tue|Wed|Thu|Fri|Sat|Sun)[a-z]*,? (\d{1,2})(?:st|nd|rd|th)? (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*(?: (\d{4}))?", line, re.I)):
        m_no = MONTHS.index(mon.lower()) + 1
        years = [int(y)] if y else [now.year - 1, now.year, now.year + 1]
        try:
            near = min((dt.date(v, m_no, int(d)) for v in years), key=lambda x: abs((x - now.date()).days))
        except ValueError:
            out.append(f"{d} {mon} is not a date")
            continue
        if DAYS[near.weekday()] != w.lower()[:3]:
            out.append(f"{w} {d} {mon} is wrong: {d} {mon} is a {near:%A}")
    for f in re.findall(r"(?<![\w-])([A-Z]{1,2}\d{2,3}[A-Za-z]?)\b(?! ·)", line):
        if titles and f in titles and not re.search(rf"\b{f} · ", line):
            out.append(f"{f} is named without its title")
    films = [f for f in (titles or {}) if re.search(rf"\b{re.escape(f)} · ", line)]
    r = led.get(films[0]) if led is not None and len(films) == 1 else None
    if r and r["release_at"] and r["status"] in ("released", "confirmed"):
        up = L.parse_time(r["release_at"]).date()
        m = re.search(r"\bposted (?:on )?(?:[A-Za-z]+,? )?(\d{1,2}) ([A-Za-z]{3})", line)
        if m and (int(m.group(1)), m.group(2).lower()) != (up.day, MONTHS[up.month - 1]):
            out.append(f"{films[0]} was posted on {day(up)}, not {m.group(1)} {m.group(2)}")
        m = re.search(r"\b(\d+) days? (?:old|ago)\b", line)
        if m and abs((now.date() - up).days - int(m.group(1))) > 0:
            out.append(f"{films[0]} was posted {(now.date() - up).days} days ago, not {m.group(1)}")
    if re.match(r"\W*last updated\b", line, re.I):
        out.append("a page's history line")
    if len(line) > 500:
        out.append("longer than 500 characters")
    return out


def render(head, p, end):
    out = [head, ""]
    for i, h in enumerate(PARTS, 1):
        out += [h, ""] + [f"- {x}" for x in p[i]] + [""]
    return "\n".join(out + [end])


def page_path(root, now):
    return os.path.join(root, "reports", "daily", f"{now:%Y-%m-%d}.md")


def save(root, now, text):
    head, _, body = text.partition("\n")
    p = page_path(root, now)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8", newline="\n").write(
        f"# {head}\n\nLast updated: {now:%d %b %Y} · the update of {now:%H:%M}, drafted by `_tools/nightly.py`\n{body}\n")


def message(root, now):
    """The page as he gets it: without the page's own heading mark and history line."""
    p = page_path(root, now)
    if not os.path.exists(p):
        return None
    lines = open(p, encoding="utf-8").read().strip().splitlines()
    if lines and lines[0].startswith("# "):
        lines[0] = lines[0][2:]
    if len(lines) > 2 and lines[2].startswith("Last updated:"):  # its own place only: a copied one lower down is a fault
        del lines[2:4]
    return "\n".join(lines)


def problems(root, now, text):
    """Every way the page differs from the draft, other than good lines added to parts 3, 4 and 7."""
    if text is None:
        return ["there is no page for today: run draft first"]
    head, p, end, _ = facts(root, now)
    led = L.Ledger(root)
    titles = {r["film"]: r["title"] for r in led.rows if r["film"]}
    out, part, seen = [], 0, {i: [] for i in range(0, 9)}
    for line in (x.strip() for x in text.splitlines()):
        if not line:
            continue
        if line in PARTS:
            if PARTS.index(line) != part:
                out.append(f'part "{line}" is out of order or there twice')
            part = PARTS.index(line) + 1
        elif line.startswith("What you need to do:"):
            part = 8
            seen[8].append(line)
        else:
            seen[part].append(line)
    if part != 8 or seen[8] != [end]:
        out.append(f'the last line must be "{end}"')
    if seen[0] != [head]:
        out.append(f'the first line must be "{head}", with only part 1 after it')
    for i in range(1, 8):
        want = [f"- {x}" for x in p[i]]
        out += [f"part {i} lost or changed this line: {x}" for x in want if x not in seen[i]]
        for x in (x for x in seen[i] if x not in want):
            if i not in OPEN_PARTS:
                out.append(f"part {i} is the script's; take this line out: {x}")
            elif not x.startswith("- "):
                out.append(f'an added line starts with "- ": {x}')
            else:
                out += [f"{why}, in: {x}" for why in problems_in(x[2:], now, led, titles)]
        if len(seen[i]) > len(want) + 10:
            out.append(f"part {i}: more than 10 added lines")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["draft", "check", "send"])
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--now", required=True)
    ap.add_argument("--or-draft", action="store_true")
    a = ap.parse_args()
    now = L.parse_time(a.now)
    if a.cmd == "send" and any(is_update(r) and r["when"][:10] == a.now[:10] for r in O.rows(a.root)):
        print("today's nightly update is already on its way: nothing added")
        # the saved page is the record of what he was sent: lines put in after the sending are taken out (25 Dec 2026)
        sent = [r for r in O.rows(a.root) if is_update(r) and r["when"][:10] == a.now[:10]][-1]["text"]
        if a.or_draft and message(a.root, now) != sent:
            save(a.root, now, sent)
            print("the page was changed after the sending; it is again what he was sent")
        return
    if a.cmd == "draft":
        head, p, end, notes = facts(a.root, now)
        save(a.root, now, render(head, p, end))
        print(f"wrote {os.path.relpath(page_path(a.root, now), a.root)}. Add to parts 3, 4 and 7 only; then run send.")
        print("Notes for you, never to be copied. Say in plain words, in part 4 or 7, only what the founder must know:" if notes else "No job left a note.")
        for x in notes:
            print("  * " + " ".join(x.split()))
        return
    text = message(a.root, now)
    bad = problems(a.root, now, text)
    if bad and a.cmd == "send" and a.or_draft:
        print("the agent's page was not fit to send, so the script's draft goes instead:")
        for x in bad:
            print("  - " + x)
        head, p, end, notes = facts(a.root, now)
        if any(x.startswith("SOUNDS LIKE A FAILURE") for x in notes):
            p[7] = [x for x in p[7] if x != "Nothing."] + ["A job also left a note about trouble that is not explained here. Claude can explain it in the project chat."]
        text = render(head, p, end)
        save(a.root, now, text)
        bad = []
    if bad:
        print("NOT FIT TO SEND:")
        for x in bad:
            print("  - " + x)
        sys.exit(1)
    if a.cmd == "check":
        print("the page is fit to send")
        return
    print("added", O.add(a.root, now, "update", "whatsapp", text))


if __name__ == "__main__":
    main()
