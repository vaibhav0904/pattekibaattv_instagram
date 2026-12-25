"""Which changed files are rule pages (agent/SYNC.md section 3), so the host can send them as a pull request, not to main.

Usage:
  python -I _tools/rule_pages.py [--root <folder>]
      Prints, one per line, each file with a change not yet committed (or untracked) that is a rule page. Used by
      _tools/host_run.sh (case R51). Never writes.
  python -I _tools/rule_pages.py [--root <folder>] --pre-push          (git's pre-push lines on standard input)
      The host's pre-push hook (case R92, review 7 R7-19): a push to any branch but `rule-change/...` or `held/...`
      that carries a commit changing a rule page is refused, naming the page. GitHub Pro is not on the plan, so this
      hook and the daily audit below stand in for branch protection.
  python -I _tools/rule_pages.py [--root <folder>] --audit --now "YYYY-MM-DD HH:MM" [--ref HEAD] [--hours 24] [--outbox]
      The daily audit (host_run.sh morning): every commit of the last day on the branch that changed a rule page,
      unless it carries the computer's mark or came in through a pull request the founder said yes to. Review 10:
        - a merged pull request ("Merge pull request [#]<n>" merges, GitHub's or the desk's, and squash merges ending
          "(#<n>)") counts as approved only if a counted `rule_yes` for PR<n> (desk or chat, machine computer:
          events.founder_origin) is dated at or before the merge, and its event file came in by a computer commit. The
          host's key can open and merge its own pull request, so a merge alone proves nothing (R10-02);
        - the computer's mark is the trailer "Pkb-Machine: computer", which only the computer's commit-msg hook adds
          (the host's hooks refuse it). Every other commit is treated as the host's, whatever its subject or author
          says (R10-03). Commits made before the mark existed (committed before TRAILER_FROM) keep the old rule: only
          a "host:" subject or the host's own git user is audited.
      Review 11: the mark is matched exactly (`_tools/mark.py`, R11-02), and it counts only on the branch's own
      first-parent line or on a side of a merge the computer made: a mark on a pull request's own commit counts for
      nothing. A merge commit is audited with its own changes against its first parent (R11-04): a merge not made by
      the computer is named, and an approved pull request's merge only for what it changed itself. A founder-type event
      in the folder that did not come in by the computer's commit is named as an EVENT line (R11-01). The dates the
      committer sets (a backdated pull request, R11-03; a commit added after his yes, R11-05) are the GitHub
      watcher's (`_tools/gh_watch.py`), which reads GitHub's own push time.
      Prints one line per commit; with --outbox, one alarm row for all of them, not raised again for commits an
      earlier alarm already named. Exit 1 if any was found. A commit named by an `audit_ack` event (written on the
      computer by `_tools/events.py audit-ack`, its file added by a commit with the computer's mark) is listed as ACKED
      with its reason and not alarmed (review 9, R9-09); an ack from the host never counts.
      What git cannot prove: a `--no-verify` commit and push from the host can carry a forged mark. Closing that needs
      GitHub's own protection, the founder's (decisions/LOG.md, Open).
The list of rule pages is read from the first paragraph of agent/SYNC.md section 3, so the rule lives in one place.
"""
import argparse
import datetime as dt
import os
import re
import subprocess
import sys

ZERO = "0" * 40
RULE_BRANCHES = ("rule-change/", "held/")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mark as M  # noqa: E402  the computer's mark, matched exactly (review 11, R11-02)
TRAILER_FROM, IST = M.TRAILER_FROM, M.IST


def rule_pages(root):
    txt = open(os.path.join(root, "agent", "SYNC.md"), encoding="utf-8").read()
    part = txt.split("## 3. Rule pages", 1)[1].strip().split("\n\n", 1)[0]
    anywhere = set(re.findall(r"every `([^`/]+)`", part))
    paths = []
    for m in re.finditer(r"`([^`]+)`( \(its [^)]*\))?", part):
        if m.group(1) not in anywhere and not m.group(2):
            paths.append(m.group(1))
    return paths, anywhere


def is_rule(path, rules):
    paths, anywhere = rules
    return os.path.basename(path) in anywhere or any(path == r or (r.endswith("/") and path.startswith(r)) for r in paths)


def git(root, *a):
    return subprocess.run(["git", "-c", "core.quotePath=false", *a], cwd=root, capture_output=True, text=True, encoding="utf-8")


def changed_in(root, rev_args):
    """{commit: [rule pages it changed]} for the commits rev_args selects. A merge commit is listed with its own changes
    against its first parent (review 11, R11-04: a page edited inside a merge, an "evil merge", was never seen)."""
    rules = rule_pages(root)
    out = git(root, "log", "--diff-merges=first-parent", "--no-renames", "--format=@%H", "--name-only", *rev_args).stdout
    hits, cur = {}, None
    for line in out.splitlines():
        if line.startswith("@"):
            cur = line[1:]
        elif line.strip() and cur and is_rule(line.strip(), rules):
            hits.setdefault(cur, []).append(line.strip())
    return hits


