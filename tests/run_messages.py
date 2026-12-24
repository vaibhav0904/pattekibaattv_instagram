"""Checks for the messages to the founder: U-J5 (each stands alone, reports/PLAIN.md), U-J6 (the morning reel email)
and U-J7 (the laid-out email page).

Usage: python -X utf8 -I tests/run_messages.py <scratch-folder-outside-this-folder>

Last updated: 23 Dec 2026 · first version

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
    bad = [n for n, ok in results if not ok]
    print(f"\n{len(results) - len(bad)} of {len(results)} passed")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
