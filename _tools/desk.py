"""The approval desk (agent/local/approval.md): every yes of the founder's is given here, on his computer.

Usage:
  python -I _tools/desk.py [--root <folder>] [--now "YYYY-MM-DD HH:MM"] [--no-push] [--no-open] [--pr-branches]

It shows everything waiting, oldest deadline first, then reads the founder's typed lines, one answer per line,
until the end of input or a line "DONE". Each answer that counts becomes one event file in data/events/
(by = "desk.py", his exact words, the fingerprints of the exact upload file, caption and cover), committed and
pushed at once. A line that does not count writes nothing, and the desk says why.

  YES <film>                      the reel, as it is now (its three fingerprints must match its latest `made` event)
  NO <film> shelf|drop <reason>   CHANGE <film> <what>     NOTE <film> <text>
  YES PR<n> / NO PR<n> <reason>   a rule change: YES merges the pull request with the founder's own GitHub login
  YES LIST <date> / NO LIST <date> the cleanup list of that date (it must be today's list, exactly as listed now)
  YES STANDING CLEANUP            from now on the cleanup deletes without asking each time
  PICK <look>                     a swatch goes forward to pilot (his eye decides: visuals/TESTS.md stage 3)
  AWAY <from> TO <to>             dates, YYYY-MM-DD
  DRAFT <film>                    an old booked reel (data/old_booked.csv) may go to Business Suite's Drafts, never deleted;
                                  posting moves it only when the reel that replaces it is scheduled (week/SWAP.md)

It never reads a yes from anywhere but the keyboard: a "yes" found in a reel's files is quoted and not followed.
Claude never runs the desk for the founder; on this computer the desk is the trust boundary (approval.md).
--pr-branches is for tests: pull request <n> is the branch pr/<n> on origin, merged here and pushed.
A YES PR<n> records the pull request's head commit (`head`, from `gh pr view <n> --json headRefOid`): his yes is for that
exact head, and a commit pushed after it is not approved (the merge passes `--match-head-commit`, and the watcher and
the audit read `head`; review 12). If the head cannot be read (gh missing, GitHub out of reach, no such pull request),
nothing is recorded and the desk says why. PKB_GH names the gh command, for tests only (a stand-in).
Review 13: the desk lists his own open pull requests (`gh pr list --author @me`: title, head, files) and a YES PR<n> counts
only for the head it showed; one from a fork or opened by another user is refused (the repo is public). His answer is
pushed first, then the pull request is merged (GitHub's watcher must see the yes at the merge); NO PR<n> closes it.
gh is asked only in a GitHub clone or with PKB_GH set, so a test world never reaches GitHub.
Review 14: when the pull request's head branch is the branch this computer works on (PR1 is phase-a-desk-outbox-cases),
pushing his yes moves its head. So after the push the desk reads the head again and merges that new head
(--match-head-commit) only if it is the head he saw plus commits that only add event files; anything else is not merged,
he is told, and a note waits at the next desk. A working branch is never deleted at the merge (no --delete-branch).
Review 15: an answer is recorded only while this folder is on the branch the host works on (work_branch(); else it
would be pushed where the host and the watcher never look); a rule yes only while this computer has no commits GitHub
lacks (else the push would put them on the pull request unseen). After the push the desk waits (up to 30 seconds) until
GitHub shows the pushed commit as the head, then checks and merges. With --no-push nothing is merged or closed.
"""
import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import events as E  # noqa: E402
import ledger as L  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
FILM = re.compile(r"^[A-Z]\d{2,3}R?$")


def deadline(r, slot):
    """approval.md: a noon reel by 22:00 the evening before; an evening reel by 14:00 the same day; a trending or
    follow-up reel 1 hour before its slot."""
    if (r.get("kind") == "now" or r.get("why_now") == "yes" or r.get("test", "").startswith("follow-up")
            or r["film"][:1] in ("F", "N")):
        return slot - dt.timedelta(hours=1)
    if slot.hour < 15:
        return dt.datetime.combine(slot.date() - dt.timedelta(days=1), dt.time(22))
    return dt.datetime.combine(slot.date(), dt.time(14))


def week_slots(root):
    """{film: slot} from every week page."""
    out = {}
    d = os.path.join(root, "week", "weeks")
    for fn in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        for line in open(os.path.join(d, fn), encoding="utf-8"):
            m = re.match(r"^\| (\d{4}-\d\d-\d\d \d\d:\d\d) \| ([A-Z]\d{2,3}(?:R|[a-z])?) \|", line)
            if m:
                out[m.group(2)] = m.group(1)
    return out


