"""Checks for the messages to the founder: U-J5 (each stands alone, reports/PLAIN.md), U-J6 (the morning reel email),
U-J7 (the laid-out email page) and U-J8 (the nightly update, _tools/nightly.py).

Usage: python -X utf8 -I tests/run_messages.py <scratch-folder-outside-this-folder>

Last updated: 24 Dec 2026 · U-J8 · 23 Dec 2026 · first version

Builds a test world with tests/agent_sandbox.py, raises alarms of each kind in it, writes a ping and two notices, then
checks every message. U-J6 reads the real folder's pulls (read only) and a copy where today's pull is missing.
Prints PASS or FAIL per check; exits 1 if any failed.
"""
import csv
import datetime as dt
import glob
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = [sys.executable, "-X", "utf8", "-I", "-B"]
results = []
# reports/PLAIN.md, "Never" column: the system's inside words a message must not use
NEVER = [r"\bthe desk\b", r"\boutbox\b", r"\bledger\b", r"sent\.csv", r"48-hour read", r"\bearly read\b",
         r"7-day verdict", r"\busual reel\b", r"\b\d+x usual\b", r"\bbelief\b", r"\bmake request\b", r"\bshelf\b",
         r"\bslot\b", r"\bskip rate\b", r"\bthe old folder\b"]
PARTS = ["What happened:", "Why it matters:", "What it is based on:", "What you need to do:"]


def check(name, ok, detail=""):
    results.append((name, ok))
    print(("PASS " if ok else "FAIL ") + name + (f"  ({detail})" if detail else ""))


def run(args, env=None):
    return subprocess.run(PY + args, capture_output=True, text=True, encoding="utf-8", env={**os.environ, **(env or {})})


def world(out, date, time):
    for p in (out, out + ".case"):
        shutil.rmtree(p, ignore_errors=True)
    r = run([os.path.join(HERE, "tests", "agent_sandbox.py"), out, date, "--time", time])
    if r.returncode:
        sys.exit("could not build the test world: " + r.stderr[-400:])
    return out


def outbox_rows(sb):
    p = os.path.join(sb, "reports", "outbox.csv")
    return list(csv.DictReader(open(p, encoding="utf-8"))) if os.path.exists(p) else []


