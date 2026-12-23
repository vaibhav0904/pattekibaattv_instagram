"""The chat link: sends every outbox row not yet sent, and records each in reports/sent.csv (agent/HOSTING.md step 5).

Usage: python -I _tools/send_outbox.py [--root <folder>] [--now "YYYY-MM-DD HH:MM"] [--dry-run]

Last updated: 23 Dec 2026 · each email also has a laid-out page (_tools/email_html.py) · the subject is the message's headline, the body has no system words (reports/PLAIN.md) · first version: email only (founder, 22 Dec 2026: email when WhatsApp cannot message first;
23 Dec: email until WhatsApp is linked)

Rows come from `_tools/outbox.py unsent` (channels whatsapp and email; ping and nightly rows wait for the collated
ping and the nightly update, which are their own rows). Until WhatsApp is linked, a whatsapp row goes by email too.
Email settings are read from the environment, never from a file in this folder, and never printed:
SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_APP_PASSWORD, REPORT_EMAIL_TO.
A row is written to reports/sent.csv (id, sent_at, via) only after the mail server accepts it. With no email settings
nothing is sent, the rows stay waiting, and the run ends with exit code 2 so the alarm check and the watcher see it.
"""
import argparse
import csv
import datetime as dt
import os
import smtplib
import ssl
import sys
from email.message import EmailMessage

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import outbox  # noqa: E402
import email_html as H  # noqa: E402

SENT_FIELDS = ["id", "sent_at", "via"]


def unsent(root):
    sp = os.path.join(root, "reports", "sent.csv")
    sent = {r["id"] for r in csv.DictReader(open(sp, encoding="utf-8"))} if os.path.exists(sp) else set()
    return [r for r in outbox.rows(root) if r["id"] not in sent and r["channel"] in ("whatsapp", "email")]


def record(root, rid, now, via):
    sp = os.path.join(root, "reports", "sent.csv")
    new = not os.path.exists(sp)
    with open(sp, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=SENT_FIELDS, lineterminator="\n")
        if new:
            w.writeheader()
        w.writerow({"id": rid, "sent_at": now.strftime("%Y-%m-%d %H:%M"), "via": via})


def split(r):
    """(subject, body): a message whose first line is a headline and the second is blank (reports/PLAIN.md) gives
    that headline as the subject; an older one-line message is its own subject and body."""
    lines = r["text"].strip().splitlines() or [""]
    head = lines[0].replace("ALARM: ", "", 1)
    body = "\n".join(lines[2:]) if len(lines) > 2 and not lines[1].strip() else r["text"].strip()
    return f"Patte Ki Baat: {head}"[:150], body


def subject(r):
    return split(r)[0]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--now")
    ap.add_argument("--dry-run", action="store_true", help="list what would be sent; send nothing, record nothing")
    a = ap.parse_args()
    now = dt.datetime.strptime(a.now, "%Y-%m-%d %H:%M") if a.now else dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30))).replace(tzinfo=None).replace(second=0, microsecond=0)
    todo = unsent(a.root)
    if not todo:
        print("send_outbox: nothing waiting")
        return 0
    if a.dry_run:
        for r in todo:
            print(f"would send {r['id']} ({r['channel']} by email): {subject(r)}")
        return 0
    need = ["SMTP_HOST", "SMTP_PORT", "SMTP_USER", "SMTP_APP_PASSWORD", "REPORT_EMAIL_TO"]
    missing = [k for k in need if not os.environ.get(k, "").strip()]
    if missing:
        print(f"send_outbox: email not set up ({', '.join(missing)} empty): {len(todo)} rows waiting")
        return 2
    env = {k: os.environ[k].strip() for k in need}
    done = 0
    try:
        with smtplib.SMTP_SSL(env["SMTP_HOST"], int(env["SMTP_PORT"]), context=ssl.create_default_context(), timeout=60) as s:
            s.login(env["SMTP_USER"], env["SMTP_APP_PASSWORD"].replace(" ", ""))
            for r in todo:
                m = EmailMessage()
                subj, body = split(r)
                m["From"], m["To"], m["Subject"] = env["SMTP_USER"], env["REPORT_EMAIL_TO"], subj
                foot = (f"Sent by the Patte Ki Baat system on {dt.datetime.strptime(r['when'], '%Y-%m-%d %H:%M'):%a %d %b %Y, %H:%M} "
                        f"(India time). Replying to this email does nothing. (Message {r['id']})")
                m.set_content(f"{body}\n\n--\n{foot}")
                m.add_alternative(H.render(subj, body, r["kind"], foot), subtype="html")
                s.send_message(m)
                record(a.root, r["id"], now, "email")
                done += 1
    except (smtplib.SMTPException, OSError) as e:
        print(f"send_outbox: sent {done}, then the mail server failed: {type(e).__name__}")
        return 1
    print(f"send_outbox: sent {done} by email")
    return 0


if __name__ == "__main__":
    sys.exit(main())