def pre_push(root, lines):
    bad = []
    for line in lines:
        parts = line.split()
        if len(parts) != 4:
            continue
        _, local_sha, remote_ref, remote_sha = parts
        branch = remote_ref.replace("refs/heads/", "", 1)
        if local_sha == ZERO or branch.startswith(RULE_BRANCHES):
            continue
        rng = [local_sha, "--not", "--remotes"] if remote_sha == ZERO else [f"{remote_sha}..{local_sha}"]
        for c, pages in changed_in(root, rng).items():
            bad.append(f"{c[:8]} changes {', '.join(pages)} on {branch}")
    return bad


def pr_commits(root, rev_args):
    """{commit: [(n, merge time in IST)]} for the commits that came in through a "Merge pull request [#]<n>" merge (its
    side branch). Whether the pull request was approved is the audit's question, not this one's."""
    out = git(root, "log", "--merges", "--format=%H %P\t%cI\t%s", *rev_args).stdout
    ok = {}
    for line in out.splitlines():
        head, _, rest = line.partition("\t")
        when, _, subject = rest.partition("\t")
        ids = head.split()
        m = re.match(r"Merge pull request #?(\d+)", subject)
        if len(ids) >= 3 and m:
            for c in git(root, "rev-list", f"{ids[1]}..{ids[2]}").stdout.split():
                ok.setdefault(c, []).append((m.group(1), ist(when)))
    return ok


def pr_merges(root, rev_args):
    """{merge commit: (n, merge time in IST)} for every "Merge pull request [#]<n>" merge rev_args selects."""
    out = {}
    for line in git(root, "log", "--merges", "--format=%H\t%cI\t%s", *rev_args).stdout.splitlines():
        c, when, subject = (line.split("\t", 2) + ["", ""])[:3]
        m = M.PR_MERGE.match(subject)
        if m:
            out[c] = (m.group(1), ist(when))
    return out


def evil_pages(root, c):
    """The rule pages a merge commit changed itself: different from every parent (git's dense combined diff)."""
    rules = rule_pages(root)
    out = git(root, "diff-tree", "-r", "--cc", "--no-commit-id", "--name-only", c).stdout
    return [x.strip() for x in out.splitlines() if x.strip() and is_rule(x.strip(), rules)]


ist = M.ist


def host_me(root):
    return git(root, "config", "user.name").stdout.strip() if git(root, "config", "pkb.machine").stdout.strip() == "host" else ""


def from_computer(root, c, me=""):
    """True if commit c, by its own message, is the computer's: the exact mark (R11-02); before TRAILER_FROM, if it is
    not labelled the host's. Whether it counts on a branch is mark.computer_commits' question (its place there)."""
    info = git(root, "show", "-s", "--format=%cI%x00%an%x00%s%x00%B", c).stdout.split("\0", 3)
    when, who, s, body = (info + ["", "", "", ""])[:4]
    return M.commit_is_computer(when, who, s, body, me)


def added_by(root, ref, name):
    """The commit that added data/events/<name> on ref, or None."""
    adds = git(root, "log", "--diff-filter=A", "--format=%H", ref, "--", "data/events/" + name).stdout.split()
    return adds[-1] if adds else None