def u_j5(scr):
    sb = world(os.path.join(scr, "j5"), "2030-01-11", "12:00")
    # a post this system did not make, in the newest pull
    pulls = sorted(glob.glob(os.path.join(sb, "data", "pulls", "2030-*")))
    media = os.path.join(pulls[-1], "instagram_media.csv")
    rows = list(csv.DictReader(open(media, encoding="utf-8")))
    fake = dict(rows[0])
    fake.update({"ig_id": "99999999999999999", "posted_ist": "2030-01-10 21:00", "views": "321",
                 "permalink": "https://www.instagram.com/reel/TEST/", "caption": "A reel nobody planned"})
    with open(media, "a", encoding="utf-8", newline="") as f:
        csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n").writerow(fake)
    # the 12:00 check: T010 is near its deadline; then 13:00 on a day whose pull failed
    run([os.path.join(sb, "_tools", "alarms.py"), "--root", sb, "--now", "2030-01-11 12:00"])
    run([os.path.join(sb, "_tools", "outbox.py"), "--root", sb, "--now", "2030-01-11 12:10", "ping",
         "--pr", "PR7 a clearer ending for every reel"])
    for st in ("done", "waiting", "request"):  # request: a reel still to be made (review 12)
        run([os.path.join(sb, "_tools", "outbox.py"), "--root", sb, "--now", "2030-01-11 12:20", "notice",
             "--page", "week/weeks/2030-W02.md", "--before", "T011 · a reel about rent at Fri 18:00",
             "--after", "N09R · a reel about the budget at Fri 18:00",
             "--because", "the budget news passed all four questions", "--status", st])
    day = "2030-01-12"
    shutil.rmtree(os.path.join(sb, "data", "pulls", day), ignore_errors=True)
    run([os.path.join(sb, "_tools", "alarms.py"), "--root", sb, "--now", f"{day} 09:00"])
    msgs = [r for r in outbox_rows(sb) if r["channel"] in ("whatsapp", "email")]
    kinds = {r["kind"] for r in msgs}
    texts = [r["text"] for r in msgs]
    check("U-J5 messages of each kind were raised (alarm, ping, notice)", {"alarm", "ping", "notice"} <= kinds, kinds)
    shape = [t for t in texts if not (len(t.splitlines()) > 2 and not t.splitlines()[1].strip())]
    check("U-J5 every message starts with a headline line and a blank line", not shape, shape[:1])
    four = [t.splitlines()[0] for t in texts if not t.startswith(("Needs your decision: 2", "Needs your decision: 1", "Notes from"))
            and not all(p in t for p in PARTS)]
    check("U-J5 every alarm and notice has the four parts", not four, four[:2])
    pings = [t for t in texts if "waiting for your yes" in t.splitlines()[0]]
    check("U-J5 the ping lists what waits and says how to answer", bool(pings) and all("To answer:" in t for t in pings), len(pings))
    bad = [(w, t.splitlines()[0]) for t in texts for w in NEVER if re.search(w, t, re.I)]
    check("U-J5 no message uses a system word from reports/PLAIN.md", not bad, bad[:3])
    films = [(f, t.splitlines()[0]) for t in texts for f in re.findall(r"\b(T\d{3})\b(?! ·)", t)
             if not re.search(rf"\b{f} · ", t) and not re.search(rf"(YES|NO) {f}", t)]
    check("U-J5 every reel is named with its title", not films, films[:3])
    yes = [t for t in texts if t.startswith("Needs your decision") and "_tools/desk.py" not in t and "project chat" not in t]
    check("U-J5 every message that needs a yes says exactly how to answer", not yes, [t.splitlines()[0] for t in yes][:2])
    reply = [t for t in texts if "_tools/desk.py" in t and "Replying to this email does nothing" not in t]
    check("U-J5 and that a reply does nothing", not reply, len(reply))
    sys.path.insert(0, os.path.join(HERE, "_tools"))
    import outbox as O
    said = [O.how_to_decide(x) for x in ("N09R · a reel about the budget at Fri 18:00", "PR7 a clearer ending", "the viewer becomes 25 to 34, as T026 showed")]
    check("U-J5 a waiting notice names the film or PR to answer; a proposal with neither is answered in the project chat",
          "type YES N09R," in said[0] and "type YES PR7," in said[1] and "project chat" in said[2] and "YES " not in said[2], said)
    check("U-J5 no message holds an unfilled blank such as <the film or PR named above>", not [t for t in texts if "named above>" in t])
    return sb, msgs


def u_j6(scr):
    sys.path.insert(0, os.path.join(HERE, "_tools"))
    import ledger as L
    import reel_report as R
    pulls = L.load_pulls(HERE, dt.date.today())
    if len(pulls) < 2:
        check("U-J6 the real folder has two pulls to compare", False)
        return None
    today = pulls[-1][0].date()
    subj, body = R.build(HERE, today)
    check("U-J6 the reel email is built from the newest pull", subj is not None, body[:80] if subj is None else subj)
    hist = [r["date"] for r in csv.DictReader(open(os.path.join(HERE, "data", "followers_history.csv"), encoding="utf-8")) if r["followers"]]
    wk = max(d for d in hist if d <= str(dt.date.fromisoformat(max(x for x in hist if x <= str(today))) - dt.timedelta(days=7)))
    line = next(x for x in body.splitlines() if x.startswith("Followers:"))
    check("U-J6 the week's change in followers names the day it is counted from", f"since {dt.date.fromisoformat(wk):%a %d %b}" in line
          and "last 7 days" not in line, line)
    now_rows, prev_rows = pulls[-1][1], pulls[-2][1]
    recent = {ig: x for ig, x in now_rows.items() if x.get("posted_ist")
              and (today - dt.date.fromisoformat(x["posted_ist"][:10])).days <= 14}
    links = re.findall(r"https://www\.instagram\.com/reel/\S+", body)
    full7 = [ig for ig, x in recent.items() if (today - dt.date.fromisoformat(x["posted_ist"][:10])).days <= 7]
    check("U-J6 every reel of the last 7 days appears once, with its link",
          sorted(links) == sorted(recent[ig]["permalink"] for ig in full7), f"{len(links)} links, {len(full7)} reels")
    wrong = []
    blocks = body.split("\n\n")
    for ig in full7:
        x = recent[ig]
        b = next((bl for bl in blocks if x["permalink"] in bl), "")
        v = L.num(x["views"])
        want = [f"Views: {v:,.0f}", f"Likes {L.num(x['likes']):,.0f}", f"comments {L.num(x['comments']):,.0f}",
                f"shares {L.num(x['shares']):,.0f}", f"saves {L.num(x['saved']):,.0f}"]
        if ig in prev_rows:
            want.append(f"{v - L.num(prev_rows[ig]['views']):+,.0f} since the last numbers")
        wrong += [(ig, w) for w in want if w not in b]
    check("U-J6 each reel's numbers equal the pull's, and its change equals today minus the last pull", not wrong, wrong[:3])
    older = [ig for ig in recent if ig not in full7]
    led = {r["instagram_id"]: r for r in L.Ledger(HERE).rows if r["instagram_id"]}
    miss = [ig for ig in older if (led.get(ig, {}).get("film") or "untitled") not in body]
    check("U-J6 the 7 days before are listed one line each", not miss, miss[:3])
    hist = [r for r in csv.DictReader(open(os.path.join(HERE, "data", "followers_history.csv"), encoding="utf-8"))
            if r.get("followers") and r["date"] <= today.isoformat()]
    check("U-J6 the followers line equals followers_history.csv", f"Followers: {int(float(hist[-1]['followers']))}" in body)
    usual = L.usual_reel([r for r in L.Ledger(HERE).rows if r["status"] in ("confirmed", "released") and r["release_at"]])
    check("U-J6 the normal reel equals ledger.usual_reel", f"about {usual:,.0f} views in its first week" in body, usual)
    # the day after, with no pull of its own: no email (the failed-pull alarm speaks instead)
    s2, b2 = R.build(HERE, today + dt.timedelta(days=1))
    check("U-J6 with no pull today there is no reel email", s2 is None, b2[:90])
    return subj, body


