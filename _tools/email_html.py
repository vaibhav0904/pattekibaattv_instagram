"""Turns one plain message (reports/PLAIN.md) into a well-laid-out email page, for the sender (_tools/send_outbox.py).

Usage: python -I _tools/email_html.py <outbox id> [--root <folder>] > page.html      (to look at one message)

Last updated: 23 Dec 2026 · first version (founder: the emails should be formatted well)

The message text stays the one record (it is what WhatsApp will get); this only lays it out. It knows:
  - a headline (the subject) shown as the title, with a coloured band: red for an alarm, amber when a decision is
    needed, green for a "fixed" line, blue otherwise;
  - the four parts "What happened:", "Why it matters:", "What it is based on:", "What you need to do:" as labelled
    sections; the last one in a box (amber when he must act, green when he need not);
  - a line in capitals ("YOUR PAGE") as a section heading;
  - a block that starts with a film number ("S182 · title") or "Untitled reel" as a reel card;
  - "- " and "1. " lines as lists; "Type: ..." and "To answer: ..." as boxed instructions; a lone link as a button;
  - the words "a hit", "well above normal", "doing well", "about normal", "below normal", "far below normal" as
    coloured labels.
Inline styles only, one column, at most 640 px wide: Gmail on a phone shows it as laid out here.
"""
import html
import re

INK, MUTED, LINE, PAPER = "#1f2328", "#59636e", "#d8dee4", "#ffffff"
BANDS = {"alarm": "#b42318", "decision": "#b54708", "fixed": "#067647", "info": "#175cd3"}
LABELS = [("far below normal", "#b42318", "#fee4e2"), ("below normal", "#b54708", "#fef0c7"),
          ("about normal", "#475467", "#f2f4f7"), ("well above normal", "#067647", "#dcfae6"),
          ("doing well", "#067647", "#dcfae6"), ("a hit", "#ffffff", "#067647")]
PARTS = ["What happened:", "Why it matters:", "What it is based on:", "What you need to do:"]
REEL = re.compile(r"^(S\d{3}[a-z]?(?:-[ab])?) · (.+)$")


def esc(s):
    return html.escape(s, quote=False)


def inline(s):
    """Escape, then colour the judgement words and set film numbers and typed lines apart."""
    t = esc(s)
    for word, fg, bg in LABELS:
        t = re.sub(rf"(?<![\w>]){re.escape(word)}(?![\w<])",
                   f'<span style="background:{bg};color:{fg};border-radius:10px;padding:1px 8px;font-weight:600;'
                   f'white-space:nowrap">{word}</span>', t, count=1)
    t = re.sub(r"\b(YES|NO) ((?:PR|LIST |S|T)\S*)", r'<code style="background:#f2f4f7;border:1px solid #d0d5dd;'
               r'border-radius:4px;padding:0 5px;font-size:13px">\1 \2</code>', t)
    t = re.sub(r"(python -I _tools/desk\.py)", r'<code style="background:#f2f4f7;border:1px solid #d0d5dd;'
               r'border-radius:4px;padding:0 5px;font-size:13px">\1</code>', t)
    t = re.sub(r"\b(DONE)\b", r'<code style="background:#f2f4f7;border:1px solid #d0d5dd;border-radius:4px;'
               r'padding:0 5px;font-size:13px">\1</code>', t)
    return t


def tone(subject, kind):
    s = subject.lower()
    if s.startswith("fixed") or "no longer true" in s:
        return "fixed", "Fixed"
    if "needs your decision" in s:
        return "decision", "Needs your decision"
    if kind == "alarm" or s.startswith("alarm") or s.startswith("still true"):
        return "alarm", "Alarm"
    return "info", {"summary": "Your numbers", "update": "Update", "notice": "Change",
                    "ping": "Waiting for you", "reply": "Reply"}.get(kind, "For your information")


def button(url):
    label = "Watch on Instagram" if "instagram.com" in url else "Open"
    return (f'<a href="{esc(url)}" style="display:inline-block;margin-top:6px;padding:6px 14px;border-radius:6px;'
            f'background:#175cd3;color:#ffffff;text-decoration:none;font-size:13px;font-weight:600">{label}</a>')


def block_html(lines):
    """One block of lines (between blank lines)."""
    out, items, kind = [], [], None

    def flush():
        nonlocal items, kind
        if items:
            tag = "ol" if kind == "ol" else "ul"
            out.append(f'<{tag} style="margin:6px 0 6px 20px;padding:0">'
                       + "".join(f'<li style="margin:3px 0">{inline(x)}</li>' for x in items) + f"</{tag}>")
        items, kind = [], None

    for ln in lines:
        s = ln.strip()
        m_ol = re.match(r"^(\d+)\. (.+)", s)
        if s.startswith("- "):
            if kind != "ul":
                flush()
            kind = "ul"
            items.append(s[2:])
            continue
        if m_ol:
            if kind != "ol":
                flush()
            kind = "ol"
            items.append(m_ol.group(2))
            continue
        if items and ln.startswith("   ") and s:  # a continuation of the last list item ("   Type: YES ...")
            items[-1] += "\n" + s
            continue
        flush()
        if re.fullmatch(r"https?://\S+", s):
            out.append(button(s))
        elif s.startswith("Type: ") or s.startswith("To answer:"):
            out.append(f'<div style="margin:8px 0;padding:8px 10px;border-left:3px solid #175cd3;background:#eff4ff;'
                       f'font-size:14px">{inline(s)}</div>')
        elif s:
            out.append(f'<p style="margin:4px 0">{inline(s)}</p>')
    flush()
    return "".join(out).replace("\n", "<br>")