def rule_yeses(root, ref="HEAD", me=""):
    """{n: earliest time} of the founder's counted `rule_yes` for PR<n> (R10-02): its origin is the desk or his chat on
    the computer (events.founder_origin) and its file came into ref by a commit that counts as the computer's on ref's
    first-parent line (events.provenance; review 11, R11-01)."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import events as E
    out = {}
    prov = E.provenance(root, ref, me) or set()
    for e in E.read_all(root)[0]:
        m = re.fullmatch(r"PR(\d+)", str(e.get("film") or "").upper())
        if e.get("type") != "rule_yes" or not m or E.founder_origin(e):
            continue
        if e["id"] not in prov:
            continue
        t = dt.datetime.strptime(e["at"], "%Y-%m-%d %H:%M")
        out[m.group(1)] = min(out.get(m.group(1), t), t)
    return out


def audit(root, now, ref="HEAD", hours=24):
    """[(short id, when, who, subject, pages, full id, why)] of the rule-page commits to alarm (see the usage above)."""
    since = (now - dt.timedelta(hours=hours)).strftime("%Y-%m-%dT%H:%M:%S")
    until = now.strftime("%Y-%m-%dT%H:%M:%S")
    hits = changed_in(root, [f"--since={since}", f"--until={until}", ref])
    me = host_me(root)
    comp = M.computer_commits(root, ref, me)  # the first-parent line's marked commits and a computer merge's sides
    via = pr_commits(root, [ref])
    merges = pr_merges(root, [ref])
    yes = rule_yeses(root, ref, me)

    def approved(n, t):
        return n in yes and t and yes[n] <= t.replace(second=0, microsecond=0)
    found = []
    for c, pages in hits.items():
        subj = git(root, "log", "-1", "--format=%cI\t%an\t%s\t%P", c).stdout.strip()
        when, who, s, parents = (subj.split("\t") + ["", "", "", ""])[:4]
        if c in comp:
            continue  # the computer's own commit (or merge): it carries his yes, given at the desk or in his chat
        if c not in merges and any(approved(n, t) for n, t in via.get(c, [])):
            continue  # a plain merge inside a pull request he approved (the branch brought up to date): part of what he saw
        if len(parents.split()) >= 2:  # a merge, with its own changes against its first parent (R11-04)
            n, t = merges.get(c, (None, None))
            if n and approved(n, t):
                pages = evil_pages(root, c)
                if not pages:
                    continue  # GitHub's merge of a pull request he said yes to: its commits are audited one by one
                why = f"changed inside the merge commit of pull request #{n} itself, not by the pull request's commits"
            elif n:
                why = (f"a merge of pull request #{n} with no yes from the founder before the merge (no counted rule_yes for "
                       f"PR{n} dated by {t:%Y-%m-%d %H:%M})" if t else f"a merge of pull request #{n} with no yes from the founder")
            else:
                why = "a merge commit not made by the computer (no computer's mark) brings or makes this change"
            found.append((c[:8], when[:16].replace("T", " "), who, s[:80], pages, c, why))
            continue
        prs = list(via.get(c, []))
        sq = re.search(r"\(#(\d+)\)$", s)  # a squash merge of a pull request
        if sq:
            prs.append((sq.group(1), ist(when)))
        if any(approved(n, t) for n, t in prs):
            continue  # through a pull request the founder said yes to before it was merged
        why = "; ".join(f"merged as pull request #{n} with no yes from the founder before the merge (no counted rule_yes "
                        f"for PR{n} dated by {t:%Y-%m-%d %H:%M})" if t else f"merged as pull request #{n} with no yes from the founder"
                        for n, t in prs)
        if prs and M.has_mark(git(root, "show", "-s", "--format=%B", c).stdout):
            why += "; the computer's mark on a pull request's own commit counts for nothing (R11-02)"
        if not prs and not s.startswith("host:") and not (me and who == me):
            why = ("no computer's mark (the exact line 'Pkb-Machine: computer') on this branch's own line, so it is treated as "
                   "the host's whatever its author or subject says")
        found.append((c[:8], when[:16].replace("T", " "), who, s[:80], pages, c, why))
    return found


def unproven_events(root, ref="HEAD"):
    """[(event name, its type, why)] for every founder-type event (and audit_ack) in the folder that did not come into ref
    by a commit counting as the computer's (events.provenance; review 11, R11-01): it counts for nothing, and is named."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import events as E
    orig = E.event_origins(root, ref, host_me(root))
    if orig is None:
        return []
    out = []
    for e in E.read_all(root)[0]:
        if e.get("type") not in E.FOUNDER_TYPES | {"audit_ack"} or e.get("machine") != "computer":
            continue
        o = orig.get(e["id"])
        if o and o[1]:
            continue
        out.append((e["id"], e.get("type"), f"last changed by {o[0][:8]}, which is not the computer's commit on this branch's "
                    f"first-parent line (nor a side of a merge the computer made)" if o else "not committed on this branch"))
    return out


def join(a, b):
    return "; ".join(x for x in (a, b) if x)