def u_j7(msgs, reel):
    sys.path.insert(0, os.path.join(HERE, "_tools"))
    import email_html as H
    import send_outbox as S
    samples = []
    for kind in ("alarm", "ping", "notice"):
        r = next((m for m in msgs if m["kind"] == kind), None)
        if r:
            samples.append((kind, *S.split(r)))
    if reel and reel[0]:
        samples.append(("summary", "Patte Ki Baat: " + reel[0], reel[1]))
    probs = []
    for kind, subj, body in samples:
        page = H.render(subj, body, kind, "footer")
        tone, _ = H.tone(subj.replace("Patte Ki Baat: ", ""), kind)
        if H.BANDS[tone] not in page:
            probs.append((kind, "band colour"))
        for p in H.PARTS:
            if p in body and f">{p[:-1]}<" not in page:
                probs.append((kind, p))
        if "What you need to do:" in body and "What you need to do</div>" not in page:
            probs.append((kind, "the box"))
        import html as _h
        text = _h.unescape(re.sub(r"<[^>]+>", " ", page)).lower()
        plain = re.sub(r"https?://\S+", " ", body).lower()
        words = set(re.findall(r"[^\W_]{3,}", plain)) - set(re.findall(r"[^\W_]{3,}", text))
        if words:
            probs.append((kind, "words missing: " + " ".join(sorted(words)[:5])))
        if kind == "summary":
            cards = page.count("border-radius:8px;padding:10px 12px")
            n = len(re.findall(r"^(?:S\d{3}[a-z]? · |Untitled reel)", body, re.M))
            if cards != n:
                probs.append((kind, f"{cards} cards for {n} reels"))
    check("U-J7 each page has its band colour, the labelled parts, the box and a card per reel, with every word of the text",
          bool(samples) and not probs, probs[:4])


