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
      The daily audit (host_run.sh morning): every commit of the last day on the branch that changed a rule page and
      did not come in through a merged pull request ("Merge pull request ..." merges, GitHub's or the desk's, and
      squash merges ending "(#<n>)"). Prints one line per commit; with --outbox, one alarm row for all of them, not
      raised again for commits an earlier alarm already named. Exit 1 if any was found. A commit named by an
      `audit_ack` event (written on the computer by `_tools/events.py audit-ack`, committed by a commit that is not the
      host's) is listed as ACKED with its reason and not alarmed (review 9, R9-09); an ack from the host never counts.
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
    return subprocess.run(["git", *a], cwd=root, capture_output=True, text=True, encoding="utf-8")


def changed_in(root, rev_args):
    """{commit: [rule pages it changed]} for the commits rev_args selects (no merges)."""
    rules = rule_pages(root)
    out = git(root, "log", "--no-merges", "--no-renames", "--format=@%H", "--name-only", *rev_args).stdout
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
    """Commits that came in through a merged pull request: the side branch of each "Merge pull request" merge."""
    out = git(root, "log", "--merges", "--format=%H %P\t%s", *rev_args).stdout
    ok = set()
    for line in out.splitlines():
        head, _, subject = line.partition("\t")
        ids = head.split()
        if len(ids) >= 3 and re.match(r"Merge pull request #?\d+", subject):
            ok |= set(git(root, "rev-list", f"{ids[1]}..{ids[2]}").stdout.split())
    return ok


def audit(root, now, ref="HEAD", hours=24):
    since = (now - dt.timedelta(hours=hours)).strftime("%Y-%m-%dT%H:%M:%S")
    until = now.strftime("%Y-%m-%dT%H:%M:%S")
    hits = changed_in(root, [f"--since={since}", f"--until={until}", ref])
    ok = pr_commits(root, [ref])
    found = []
    me = git(root, "config", "user.name").stdout.strip() if git(root, "config", "pkb.machine").stdout.strip() == "host" else ""
    for c, pages in hits.items():
        if c in ok:
            continue
        subj = git(root, "log", "-1", "--format=%cI\t%an\t%s", c).stdout.strip()
        when, who, s = (subj.split("\t") + ["", "", ""])[:3]
        if re.search(r"\(#\d+\)$", s):  # a squash merge of a pull request
            continue
        # Only the host's own commits are audited: a commit from the founder's computer carries his yes, which since
        # 23 Dec 2026 may be given in chat (decisions/LOG.md). The host signs every commit "host: ..." as its git user.
        if not (s.startswith("host:") or (me and who == me)):
            continue
        found.append((c[:8], when[:16].replace("T", " "), who, s[:80], pages, c))
    return found


def is_host_commit(root, c, me=""):
    who, _, s = git(root, "log", "-1", "--format=%an\t%s", c).stdout.strip().partition("\t")
    return s.startswith("host:") or bool(me and who == me)


def split_acked(root, found, ref="HEAD"):
    """(still to alarm, acknowledged) from the audit's commits (review 9, R9-09). A commit is acknowledged by an
    `audit_ack` event (_tools/events.py audit-ack) written on the computer, naming it, whose file came into the branch
    by a commit that is not the host's. An ack written on the host, or not yet committed, does not count: the commit is
    still alarmed, and the line says why its ack was ignored."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import events as E
    me = git(root, "config", "user.name").stdout.strip() if git(root, "config", "pkb.machine").stdout.strip() == "host" else ""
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
            keep.append(f + ((f"an audit_ack for it ({h['id']}) was written on the {h.get('machine')!r} machine and is ignored",) if h else ("",)))
            continue
        e, why = hit
        rel = "data/events/" + e["id"]
        adds = git(root, "log", "--diff-filter=A", "--format=%H", ref, "--", rel).stdout.split()
        if not adds:
            keep.append(f + (f"its audit_ack ({e['id']}) is not committed on this branch, so it does not count",))
        elif is_host_commit(root, adds[-1], me):
            keep.append(f + (f"its audit_ack ({e['id']}) was committed by the host ({adds[-1][:8]}) and is ignored",))
        else:
            acked.append(f + (f"{why} (event {e['id']})",))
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
        for c, when, who, s, pages, _, note in found:
            print(f"DIRECT {c} {when} by {who}: {', '.join(pages)} ({s})" + (f"; {note}" if note else ""))
        for c, when, who, s, pages, _, why in acked:  # listed every run, never silently skipped
            print(f"ACKED {c} {when} by {who}: {', '.join(pages)} ({s}); handled: {why}")
        print(f"rule audit: {len(found)} direct rule-page commits in the {a.hours} hours to {now:%Y-%m-%d %H:%M}"
              + (f"; {len(acked)} more acknowledged as handled (audit_ack events), not alarmed" if acked else ""))
        if found and a.outbox:
            ob = os.path.join(a.root, "reports", "outbox.csv")
            told = open(ob, encoding="utf-8").read() if os.path.exists(ob) else ""
            new = [f for f in found if f"commit {f[0]}" not in told]
            if new:
                lines = "; ".join(f"commit {c} of {when} by {who} changed {', '.join(p)}" for c, when, who, _, p, *_ in new)
                text = ("ALARM: a rule page changed without your yes\n\nWhat happened: " + lines + ". None of these came "
                        "through a pull request you approved at the desk.\n\nWhy it matters: rules change only with your "
                        "yes (agent/SYNC.md section 3). GitHub on this plan cannot block such a commit, so this daily "
                        "check is how you hear of it.\n\nWhat it is based on: the branch's history of the last day on "
                        "GitHub, read by _tools/rule_pages.py.\n\nWhat you need to do: tell Claude in the project chat "
                        "whether to keep each change; it will undo the ones you do not want by a pull request.")
                subprocess.run([sys.executable, "-X", "utf8", "-I", os.path.join(os.path.dirname(os.path.abspath(__file__)), "outbox.py"),
                                "--root", a.root, "--now", now.strftime("%Y-%m-%d %H:%M"), "add", "--kind", "alarm",
                                "--channel", "email", "--text", text], check=False)
                print("alarm added to the outbox")
        sys.exit(1 if found else 0)
    rules = rule_pages(a.root)
    out = subprocess.run(["git", "status", "--porcelain", "-z", "--no-renames", "-uall"], cwd=a.root, capture_output=True,
                         text=True, encoding="utf-8").stdout
    for e in out.split("\0"):
        if len(e) > 3 and is_rule(e[3:], rules):
            print(e[3:])


if __name__ == "__main__":
    main()