def split_acked(root, found, ref="HEAD"):
    """(still to alarm, acknowledged) from the audit's commits (review 9, R9-09). A commit is acknowledged by an
    `audit_ack` event (_tools/events.py audit-ack) written on the computer, naming it, whose file came into the branch
    by a commit with the computer's mark. An ack written on the host, or not yet committed, does not count: the commit is
    still alarmed, and the line says why its ack was ignored."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import events as E
    me = host_me(root)
    acks = E.audit_acks(root)
    host_acks = {}
    for e in E.read_all(root)[0]:
        if e.get("type") == "audit_ack" and e.get("machine") != "computer":
            d = e.get("detail") if isinstance(e.get("detail"), dict) else {}
            for c in d.get("commits") or []:
                host_acks[str(c).lower()] = e
    keep, acked = [], []
    for f in found:
        full = f[5].lower()
        hit = next((v for k, v in acks.items() if full.startswith(k) or k.startswith(full)), None)
        if not hit:
            h = next((e for k, e in host_acks.items() if full.startswith(k) or k.startswith(full)), None)
            keep.append(f[:6] + (join(f[6], f"an audit_ack for it ({h['id']}) was written on the {h.get('machine')!r} machine and is ignored" if h else ""),))
            continue
        e, why = hit
        o = (E.event_origins(root, ref, me) or {}).get(e["id"])
        if not o:
            keep.append(f[:6] + (join(f[6], f"its audit_ack ({e['id']}) is not committed on this branch, so it does not count"),))
        elif not o[1]:
            keep.append(f[:6] + (join(f[6], f"its audit_ack ({e['id']}) was committed by {o[0][:8]}, not by the computer (no "
                                            f"Pkb-Machine mark on this branch's own line), and is ignored"),))
        else:
            acked.append(f[:6] + (f"{why} (event {e['id']})",))
    return keep, acked


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--pre-push", action="store_true")
    ap.add_argument("--audit", action="store_true")
    ap.add_argument("--now")
    ap.add_argument("--ref", default="HEAD")
    ap.add_argument("--hours", type=int, default=24)
    ap.add_argument("--outbox", action="store_true")
    a = ap.parse_args()
    if a.pre_push:
        bad = pre_push(a.root, sys.stdin.read().splitlines())
        for b in bad:
            print("REFUSED", b)
        if bad:
            print("a rule page changes only by a pull request: put the change on a rule-change/ branch (agent/SYNC.md section 3)")
        sys.exit(1 if bad else 0)
    if a.audit:
        now = dt.datetime.strptime(a.now, "%Y-%m-%d %H:%M") if a.now else dt.datetime.now()
        found, acked = split_acked(a.root, audit(a.root, now, a.ref, a.hours), a.ref)
        loose = unproven_events(a.root, a.ref)
        for name, kind, why in loose:  # R11-01: a founder answer that came in another way counts for nothing; named
            print(f"EVENT {name} ({kind}) counts for nothing: {why}")
        for c, when, who, s, pages, _, note in found:
            print(f"DIRECT {c} {when} by {who}: {', '.join(pages)} ({s})" + (f"; {note}" if note else ""))
        for c, when, who, s, pages, _, why in acked:  # listed every run, never silently skipped
            print(f"ACKED {c} {when} by {who}: {', '.join(pages)} ({s}); handled: {why}")
        print(f"rule audit: {len(found)} direct rule-page commits in the {a.hours} hours to {now:%Y-%m-%d %H:%M}"
              + (f"; {len(acked)} more acknowledged as handled (audit_ack events), not alarmed" if acked else "")
              + (f"; {len(loose)} founder-type events that came in without the computer's commit (they count for nothing)" if loose else ""))
        if (found or loose) and a.outbox:
            ob = os.path.join(a.root, "reports", "outbox.csv")
            told = open(ob, encoding="utf-8").read() if os.path.exists(ob) else ""
            new = [f for f in found if f"commit {f[0]}" not in told]
            newev = [x for x in loose if f"event {x[0]}" not in told]
            if new or newev:
                lines = "; ".join([f"commit {c} of {when} by {who} changed {', '.join(p)}" for c, when, who, _, p, *_ in new]
                                  + [f"event {n} ({k}) came in without the computer's commit and counts for nothing" for n, k, _ in newev])
                text = ("ALARM: a rule page changed without your yes\n\nWhat happened: " + lines + ". None of these came "
                        "through a pull request you said yes to (at the desk or in chat), and none was made on your computer.\n\nWhy it matters: rules change only with your "
                        "yes (agent/SYNC.md section 3). GitHub on this plan cannot block such a commit, so this daily "
                        "check is how you hear of it.\n\nWhat it is based on: the branch's history of the last day on "
                        "GitHub, read by _tools/rule_pages.py.\n\nWhat you need to do: tell Claude in the project chat "
                        "whether to keep each change; it will undo the ones you do not want by a pull request.")
                subprocess.run([sys.executable, "-X", "utf8", "-I", os.path.join(os.path.dirname(os.path.abspath(__file__)), "outbox.py"),
                                "--root", a.root, "--now", now.strftime("%Y-%m-%d %H:%M"), "add", "--kind", "alarm",
                                "--channel", "email", "--text", text], check=False)
                print("alarm added to the outbox")
        sys.exit(1 if found or loose else 0)
    rules = rule_pages(a.root)
    out = subprocess.run(["git", "status", "--porcelain", "-z", "--no-renames", "-uall"], cwd=a.root, capture_output=True,
                         text=True, encoding="utf-8").stdout
    for e in out.split("\0"):
        if len(e) > 3 and is_rule(e[3:], rules):
            print(e[3:])


if __name__ == "__main__":
    main()