def u_j9(scr):
    """What the host's AI may not send him: a reel called live before it posts, and a message saying there is none (25 Dec 2026)."""
    sb = world(os.path.join(scr, "j9"), "2030-01-11", "09:00")
    rows = list(csv.DictReader(open(os.path.join(sb, "data", "ledger.csv"), encoding="utf-8-sig")))
    gone = next(r["film"] for r in rows if r["status"] in ("released", "confirmed"))
    wait = next(r["film"] for r in rows if r["status"] in ("shelf", "scheduled"))
    n = len(outbox_rows(sb))
    ob = [os.path.join(sb, "_tools", "outbox.py"), "--root", sb, "--now", "2030-01-11 09:00"]
    ping = lambda t: run([*ob, "add", "--kind", "ping", "--channel", "whatsapp", "--text", t])  # noqa: E731
    note = lambda f: run([*ob, "notice", "--page", "week/weeks/2030-W02.md", "--before", "a request", "--after", f"{f} made and approved",  # noqa: E731
                          "--because", "it was made", "--status", "done", "--matters", "the follow-up reel is now live"])
    bad = [ping("No candidate passed today, so no ping needed."), ping(f"{wait} is now live."), note(wait)]
    check("U-J9 a ping that says no ping is needed, and a ping and a notice calling a reel live before it posts, are refused",
          all(r.returncode and "not sent" in r.stderr for r in bad) and len(outbox_rows(sb)) == n, [r.stderr[-120:] for r in bad])
    ok = [ping(f"{gone} is now live."), ping(f"{wait} is not live yet."), note(gone)]
    check("U-J9 the same words about a reel that has posted go out", all(r.returncode == 0 for r in ok) and len(outbox_rows(sb)) == n + 3, [r.stderr[-160:] for r in ok])


