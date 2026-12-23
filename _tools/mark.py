"""The computer's mark on a commit, and which commits of a branch count as the computer's (review 11, R11-02, R11-01).

The mark is the one line "Pkb-Machine: computer" in a commit message, exactly: ASCII only, case-sensitive, the whole
line (a trailing carriage return aside). Only the computer's commit-msg hook adds it. The audit (`rule_pages.py`), the
host's pre-push (`job_guard.py`), the founder-answer check (`events.provenance`) and the GitHub watcher (`gh_watch.py`)
all ask has_mark() here, so a look-alike (a Kelvin sign K, a dotless i, other case) never counts anywhere.
The host's hooks refuse any line that even looks like it (looks_like_mark), so the host never sends one.

Which commits count as the computer's on a branch (computer_commits): a commit on the branch's first-parent line that
carries the mark (or, made before the mark existed, is not labelled the host's: TRAILER_FROM), and every side commit of
a merge on that line which itself counts (a merge the computer made). A mark on a pull request's side commit merged by
GitHub or by the host counts for nothing: only a counted `rule_yes` approves those.

Usage (the commit-msg hook):  python -I _tools/mark.py has <message file>      exit 0 if the exact mark is there
                              python -I _tools/mark.py looks <message file>    exit 0 if any line looks like the mark
"""
import datetime as dt
import re
import subprocess
import sys
import unicodedata

MARK_LINE = "Pkb-Machine: computer"
TRAILER_FROM = dt.datetime(2026, 12, 24, 0, 0)  # IST: commits before this were made before the computer's mark existed
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
PR_MERGE = re.compile(r"Merge pull request #?(\d+)")


def has_mark(body):
    """True only if one line of the message is exactly MARK_LINE (R11-02)."""
    return any(line.rstrip("\r") == MARK_LINE for line in (body or "").split("\n"))


def looks_like_mark(body):
    """True if any line, folded every way Unicode allows, starts like the mark: what the host must never send."""
    for line in (body or "").split("\n"):
        s = unicodedata.normalize("NFKD", unicodedata.normalize("NFKC", line).casefold().replace("\u0131", "i"))
        s = "".join(ch for ch in s if ch.isascii() and ch.isalnum())
        if s.startswith("pkbmachine"):
            return True
    return False


def git(root, *a):
    return subprocess.run(["git", "-c", "core.quotePath=false", *a], cwd=root, capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


def ist(iso):
    """A git %cI time as a naive IST time, the clock event files are written in."""
    try:
        return dt.datetime.fromisoformat(iso.strip()).astimezone(IST).replace(tzinfo=None)
    except ValueError:
        return None


def commit_is_computer(when, who, subject, body, me=""):
    """The rule for one commit, by its own message: the exact mark; or, before TRAILER_FROM, any commit not labelled the
    host's (a "host:" subject, the host's own git user) and not a pull-request merge."""
    if has_mark(body):
        return True
    t = ist(when)
    return bool(t and t < TRAILER_FROM) and not (subject.startswith("host:") or bool(me and who == me)
                                                  or PR_MERGE.match(subject))


def first_parent(root, ref="HEAD"):
    """[(sha, [parents], committer time ISO, author, subject, body)] of ref's first-parent line, newest first."""
    out = git(root, "log", "--first-parent", "--format=%H%x1f%P%x1f%cI%x1f%an%x1f%s%x1f%B%x1e", ref).stdout
    rows = []
    for rec in out.split("\x1e"):
        rec = rec.strip("\n")
        if not rec:
            continue
        p = (rec.split("\x1f", 5) + [""] * 6)[:6]
        rows.append((p[0], p[1].split(), p[2], p[3], p[4], p[5]))
    return rows


_CACHE = {}


def computer_commits(root, ref="HEAD", me=""):
    """The set of full commit ids on ref that count as the computer's (see the top of this file)."""
    head = git(root, "rev-parse", "--verify", "--quiet", ref + "^{commit}").stdout.strip()
    key = (root, head, me)
    if key in _CACHE:
        return _CACHE[key]
    out = set()
    for sha, parents, when, who, subj, body in first_parent(root, ref) if head else []:
        if not commit_is_computer(when, who, subj, body, me):
            continue
        out.add(sha)
        if len(parents) >= 2:
            for p in parents[1:]:
                out.update(git(root, "rev-list", p, "--not", parents[0]).stdout.split())
    _CACHE[key] = out
    return out


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 2 or argv[0] not in ("has", "looks"):
        print(__doc__)
        return 2
    body = open(argv[1], encoding="utf-8", errors="replace").read()
    return 0 if (has_mark(body) if argv[0] == "has" else looks_like_mark(body)) else 1


if __name__ == "__main__":
    sys.exit(main())