def waiting(root):
    """Reels made and not yet approved for their current cut, with what the desk shows."""
    led = L.Ledger(root)
    st = E.state(root, {r["film"] for r in led.rows})
    slots = week_slots(root)
    out = []
    for f, s in st["films"].items():
        r = led.get(f) or {"film": f, "kind": "", "why_now": "", "test": ""}
        if not s["made"] or s["yes"] or r.get("status") in ("dropped", "refused", "confirmed", "released"):
            continue
        if s["status_event"] and s["status_event"]["type"] == "no":
            continue  # he said no to this cut; it waits again only once it is re-made
        slot = slots.get(f) or r.get("release_at") or ""
        due = deadline(r, L.parse_time(slot)) if slot else None
        out.append({"film": f, "row": r, "slot": slot, "due": due, "files": E.reel_files(root, f), "made": s["made"]})
    out.sort(key=lambda w: (w["due"] or dt.datetime.max, w["film"]))
    return out, st


def show(root, items, opened, no_open):
    print(f"Waiting at the desk: {len(items)} reel(s)")
    for w in items:
        r, fl = w["row"], w["files"]
        cap = open(fl["caption"], encoding="utf-8").read().strip().splitlines()[0] if fl["caption"] else "(no caption file)"
        print(f"\n  {w['film']}  slot {w['slot'] or 'none yet'}  yes due {w['due']:%a %d %b %H:%M}" if w["due"] else
              f"\n  {w['film']}  slot {w['slot'] or 'none yet'}")
        print(f"    cut:      {fl['cut'] or 'MISSING'}")
        print(f"    caption:  {cap}")
        print(f"    cover:    {fl['cover'] or 'MISSING'}")
        tg = tags_of(root, w["film"])  # a reel just made has no ledger row until the host applies its event
        r = {k: r.get(k) or tg.get(k) for k in ("topic_score", "forecast_followers", "gate1", "gate2")}
        print(f"    topic score {r.get('topic_score') or '?'}, forecast {r.get('forecast_followers') or '?'} follows, "
              f"gate 1 {r.get('gate1') or '?'}, gate 2 {r.get('gate2') or '?'}")
        if fl["cut"] and not no_open:
            try:
                os.startfile(fl["cut"])  # noqa: S606 - opens the cut to play, on the founder's own computer
            except (AttributeError, OSError):
                pass
        if fl["cut"]:
            opened[w["film"]] = True
        for line in found_yes(root, w["film"]):
            print(f"    NOTE: a \"yes\" was found inside {line[0]}: \"{line[1]}\". It counts as nothing; only a line typed here counts.")