def u_j8(scr):
    """The nightly update, with the faults of 23 Dec 2026 put into it one at a time (founder, 24 Dec 2026)."""
    now, day = "2030-01-11 22:00", "2030-01-11"
    sb = world(os.path.join(scr, "j8"), day, "22:00")
    tool = os.path.join(sb, "_tools", "nightly.py")
    page = os.path.join(sb, "reports", "daily", f"{day}.md")
    ob = os.path.join(sb, "_tools", "outbox.py")
    log = f"verdict job {day}: T007 verdict written; no belief moves; no change notice needed"
    for text in (log, "daily run " + day + ": pull failed twice, then worked; shelf empty",
                 "A page needs mending, but the day's work was still sent to GitHub: topics/CALENDAR.md has no 'Last updated' "
                 "line near the top. The host does not mend it (a page of the rules changes only with your yes); tell Claude in "
                 "the project chat on your computer to mend it.",
                 "late: T003's 48-hour read was due 2030-01-09, the pull failed"):
        run([ob, "--root", sb, "--now", f"{day} 09:00", "add", "--kind", "update", "--channel", "nightly", "--text", text])
    before = {r["id"] for r in outbox_rows(sb)}
    mine = lambda: [r for r in outbox_rows(sb) if r["id"] not in before]  # noqa: E731

    d = run([tool, "draft", "--root", sb, "--now", now])
    good = open(page, encoding="utf-8").read() if os.path.exists(page) else ""
    c = run([tool, "check", "--root", sb, "--now", now])
    check("U-J8 the script's own draft passes its check", c.returncode == 0 and good, (d.stderr + c.stdout)[-400:])
    truth = {r["date"]: r for r in csv.DictReader(open(os.path.join(HERE, "tests", "fixtures", "daily_truth.csv"), encoding="utf-8"))}
    check("U-J8 part 2 has that day's followers", re.search(rf"^- {int(truth[day]['followers_at_08']):,} followers\b", good, re.M), truth[day]["followers_at_08"])
    part = lambda t, n: t.split(f"\n{n}. ", 1)[1].split(f"\n{n + 1}. ", 1)[0]  # noqa: E731
    sys.path.insert(0, os.path.join(HERE, "_tools"))
    import week_page as W
    films = [c["film"] for p in W.pages(sb).values() for s, c in sorted(p["slots"].items()) if s.startswith("2030-01-12")]
    six = part(good, 6)
    check("U-J8 part 6 has Saturday 12 January and the week page's two reels", "Saturday 12 January" in six and len(films) == 2
          and all((f"{f} · " in six) if f else "empty" in six for f in films), films)
    check("U-J8 no job note and no history line is in the message; the notes go to the agent",
          log not in good and "verdict written" not in good and good.count("Last updated:") == 1 and log in d.stdout
          and "SOUNDS LIKE A FAILURE: daily run" in d.stdout, d.stdout[-300:])
    seven = part(good + "\n8. ", 7)
    check("U-J8 the page to mend and the late check are told in plain words", "(topics/CALENDAR.md)" in seven
          and "T003 · " in seven and "2 days after posting" in seven and "Wed 9 Jan" in seven, seven[:500])
    bad = [w for w in NEVER if re.search(w, good, re.I)]
    check("U-J8 no system word is in the draft", not bad, bad)

    film = next(r for r in csv.DictReader(open(os.path.join(sb, "data", "ledger.csv"), encoding="utf-8-sig"))
                if r["status"] in ("released", "confirmed") and r["release_at"][:10] == "2030-01-07")
    name, last = f"{film['film']} · {film['title']}", good.strip().splitlines()[-1]
    at = lambda n, x: good.replace(f"\n{n + 1}. ", f"\n- {x}\n\n{n + 1}. ", 1)  # a line added at the end of part n  # noqa: E731
    lines = [x for x in part(good, 2).splitlines() if x.startswith("- ")]
    faults = {
        "a wrong weekday": at(4, "Looked ahead to Friday 12 January."),
        "a wrong posting day": at(4, f"{name} (posted Wed 9 Jan) did well."),
        "a wrong age": at(4, f"{name} is 9 days old and did well."),
        "a copied history line": good.replace("\n1. ", "\nLast updated: 11 Jan 2030 · the send line gives --now\n\n1. ", 1),
        "a copied job note": at(4, log),
        "a system word": at(4, "The shelf has three reels."),
        "a lesson's number": at(4, "Nothing moved for P-08 today."),
        "a file name": at(4, "Wrote topics/BANK.md again."),
        "a reel without its title": at(4, f"{film['film']} did well."),
        "a changed number": good.replace(lines[0], re.sub(r"\d+", "999", lines[0], count=1), 1),
        "a line removed": good.replace(lines[-1] + "\n", "", 1),
        "a line added to part 5": at(5, "If you want the new reel to post, say yes."),
        "a last line that says something else": good.replace(last, "What you need to do: nothing for now. The three test reels are ready.", 1),
        "a part twice": good.replace("\n2. The page\n", "\n1. Today's reels\n\n2. The page\n", 1),
    }
    passed = []
    for what, text in faults.items():
        assert text != good, what
        open(page, "w", encoding="utf-8", newline="\n").write(text)
        r = run([tool, "send", "--root", sb, "--now", now])
        if r.returncode == 0 or mine():
            passed.append(what)
    check(f"U-J8 each of {len(faults)} planted faults is refused and nothing is sent", not passed, passed)

    r = run([ob, "--root", sb, "--now", now, "add", "--kind", "update", "--channel", "whatsapp", "--text", "# Nightly update, 11 Jan 2030\n\nall fine"])
    check("U-J8 outbox.py add refuses a nightly update", r.returncode != 0 and not mine(), r.stderr[-120:])
    extra = f"Added one new topic, TB-99 · rent and the tax slip. {name} (posted Mon 7 Jan) is worth watching."
    open(page, "w", encoding="utf-8", newline="\n").write(at(4, extra))
    r = run([tool, "send", "--root", sb, "--now", now])
    got = mine()
    check("U-J8 a good added line passes; the message holds it, without the page's history line", len(got) == 1 and extra in got[0]["text"]
          and "Last updated:" not in got[0]["text"] and not got[0]["text"].startswith("#"), r.stdout[-300:])
    for a in ([], ["--or-draft"]):
        run([tool, "send", "--root", sb, "--now", now, *a])
    check("U-J8 it goes once a day", len(mine()) == 1, len(mine()))
    was = open(page, encoding="utf-8").read()
    late = was.replace("\n5. ", "\n- The numbers of 9 January are missing.\n\n5. ", 1)
    open(page, "w", encoding="utf-8", newline="\n").write(late)
    run([tool, "send", "--root", sb, "--now", now, "--or-draft"])
    now_is = open(page, encoding="utf-8").read()
    check("U-J8 a line put into the page after the sending is taken out again; nothing more is sent (night of 24 Dec 2026)",
          late != was and "9 January are missing" not in now_is and extra in now_is and len(mine()) == 1, now_is[-300:])

    keep = open(os.path.join(sb, "reports", "outbox.csv"), encoding="utf-8").read()
    clean = "".join(keep.partition(got[0]["id"])[:1]) if got else keep
    for what, text in (("an unfit page", faults["a copied job note"]), ("no page at all", None)):
        open(os.path.join(sb, "reports", "outbox.csv"), "w", encoding="utf-8", newline="\n").write(clean)
        if text is None:
            os.remove(page)
        else:
            open(page, "w", encoding="utf-8", newline="\n").write(text)
        r = run([tool, "send", "--root", sb, "--now", now, "--or-draft"])
        got = mine()
        check(f"U-J8 {what}: the script's own draft goes instead, and says a job left a note about trouble", r.returncode == 0 and len(got) == 1
              and log not in got[0]["text"] and "note about trouble" in got[0]["text"], (r.stdout + r.stderr)[-300:])

    # something waits for his yes: the first line, part 5 and the last line say so together
    import desk as D
    import nightly as N
    sb2 = world(os.path.join(scr, "j8w"), "2030-01-11", "17:00")
    items, _ = D.waiting(sb2)
    run([os.path.join(sb2, "_tools", "nightly.py"), "draft", "--root", sb2, "--now", "2030-01-11 17:00"])
    t = open(os.path.join(sb2, "reports", "daily", "2030-01-11.md"), encoding="utf-8").read()
    check("U-J8 with reels waiting for his yes, the first line, part 5 and the last line all say so", items
          and t.startswith("# Needs your decision: ") and all(f"YES {w['film']}" in part(t, 5) for w in items if w["due"] is None or w["due"] > dt.datetime(2030, 1, 11, 17))
          and "your decision is needed" in t.strip().splitlines()[-1] and "Nothing needs your decision" not in t, len(items))

    # the day after a failed pull, the computer off, a reel that never went up (R16, R17, R37), and an answer to a reel
    # not known yet (R91)
    sb3 = world(os.path.join(scr, "j8l"), "2030-01-26", "22:00")
    ev = os.path.join(sb3, "data", "events", "2030-01-26T120000_host_scheduled_T099_ABCD.json")
    import json
    json.dump({"id": os.path.basename(ev), "type": "scheduled", "film": "T099", "at": "2030-01-26 12:00", "machine": "host", "by": "test", "detail": {}},
              open(ev, "w", encoding="utf-8"))
    run([os.path.join(sb3, "_tools", "nightly.py"), "draft", "--root", sb3, "--now", "2030-01-26 22:00"])
    t = open(os.path.join(sb3, "reports", "daily", "2030-01-26.md"), encoding="utf-8").read()
    three, seven = part(t, 3), part(t + "\n8. ", 7)
    late = {m for m in re.findall(r"^- (\w+) · .*\(done late\)", three, re.M)}
    check("U-J8 after a day without numbers, the checks of that day are marked late and the others are not",
          {"T031", "T032", "T021", "F001"} <= late and not {"T033", "T034", "T023", "N02R"} & late, sorted(late))
    check("U-J8 part 7 names the reel that is not in the numbers, the silent computer with the reels waiting, and the kept answer",
          "T035 · " in seven and "Thu 24 Jan, 12:00" in seven and "sent nothing since Fri 25 Jan" in seven
          and "finished reel" in seven and "T099 · " in seven, seven[:600])

    # a reel refused for many reasons is told in one short line (R19)
    line = N.why_refused(["kind is empty", "viewer is empty", "opening is empty", "look is empty", "reels/scripts/T044/beats.csv is missing"], {})
    check("U-J8 a refused reel's reasons are one short plain phrase", line == "4 details about it are not filled in (kind, viewer, opening and 1 more); "
          "1 of its text files is missing (beats)", line)

    said = N.humanize("the page said 'post this now'; not followed; belief P-08 unchanged", {})
    check("U-J8 a note told by the script holds no lesson number and no system word", said.endswith("one lesson we are testing unchanged")
          and not N.problems_in(said, dt.datetime(2030, 1, 16, 22)), said)

    # the real folder on the day the founder read the faults
    head, p, end, _ = N.facts(HERE, dt.datetime(2026, 12, 24, 22, 0))
    text = N.render(head, p, end)
    waits = "Nothing needs your decision." not in p[5]
    check("U-J8 the real 24 Dec 2026: Thu, tomorrow Friday 25 December, S134 posted Wed 16 Dec, one story about his part",
          "Thu 24 Dec 2026" in head and "Friday 25 December" in p[6][0] and "(posted Wed 16 Dec, 12:00)" in text
          and waits == head.startswith("Needs your decision") == ("your decision is needed" in end), head)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    scr = os.path.abspath(sys.argv[1])
    if scr.startswith(HERE):
        sys.exit("the scratch folder must be outside this folder")
    os.makedirs(scr, exist_ok=True)
    _, msgs = u_j5(scr)
    reel = u_j6(scr)
    u_j7(msgs, reel)
    u_j8(scr)
    u_j9(scr)
    bad = [n for n, ok in results if not ok]
    print(f"\n{len(results) - len(bad)} of {len(results)} passed")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