def reel_card(lines):
    first = lines[0].strip()
    m = REEL.match(first)
    if m:
        head = (f'<div style="font-size:15px;font-weight:700"><span style="color:{MUTED};font-weight:600">{esc(m.group(1))}</span>'
                f' · {esc(m.group(2))}</div>')
    else:
        head = f'<div style="font-size:15px;font-weight:700">{esc(first)}</div>'
    rows, rest = [], []
    for ln in lines[1:]:
        st = ln.strip()
        m = re.match(r"^(Views|First week|Posted|New followers from this reel[^:]*): ?(.*)$", st)
        if m:
            rows.append((m.group(1).split(" (")[0], m.group(2)))
        elif st.startswith("Likes "):
            rest.append(f'<p style="margin:4px 0;color:{MUTED};font-size:13px">{inline(st)}</p>')
        else:
            rest.append(block_html([ln]))
    table = "".join(f'<tr><td style="color:{MUTED};padding:2px 10px 2px 0;vertical-align:top;white-space:nowrap;font-size:13px">'
                    f'{esc(k)}</td><td style="padding:2px 0;font-weight:{700 if k in ("Views", "First week") else 400}">'
                    f'{inline(v)}</td></tr>' for k, v in rows)
    body = (f'<table style="border-collapse:collapse;margin:6px 0">{table}</table>' if rows else "") + "".join(rest)
    return (f'<div style="border:1px solid {LINE};border-radius:8px;padding:10px 12px;margin:10px 0;background:#fcfcfd">'
            f"{head}{body}</div>")


def section(title):
    return (f'<h2 style="font-size:13px;letter-spacing:.06em;text-transform:uppercase;color:{MUTED};'
            f'margin:22px 0 6px;border-bottom:1px solid {LINE};padding-bottom:4px">{esc(title.title())}</h2>')


def render(subject, body, kind="update", footer=""):
    """The whole email page."""
    t, label = tone(subject.replace("Patte Ki Baat: ", "", 1), kind)
    head = subject.replace("Patte Ki Baat: ", "", 1)
    for p in ("FIXED (no longer true): ", "ALARM: ", "Needs your decision: "):
        head = head.replace(p, "", 1)
    head = head[:1].upper() + head[1:]
    parts = []
    blocks = re.split(r"\n\s*\n", body.strip())
    for b in blocks:
        lines = [x for x in b.splitlines()]
        if not lines:
            continue
        first = lines[0].strip()
        part = next((p for p in PARTS if first.startswith(p)), None)
        if part:
            lead = first[len(part):].strip()
            rest = [lead[:1].upper() + lead[1:]] + lines[1:]
            if part == "What you need to do:":
                calm = rest[0].lower().startswith("nothing")
                bg, bd = ("#ecfdf3", "#067647") if calm else ("#fffaeb", "#b54708")
                parts.append(f'<div style="margin:16px 0 6px;padding:12px 14px;border-radius:8px;background:{bg};'
                             f'border:1px solid {bd}"><div style="font-weight:700;color:{bd};margin-bottom:4px">'
                             f'What you need to do</div>{block_html(rest)}</div>')
            else:
                parts.append(f'<div style="margin:12px 0 2px;font-weight:700;color:{INK}">{esc(part[:-1])}</div>'
                             + block_html(rest))
            continue
        title = re.sub(r"\([^)]*\)", "", first.split(":")[0]).strip()
        if len(title) >= 4 and re.fullmatch(r"[A-Z0-9 ,'\-]+", title):
            parts.append(section(first.split(":")[0].strip()))
            extra = first.split(":", 1)[1].strip() if ":" in first else ""
            if extra:
                parts.append(f'<p style="margin:2px 0;color:{MUTED}">{inline(extra)}</p>')
            if lines[1:]:
                parts.append(block_html(lines[1:]))
            continue
        if REEL.match(first) or first.startswith("Untitled reel"):
            parts.append(reel_card(lines))
            continue
        parts.append(block_html(lines))
    band = BANDS[t]
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body style="margin:0;padding:0;background:#f5f6f8">
<div style="max-width:640px;margin:0 auto;padding:16px 12px;font-family:-apple-system,Segoe UI,Roboto,Arial,sans-serif;font-size:15px;line-height:1.5;color:{INK}">
<div style="background:{PAPER};border-radius:10px;overflow:hidden;border:1px solid {LINE}">
<div style="background:{band};color:#ffffff;padding:12px 16px">
<div style="font-size:12px;letter-spacing:.08em;text-transform:uppercase;opacity:.9">Patte Ki Baat · {esc(label)}</div>
<div style="font-size:19px;font-weight:700;margin-top:2px">{esc(head)}</div></div>
<div style="padding:8px 16px 16px">{''.join(parts)}</div></div>
<div style="color:{MUTED};font-size:12px;padding:10px 4px">{esc(footer)}</div>
</div></body></html>"""


if __name__ == "__main__":
    import argparse
    import os
    import sys
    sys.dont_write_bytecode = True
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import outbox as O
    import send_outbox as S
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("id")
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    a = ap.parse_args()
    r = next(x for x in O.rows(a.root) if x["id"] == a.id)
    subj, body = S.split(r)
    print(render(subj, body, r["kind"], "Sent by the Patte Ki Baat system. Replying to this email does nothing."))