def tags_of(root, film):
    try:
        return json.load(open(os.path.join(root, "reels", "scripts", film, "tags.json"), encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def found_yes(root, film):
    d = os.path.join(root, "reels", "scripts", film)
    out = []
    for fn in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        try:
            for x in open(os.path.join(d, fn), encoding="utf-8"):
                # Only lines shaped like an answer ("YES T010", "approved by the founder") are quoted; a tag value such as
                # "story": "yes" or "Own money: yes." is not an answer and is not shown (23 Dec 2026: the notes buried the reel).
                if re.search(r"\byes\s+(?:[A-Z]{1,3}\d+|PR\d+|LIST)\b|\bapproved\b", x, re.I):
                    out.append((f"reels/scripts/{film}/{fn}", x.strip()[:80]))
        except (OSError, UnicodeDecodeError):
            pass
    return out


def cleanup_list(root):
    """Today's cleanup list: (fingerprint, the folders as "<film> <path>", the printed list), or (None, [], "")."""
    r = subprocess.run([sys.executable, "-X", "utf8", "-I", "-B", os.path.join(root, "_tools", "cleanup.py"), "list",
                        "--root", root], capture_output=True, text=True)
    m = re.search(r"list (sha256:[0-9a-f]{64})", r.stdout)
    folders = sorted(f"{x.group(1)} {x.group(2).replace(os.sep, '/')}"
                     for x in re.finditer(r"^DELETE (\S+)\s+(\S+)", r.stdout, re.M))
    return (m.group(1) if m and folders else None), folders, r.stdout


def cleanup_list_fp(root):
    return cleanup_list(root)[0]


def booked_asks(root, now, st):
    """Old booked reels whose slot the week page now gives to another reel: each needs DRAFT <film> before the swap.
    [(the booked reel, the reels planned there, whether DRAFT is given)]; the nightly update lists them too (nightly.py)."""
    by_slot = {}
    for f, sl in week_slots(root).items():
        by_slot.setdefault(sl, []).append(f)
    gone, dyes = E.drafted(st["events"]), E.draft_yes(st["events"])
    ask = []
    for b in E.old_booked(root):
        if b["film"] in gone or not b["slot"] or L.parse_time(b["slot"]) <= now:
            continue
        other = [f for f in by_slot.get(b["slot"], []) if f != b["film"]]
        if other:
            ask.append((b, other, b["film"] in dyes))
    return ask


def show_booked(root, now, st):
    ask = booked_asks(root, now, st)
    if ask:
        print(f"\nOld booked reels the week page replaces: {len(ask)} (answer DRAFT <film> to let posting move it to Drafts)")
        for b, other, said in ask:
            print(f"    {b['film']}  {b['slot']}  \"{b['title']}\" (rated {b['verdict']}) -> {', '.join(other)}"
                  + ("  (DRAFT already given; it moves when the new reel is scheduled)" if said else ""))


def show_cleanup(root, now):
    fp, folders, text = cleanup_list(root)
    if not fp:
        return
    print(f"\nCleanup list of {now.date()}: {len(folders)} folder(s) to delete (answer YES LIST {now.date()} or NO LIST {now.date()})")
    for line in text.splitlines():
        if line.startswith("DELETE"):
            print("    " + line)


def git(root, *a, env=None):
    return subprocess.run(["git", *a], cwd=root, capture_output=True, text=True, env={**os.environ, **(env or {})})


def push(root, names, msg, now):
    """Commit the new event files and push at once. A refused push is pulled and tried once more."""
    if git(root, "rev-parse", "--is-inside-work-tree").returncode != 0:
        return "not a git folder: the event is written, push it with the next job"
    iso = now.strftime("%Y-%m-%dT%H:%M:00+05:30")
    env = {"GIT_AUTHOR_DATE": iso, "GIT_COMMITTER_DATE": iso}
    paths = [os.path.join("data", "events", n) for n in names]
    git(root, "add", *paths)
    c = git(root, "commit", "-q", "-m", msg, "--", *paths, env=env)  # only his answer: never a change already staged (review 16, S1)
    if c.returncode != 0:
        return "commit refused: " + (c.stderr or c.stdout).strip()[:200]
    for _ in range(2):
        p = git(root, "push", "-q", "origin", "HEAD")
        if p.returncode == 0:
            return "pushed"
        branch = git(root, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()  # this branch, not origin's default
        git(root, "pull", "-q", "--rebase", "origin", branch if BRANCH.fullmatch(branch or "") else "HEAD", env=env)
    return "push refused twice: the events are committed here; the sync alarm will say so"


def gh_cmd():
    """The gh command: `gh`, or PKB_GH (a stand-in, for tests only)."""
    import shlex
    return shlex.split(os.environ.get("PKB_GH", "gh"), posix=True)


def gh_ok(root):
    """gh is asked only for a GitHub clone, or for the stand-in (PKB_GH): a test world's local origin never reaches it."""
    url = git(root, "remote", "get-url", "origin").stdout.strip()
    return bool(os.environ.get("PKB_GH")) or "github.com" in url


def gh(root, *a):
    """(stdout, None) or (None, why gh failed)."""
    try:
        r = subprocess.run(gh_cmd() + list(a), cwd=root, capture_output=True, text=True, encoding="utf-8", timeout=60)
    except (OSError, subprocess.TimeoutExpired) as x:
        return None, f"gh could not be run ({x.__class__.__name__}: {str(x)[:80]})"
    if r.returncode != 0:
        return None, f"gh {' '.join(a[:2])} failed: " + ((r.stderr or r.stdout).strip().splitlines() or ["no answer"])[-1][:160]
    return r.stdout, None


def my_login(root):
    out, why = gh(root, "api", "user", "--jq", ".login")
    return (out.strip(), None) if out and out.strip() else (None, why or "gh gave no login")


def pr_head(root, n, pr_branches=False):
    """(head commit of pull request <n>, None) or (None, why it cannot be read or may not be approved). Only his own
    pull requests from this repo's own branches: one from a fork, or opened by anyone else, is refused (review 13; the
    repo is public since 23 Dec 2026)."""
    if pr_branches:
        git(root, "fetch", "-q", "origin")
        r = git(root, "rev-parse", "--verify", "-q", f"origin/pr/{n}^{{commit}}")
        sha = r.stdout.strip()
        return (sha, None) if r.returncode == 0 and re.fullmatch(r"[0-9a-f]{40}", sha) else (None, f"there is no branch pr/{n}")
    out, why = gh(root, "pr", "view", str(n), "--json", "headRefOid,author,isCrossRepository")
    if out is None:
        return None, why
    try:
        j = json.loads(out)
        sha, author, fork = str(j.get("headRefOid") or ""), str((j.get("author") or {}).get("login") or ""), j.get("isCrossRepository")
    except (ValueError, AttributeError):
        return None, "gh pr view gave no head commit"
    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        return None, "gh pr view gave no head commit"
    if fork is not False:
        return None, "REFUSED: it comes from a fork, not from a branch of this repo; only your own pull requests count"
    me, why = my_login(root)
    if not me:
        return None, f"your GitHub login could not be read ({why})"
    if author.lower() != me.lower():
        return None, (f"REFUSED: it was opened by {author or 'someone unknown'}, not by you ({me}); the repo is public, "
                      f"so only your own pull requests count")
    return sha, None


def open_prs(root, pr_branches=False):
    """([{n, title, head, files}], None) of his own open pull requests, or ([], why they cannot be listed)."""
    if pr_branches:
        git(root, "fetch", "-q", "origin")
        out = []
        for line in git(root, "for-each-ref", "--format=%(refname:short) %(objectname)", "refs/remotes/origin/pr/").stdout.splitlines():
            ref, sha = line.split()
            files = git(root, "diff", "--name-only", f"origin/main...{ref}").stdout.split()
            title = git(root, "show", "-s", "--format=%s", sha).stdout.strip()
            out.append({"n": ref.rsplit("/", 1)[-1], "title": title, "head": sha, "files": files})
        return out, None
    if not gh_ok(root):
        return [], "this folder is not a GitHub clone"
    out, why = gh(root, "pr", "list", "--state", "open", "--author", "@me", "--json",
                  "number,title,headRefOid,files,isCrossRepository")
    if out is None:
        return [], why
    try:
        got = json.loads(out)
    except ValueError:
        return [], "gh pr list gave no list"
    return [{"n": str(p.get("number")), "title": str(p.get("title") or "")[:100], "head": str(p.get("headRefOid") or ""),
             "files": [str(f.get("path")) for f in p.get("files") or [] if isinstance(f, dict)]}
            for p in got if isinstance(p, dict) and p.get("isCrossRepository") is False], None


def show_prs(root, pr_branches, shown):
    """Print each of his open pull requests (title, head, files) and remember the head shown (review 13)."""
    prs, why = open_prs(root, pr_branches)
    shown.clear()
    if why and why != "this folder is not a GitHub clone":
        print(f"\nRule changes: the open pull requests could not be read ({why}); a YES PR<n> waits until they can")
    if not prs:
        return
    print(f"\nRule changes waiting: {len(prs)} pull request(s) (answer YES PR<n> or NO PR<n> <reason>; "
          f"`gh pr diff <n>` shows each page before and after)")
    for p in prs:
        shown[p["n"]] = p["head"]
        print(f"    PR{p['n']}  \"{p['title']}\"  head {p['head'][:8]}")
        print(f"      changes: {', '.join(p['files']) or '(no files)'}")


def close_pr(root, n, pr_branches):
    """NO PR<n>: close the pull request (in tests, delete the branch pr/<n>)."""
    if pr_branches:
        r = git(root, "push", "-q", "origin", "--delete", f"pr/{n}")
        return f"PR{n} closed" if r.returncode == 0 else f"PR{n} could not be closed: " + r.stderr.strip()[:160]
    out, why = gh(root, "pr", "close", str(n))
    return f"PR{n} closed" if out is not None else f"PR{n} could not be closed ({why}): close it on GitHub"


WORKING = ("main", "phase-a-desk-outbox-cases")  # the branches the host and the computer work on (agent/HOSTING.md)
BRANCH = re.compile(r"[A-Za-z0-9._][A-Za-z0-9._/-]*")


def work_branch(heads, github=False):
    """The branch every answer must be pushed to: phase-a-desk-outbox-cases (WORKING[1]), the branch the host works on
    (agent/HOSTING.md). A GitHub clone always gets WORKING[1], never a guess from local refs, which a shallow or
    single-branch clone lacks (review 16, M1). main only in a world whose origin is not GitHub and has no such branch
    (the tests' git worlds). When the host moves to main, WORKING[1] is changed in one commit (agent/HOSTING.md)."""
    if github:
        return WORKING[1]
    return next((b for b in reversed(WORKING) if b in heads), WORKING[1])


def sync_problem(root, rule=False):
    """None, or why an answer may not be recorded here now (review 15). Only a git folder with an origin is asked.
    Any answer: this folder must be on the branch the host works on (S3: else the push goes to a branch the host and
    the watcher never read, while the desk says "pushed"). A rule yes also: nothing on this branch that GitHub lacks
    (S1: the push would put this computer's own commits on the pull request, unseen by him)."""
    if git(root, "rev-parse", "--is-inside-work-tree").returncode != 0 or git(root, "remote", "get-url", "origin").returncode != 0:
        return None
    git(root, "fetch", "-q", "origin")  # out of reach: the last copy fetched is used; the push then fails anyway
    pre = "refs/remotes/origin/"
    heads = {r[len(pre):] for r in git(root, "for-each-ref", "--format=%(refname)", pre).stdout.split()}
    if git(root, "diff", "--cached", "--quiet").returncode != 0:
        return ("this folder has changes staged for a commit (git status): they would ride inside your answer's commit. "
                "Nothing is recorded. Commit or unstage them first (git restore --staged .), then type it again")
    github = "github.com" in git(root, "remote", "get-url", "origin").stdout
    want, cur = work_branch(heads, github), git(root, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    if cur != want:
        return (f"this folder is on branch {cur or 'none'}, not {want}, the branch the host works on: your answer would be "
                f"pushed where the host and GitHub's watcher never look. Nothing is recorded. Switch to {want} "
                f"(git checkout {want}) and type it again")
    if rule:
        if cur not in heads:
            return f"the branch {cur} is not on GitHub yet: push it first (git push origin {cur}), then type the yes again"
        if git(root, "merge-base", "--is-ancestor", "HEAD", pre + cur).returncode != 0:
            k = git(root, "rev-list", "--count", f"{pre}{cur}..HEAD").stdout.strip() or "some"
            return (f"this computer has {k} commit(s) on {cur} that are not on GitHub yet. Pushing your yes would push them "
                    f"too, onto the pull request, unseen by you. Nothing is recorded. Push this computer's work first "
                    f"(git push), look at the pull request again, then type the yes again")
    return None


def only_events(root, old, new):
    """[] if new is old plus commits that only add event files (his yes, the host's events), else what else came in.
    When the pull request's head branch is the branch this computer works on, pushing his yes moves the head (review
    14, MUST 1), so the desk merges the new head only if nothing but event files came in after the head he saw."""
    if git(root, "merge-base", "--is-ancestor", old, new).returncode != 0:
        return [f"the head you saw ({old[:8]}) is no longer in it"]
    bad = []
    for line in git(root, "rev-list", "--parents", f"{old}..{new}").stdout.splitlines():
        c, *ps = line.split()
        if len(ps) != 1:
            bad.append(f"{c[:8]} (a merge)")
            continue
        f = git(root, "diff-tree", "-r", "-z", "--no-commit-id", "--no-renames", "--name-status", c).stdout.split("\0")
        pairs = list(zip(f[0::2], f[1::2]))
        other = [p for st, p in pairs if not (st == "A" and p.startswith("data/events/") and p.count("/") == 2
                                              and E.NAME_RE.fullmatch(p.rsplit("/", 1)[-1]))]
        if other or not pairs:
            bad.append(f"{c[:8]} ({', '.join(other[:3]) or 'no files'})")
    return bad


def not_merged(root, now, n, why):
    """Tell him, and keep a note the desk shows first next time (studio/runner/desk_notes.txt, never in git)."""
    text = f"PR{n} was NOT merged: {why}"
    d = os.path.join(root, "studio", "runner")
    try:
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "desk_notes.txt"), "a", encoding="utf-8") as f:
            f.write(f"{now:%Y-%m-%d %H:%M}\tdesk: {text}\n")
    except OSError:
        pass
    return text


def read_head(root, n):
    """(head commit, head branch, None) of pull request <n> as GitHub shows it now, or (None, None, why)."""
    out, why = gh(root, "pr", "view", str(n), "--json", "headRefOid,headRefName")
    try:
        j = json.loads(out) if out is not None else None
        new, branch = str(j.get("headRefOid") or ""), str(j.get("headRefName") or "")
    except (ValueError, AttributeError):
        j = None
    if not j or not re.fullmatch(r"[0-9a-f]{40}", new) or not BRANCH.fullmatch(branch):
        return None, None, why or "gh gave no head"
    return new, branch, None


def caught_up(root, branch, mine, new):
    """Does GitHub's head `new` hold the commit this computer just pushed (`mine`)?"""
    if new == mine:
        return True
    if git(root, "cat-file", "-e", f"{new}^{{commit}}").returncode != 0:
        git(root, "fetch", "-q", "origin", f"refs/heads/{branch}")
    return git(root, "merge-base", "--is-ancestor", mine, new).returncode == 0


def wait_limit():
    """30 seconds; with the stand-in gh (PKB_GH, tests only) PKB_GH_WAIT may shorten it."""
    try:
        return float(os.environ["PKB_GH_WAIT"]) if os.environ.get("PKB_GH") and os.environ.get("PKB_GH_WAIT") else 30.0
    except ValueError:
        return 30.0


def merge_pr(root, n, pr_branches, now, head=None):
    if pr_branches:
        iso = now.strftime("%Y-%m-%dT%H:%M:00+05:30")
        env = {"GIT_AUTHOR_DATE": iso, "GIT_COMMITTER_DATE": iso}
        git(root, "pull", "-q", "--rebase", "--autostash", "origin", "main")  # the host may have pushed since this computer last pulled (R90)
        git(root, "fetch", "-q", "origin")
        m = git(root, "merge", "-q", "--no-ff", "-m", f"Merge pull request {n} (approved at the desk)", head or f"origin/pr/{n}", env=env)
        if m.returncode != 0:
            git(root, "merge", "--abort")
            return f"PR{n} could not be merged: " + (m.stderr or m.stdout).strip()[:160]
        p = git(root, "push", "-q", "origin", "HEAD")
        return f"PR{n} merged" if p.returncode == 0 else f"PR{n} merged here but the push was refused: " + p.stderr.strip()[:160]
    # review 14 (MUST 1): his yes was just pushed. If the pull request's head branch is the branch this computer works
    # on, that push moved the head, so read the head again and merge it only if nothing but event files came in since
    current = git(root, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    mine = git(root, "rev-parse", "HEAD").stdout.strip()  # the commit just pushed, his yes on top
    new, branch, why = read_head(root, n)
    # review 15 (S2): GitHub shows a pull request's new head a moment after a push. On this computer's own branch, wait
    # until it shows the commit just pushed (or one after it), so the check and the merge use the head with his yes
    waited, step, limit = 0.0, 0.5, wait_limit()
    while new and head and branch == current and not caught_up(root, branch, mine, new):
        if waited >= limit:
            return not_merged(root, now, n, f"GitHub still shows head {new[:8]}, not {mine[:8]} (the commit with your yes), "
                                            f"after {limit:.0f} seconds. Nothing is merged; your yes is kept for head "
                                            f"{head[:8]}; type YES PR{n} again in a minute")
        time.sleep(step)
        waited, step = waited + step, min(step * 2, 4)
        new, branch, why = read_head(root, n)
    if not new:
        return not_merged(root, now, n, f"its head could not be read again ({why}). Your yes is kept "
                                        f"for head {(head or '')[:8]}; type YES PR{n} again later")
    if head and new != head:
        git(root, "fetch", "-q", "origin", f"refs/heads/{branch}")
        if git(root, "cat-file", "-e", f"{new}^{{commit}}").returncode != 0:
            return not_merged(root, now, n, f"its new head {new[:8]} could not be fetched. Your yes is kept for head "
                                            f"{head[:8]} only; type YES PR{n} again later")
        bad = only_events(root, head, new)
        if bad:
            return not_merged(root, now, n, f"since the head you said yes to ({head[:8]}), commits came in that change more "
                                            f"than event files: {'; '.join(bad[:3])}. Your yes is only for {head[:8]}. Look "
                                            f"at the pull request again at the desk (`gh pr diff {n}`)")
    keep = branch in WORKING or branch == current  # never delete a branch the host or this computer works on
    r = subprocess.run(gh_cmd() + ["pr", "merge", str(n), "--merge"] + ([] if keep else ["--delete-branch"])
                       + (["--match-head-commit", new] if head else []), cwd=root, capture_output=True, text=True)
    if r.returncode == 0:
        return f"PR{n} merged (head {new[:8]}" + (": the head you saw plus only event files" if head and new != head else "") + ")"
    return not_merged(root, now, n, "GitHub refused the merge: " + (r.stderr or r.stdout).strip()[:160])


def answer(root, line, now, items, opened, st, pr_branches=False, shown_prs=None):
    """One typed line -> (events to write [(kind, film, fields)], reply, after) or ([], reason).
    shown_prs: {n: head} of the pull requests the desk showed; a YES PR<n> must match it (in chat, answer.py passes
    the heads shown there; the first 8 characters or more are enough).
    An answer that counts is still refused, with nothing recorded, if sync_problem() names a reason (review 15)."""
    evs, reply, after = read_answer(root, line, now, items, opened, st, pr_branches, shown_prs)
    why = sync_problem(root, rule=any(k == "rule_yes" for k, _, _ in evs)) if evs else None
    return ([], why, None) if why else (evs, reply, after)


def read_answer(root, line, now, items, opened, st, pr_branches=False, shown_prs=None):
    words = line.split()
    wait = {w["film"]: w for w in items}
    if not words:
        return [], None, None
    kw = words[0].upper()
    if kw == "YES" and len(words) == 2 and words[1].upper() == "ALL":
        return [], "\"all\" counts as nothing: give one yes per reel, after looking at it (YES <film>)", None
    if kw == "YES" and len(words) == 2 and re.fullmatch(r"PR\d+", words[1].upper()):
        n = words[1].upper()[2:]
        head, why = pr_head(root, n, pr_branches)
        if not head and why.startswith("REFUSED: "):
            return [], f"the yes to pull request {n} is not recorded: {why[9:]}", None
        if not head:
            return [], (f"the yes to pull request {n} is not recorded: its head commit could not be read ({why}). Your yes is "
                        f"for that exact head, so it is recorded only once GitHub can be reached: try again"), None
        if shown_prs is not None and n not in shown_prs:
            return [], (f"the yes to pull request {n} is not recorded: it was not shown at this desk (only your own open "
                        f"pull requests are shown); look at it first"), None
        if shown_prs is not None and not head.startswith(shown_prs[n]):
            return [], (f"the yes to pull request {n} is not recorded: it changed since it was shown (head {shown_prs[n][:8]} "
                        f"then, {head[:8]} now). It is shown again below: look at it again"), ("reshow",)
        return [("rule_yes", f"PR{n}", {"detail": {"head": head}})], f"yes to pull request {n} at its head {head[:8]}: merging it", ("merge", n, head)
    if kw == "NO" and len(words) >= 2 and re.fullmatch(r"PR\d+", words[1].upper()):
        return ([("no", words[1].upper(), {"detail": {"reason": " ".join(words[2:])}})], f"no to {words[1].upper()}: closing it",
                ("close", words[1].upper()[2:]))
    if kw in ("YES", "NO") and len(words) == 3 and words[1].upper() == "LIST":
        if words[2] != now.date().isoformat():
            return [], f"the cleanup list on the desk is today's ({now.date()}); {words[2]} is not waiting", None
        fp, folders, _ = cleanup_list(root)
        if not fp:
            return [], "there is no cleanup list to answer", None
        kind = "list_yes" if kw == "YES" else "no"
        return [(kind, "cleanup", {"detail": {"list_fp": fp, "date": words[2], "folders": folders}})], f"{kw.lower()} to the cleanup list of {words[2]}", None
    if kw == "YES" and [w.upper() for w in words[1:]] == ["STANDING", "CLEANUP"]:
        return [("list_yes", "cleanup", {"detail": "standing"})], "standing yes: the cleanup deletes without asking from now on", None
    if kw == "PICK" and len(words) == 2 and re.fullmatch(r"[a-z][a-z0-9-]*", words[1].lower()):
        look = words[1].lower()
        return [("look_pick", "look", {"detail": {"look": look}})], f"pick: the {look} swatch may go forward to pilot", None
    if kw == "AWAY" and len(words) == 4 and words[2].upper() == "TO":
        try:
            a, b = dt.date.fromisoformat(words[1]), dt.date.fromisoformat(words[3])
        except ValueError:
            return [], "AWAY needs two dates: AWAY 2030-02-04 TO 2030-02-08", None
        return [("away", "away", {"detail": {"from": a.isoformat(), "to": b.isoformat()}})], f"away {a} to {b}", None
    if kw == "DRAFT" and len(words) >= 2:
        if len(words) > 2:
            return [], "one answer per line, one film, no other words: write DRAFT <film> on its own", None
        want = words[1].rstrip(".,!")
        b = next((x for x in E.old_booked(root) if x["film"].lower() == want.lower()), None)
        if not b:
            return [], f"{want} is not an old booked reel (data/old_booked.csv); DRAFT is only for those", None
        if not b["slot"] or L.parse_time(b["slot"]) <= now:
            return [], f"{b['film']}'s slot {b['slot']} has passed: it has posted, so there is nothing to move", None
        if b["film"] in E.drafted(st["events"]):
            return [], f"{b['film']} is already in Drafts", None
        if b["film"] in E.draft_yes(st["events"]):
            return [], f"{b['film']} already has a DRAFT yes; it moves when the reel that replaces it is scheduled", None
        return [("draft_yes", b["film"], {"detail": {"slot": b["slot"], "title": b["title"], "rated": b["verdict"]}})], \
            f"yes: the old booked reel {b['film']} ({b['slot']}) goes to Drafts once the reel that replaces it is scheduled", None
    if kw in ("YES", "NO", "CHANGE", "NOTE") and len(words) >= 2:
        film = words[1].upper().rstrip(".,!")
        if not FILM.match(film):
            return [], f"\"{words[1]}\" is not a film; one answer per line names one film", None
        if kw == "YES" and len(words) > 2:
            return [], "one answer per line, one film, no other words: write YES <film> on its own", None
        if kw == "NOTE":
            return [("founder_note", film, {"detail": " ".join(words[2:])})], f"note on {film} kept", None
        if kw in ("NO", "CHANGE") and film not in wait:
            led = L.Ledger(root).get(film)
            gone = led and (led["status"] in ("released", "confirmed", "dropped")
                            or (led["release_at"] and L.parse_time(led["release_at"]) <= now))
            if not (film in st["films"] and st["films"][film]["made"]) or gone:
                return [], f"{film} is not a reel made and not yet posted", None
        elif film not in wait and (L.Ledger(root).get(film) or {}).get("status") == "dropped":
            note = (L.Ledger(root).get(film) or {}).get("founder_note") or "its deadline passed"
            return [], f"too late: {film} was dropped ({note}); a yes now changes nothing", None
        elif film not in wait:
            known = film in st["films"] and st["films"][film]["yes"]
            return [], f"{film} is not waiting" + (" (it already has a yes for this cut)" if known else ""), None
        if kw == "YES":
            fps = E.reel_fps(root, film)
            if not fps:
                return [], f"{film}'s upload file, caption or cover is missing: there is nothing to approve", None
            if not E.same_cut(fps, wait[film]["made"]):
                return [], f"{film}'s files changed after it was made: the making job must re-make it before a yes", None
            if not opened.get(film):
                return [], f"{film}'s cut has not been opened at this desk: look at it first", None
            return [("yes", film, fps)], f"yes to {film} (this cut)", None
        if kw == "NO":
            if len(words) < 3 or words[2].lower() not in ("shelf", "drop"):
                return [], "NO needs where it goes: NO <film> shelf <reason> or NO <film> drop <reason>", None
            return [("no", film, {"detail": {"to": words[2].lower(), "reason": " ".join(words[3:])}})], f"no to {film} ({words[2].lower()})", None
        return [("change", film, {"detail": " ".join(words[2:])})], f"change asked for {film}", None
    if kw == "YES":
        return [], "a yes needs a film: YES <film>", None
    return [], "that counts as nothing at the desk: answers are YES, NO, CHANGE, NOTE, DRAFT or AWAY with a film or PR", None


def after_answer(root, names, msg, now, after, pr_branches, no_push):
    """Push his answer first, then merge or close the pull request (review 13: GitHub's watcher, run on the merge,
    must already see his rule_yes). A yes that could not be pushed is not merged; with --no-push nothing is merged or
    closed (review 15, S4). Returns the lines to print."""
    out, pushed = [], not no_push
    if not no_push:
        res = push(root, names, msg, now)
        out.append(res)
        pushed = res == "pushed"
    if after and after[0] == "merge":
        out.append(merge_pr(root, after[1], pr_branches, now, after[2]) if pushed else
                   f"PR{after[1]} not merged: --no-push, your yes is written here only" if no_push else
                   f"PR{after[1]} not merged: your yes is written here but not pushed yet, and GitHub must see it before "
                   f"the merge; type YES PR{after[1]} again once the push goes through")
    if after and after[0] == "close":
        out.append(close_pr(root, after[1], pr_branches) if pushed else
                   f"PR{after[1]} not closed: your no is written here but not pushed" + (" (--no-push)" if no_push else ""))
    return out


def show_notes(root):
    """The local runner's desk notes (an alarm it could not email, R7-35): shown first, the last five."""
    p = os.path.join(root, "studio", "runner", "desk_notes.txt")
    lines = [x.rstrip("\n") for x in open(p, encoding="utf-8")] if os.path.isfile(p) else []
    if lines:
        print("FROM THE LOCAL RUNNER AND THE DESK (the runner's notes are also emailed to you by its scheduled task, once that task exists):")
        for x in lines[-5:]:
            print("  " + x.replace("\t", "  ", 1))
        print()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--now")
    ap.add_argument("--no-push", action="store_true")
    ap.add_argument("--no-open", action="store_true")
    ap.add_argument("--pr-branches", action="store_true")
    a = ap.parse_args()
    now = dt.datetime.strptime(a.now, "%Y-%m-%d %H:%M") if a.now else dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30))).replace(tzinfo=None).replace(second=0, microsecond=0)
    show_notes(a.root)
    items, st = waiting(a.root)
    opened = {}
    show(a.root, items, opened, a.no_open)
    show_booked(a.root, now, st)
    show_cleanup(a.root, now)
    shown_prs = {}
    show_prs(a.root, a.pr_branches, shown_prs)
    print("\nType one answer per line; DONE to finish.")
    for raw in sys.stdin:
        line = raw.strip()
        if line.upper() == "DONE":
            break
        evs, reply, after = answer(a.root, line, now, items, opened, st, a.pr_branches, shown_prs)
        if not evs:
            if reply:
                print(f"> {line}\n  counts as nothing: {reply}")
            if after == ("reshow",):
                show_prs(a.root, a.pr_branches, shown_prs)
            continue
        names = []
        for kind, film, fields in evs:
            extra = dict(fields)
            if kind == "yes":
                extra["detail"] = {"cut_opened_at": now.strftime("%Y-%m-%d %H:%M")}
            names.append(E.write(a.root, now, "computer", kind, film, "desk.py", words=line, **extra))
        print(f"> {line}\n  recorded: {reply} ({', '.join(names)})")
        for x in after_answer(a.root, names, f"desk: {line}", now, after, a.pr_branches, a.no_push):
            print("  " + x)
        items, st = waiting(a.root)


if __name__ == "__main__":
    main()
