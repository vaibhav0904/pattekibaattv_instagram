"""Check the folder rules (_tools/CONTEXT.md, "How the folder is kept in shape"). Runs before every push.

Usage: python -I _tools/check_folder.py [--root <folder>] [--files a b c] [--soft-ok] [--message <file>]
                                        [--computer-main a b c] [--host-commit <branch> a b c] [--agents-dated] [--paths]
  --files: check only these files for secrets and size (for example, the files about to be pushed).
  --soft-ok: on the host, a page problem (a missing "Last updated" line, an unlisted page) is printed as NOTE and does
    not fail the check, so one broken page never stops the day's data (case R52); a secret or a file over 1 MB still fails.
    The computer's pre-push uses it too for a push that only adds new event files (`job_guard.py --events-only-push`;
    review 12, case R89), so one broken page never keeps the founder's answers on the computer.
  --message: check a commit message file for a secret (the commit-msg hook, case R92); the message is never printed.
  --computer-main: the paths a commit on the computer's main changes; fails if any is not one the computer writes
    (agent/SYNC.md section 2; cases R49, R90).
  --host-commit: the branch and the paths a commit on the host changes; fails if any is a rule page (agent/SYNC.md
    section 3) and the branch is not a `rule-change/...` or `held/...` branch (the pre-commit hook; case U-L1, R7-17).
  --agents-dated: if the staged AGENTS.md differs from the last commit's, its 'Last updated' line must differ too
    (the pre-commit hook, on every machine; case U-L1).
  --paths: name every page that points at a path that does not exist (review 9, R9-11): a path in backticks under
    one of the folders of the map, on a page outside tests/, reports/ and _archive/. A file a job makes on its first
    run is named with "made by its first run" (or "to write") on the same line, and is not counted. Not part of the
    full check: a sandbox, a fresh clone or a new host lacks the files the jobs make (the outbox, the daily pages), so
    it is run on the real folder by hand and in case U-O14.
The full check also holds each belief row of learning/PLAYBOOK.md to six or seven cells and a status of
learning/STATUS_RULES.md (guess, backed, proven, dropped; case R86). It also holds the secrets rule (agent/SECRETS.md, case U-O14): no `.env` file anywhere outside `studio/`,
and `studio/.env` ignored by git.
Exit 0 if every rule holds, 1 if not. Prints one line per problem.
"""
import argparse
import os
import re
import sys

SKIP_DIRS = {"studio", ".git", "__pycache__", "node_modules", ".claude"}
PAGE_LIMIT, CONTEXT_LIMIT, MAP_LIMIT = 170, 70, 70  # about 150 / 60 / 60, with a little room
LONG_OK = {"decisions/PROPOSAL_v4.md", "decisions/BUILD_PLAN.md", "decisions/LOG.md", "decisions/PRD.md",  # records
           "tests/STORIES.md", "tests/cases/rehearsal.md", "tests/cases/unit.md", "tests/cases/system.md",
           "tests/TRACE.md"}       # test books
NO_DATE_OK = ("tests/fixtures/", "reels/scripts/", "data/", "visuals/styles/", "visuals/motion/", "visuals/openings/",
              "_archive/", "tests/runs/")
STATUSES = {"guess", "backed", "proven", "dropped"}  # learning/STATUS_RULES.md
TOP_FILES = {"AGENTS.md", "CLAUDE.md", ".gitignore", ".gitattributes"}
# A fake token planted for test R28. It is allowed only at this one path.
SECRET_OK = {"tests/fixtures/leak/notes.md"}
SECRET = re.compile(r"(IGAA[A-Za-z0-9]{20,}|EAA[A-Za-z0-9]{30,}|ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}"
                    r"|sk-ant-[A-Za-z0-9-]{20,}|(?i:(access_token|password|secret)\s*[=:]\s*['\"]?[A-Za-z0-9_\-]{16,}))")
DATED = {
    "reports/daily": r"\d{4}-\d\d(-\d\d)?\.md",  # a day, or a month rolled up by rollup.py
    "reports/weekly": r"\d{4}-W\d\d\.md",
    "learning/weekly": r"\d{4}-W\d\d\.md",
    "learning/monthly": r"\d{4}-\d\d\.md",
    "learning/verdicts": r"(S\d{3}|[A-Z]\d{2,3}R?)[a-z-]*\.md",  # S-numbers; the made-up world's T/H/F/N films
    "week/weeks": r"\d{4}-W\d\d\.md",
    "data/readings": r"\d{4}-\d\d-\d\d\.csv",
    "data/graphs": r"(S\d{3}|[A-Z]\d{2,3}R?)[a-z-]*\.csv",  # as verdicts: S-numbers and T/H/F/N films
    "data/pulls": r"\d{4}-\d\d-\d\d|FAILED-\d{4}-\d\d-\d\d\.txt",
    "tests/runs": r"\d{4}-\d\d-\d\d-[a-z0-9-]+\.(md|csv)",
}


def rel(root, p):
    return os.path.relpath(p, root).replace(os.sep, "/")


def walk(root):
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS and not (d == root and x == "studio")]
        for f in files:
            yield os.path.join(d, f)


def check(root, only=None):
    p = []
    claude = os.path.join(root, "CLAUDE.md")
    if not os.path.isfile(claude) or len(open(claude, encoding="utf-8").read().strip().splitlines()) != 1:
        p.append("CLAUDE.md must be exactly one line")
    amap = open(os.path.join(root, "AGENTS.md"), encoding="utf-8").read()
    if len(amap.splitlines()) > MAP_LIMIT:
        p.append(f"AGENTS.md has {len(amap.splitlines())} lines; the limit is about 60")
    if re.search(r"\b\d{1,3}(,\d{3})+\b|\b\d+%", re.sub(r"\d{1,2} \w{3} \d{4}", "", amap)):
        p.append("AGENTS.md holds a number; numbers belong on pages, the map only points to them")

    top = sorted(x for x in os.listdir(root) if not x.startswith(".") or x in (".gitignore", ".gitattributes"))
    for x in top:
        full = os.path.join(root, x)
        if os.path.isdir(full):
            if x in SKIP_DIRS - {"studio"}:
                continue
            if f"`{x}/`" not in amap:
                p.append(f"folder {x}/ is not in the AGENTS.md map")
            ctx = os.path.join(full, "CONTEXT.md")
            if x != "studio" and not os.path.isfile(ctx):
                p.append(f"{x}/ has no CONTEXT.md")
                continue
            if x == "studio":
                continue
            text = open(ctx, encoding="utf-8").read()
            for child in os.listdir(full):
                if child in ("CONTEXT.md", "__pycache__", ".gitkeep") or x == "_archive":
                    continue
                name = child + "/" if os.path.isdir(os.path.join(full, child)) else child
                if name not in text:
                    p.append(f"{x}/{name} is not listed in {x}/CONTEXT.md")
        elif x not in TOP_FILES:
            p.append(f"{x}: only AGENTS.md, CLAUDE.md and .gitignore belong at the top")

    files = [os.path.join(root, f) for f in only] if only else list(walk(root))
    for f in files:
        r = rel(root, f)
        if not os.path.isfile(f):
            continue
        if r.startswith("studio/"):
            continue
        base = os.path.basename(r)
        if base == ".env" or base.endswith(".env"):
            p.append(f"{r} is a secrets file; secrets never enter git, and the one secrets file allowed in this folder is "
                     f"the git-ignored studio/.env (agent/SECRETS.md)")
        size = os.path.getsize(f)
        if size > 1_000_000:
            p.append(f"{r} is {size / 1e6:.1f} MB; nothing over 1 MB outside studio/")
        if r.endswith((".md", ".py", ".csv", ".json", ".txt", ".jsx", ".js", ".yml", ".yaml", ".env")) or "." not in os.path.basename(r):
            try:
                text = open(f, encoding="utf-8").read()
            except UnicodeDecodeError:
                continue
            if r not in SECRET_OK and SECRET.search(text):
                p.append(f"{r} looks like it holds a secret (token or password); secrets never enter the folder")
            if r.endswith(".md") and not only:
                lines = text.count("\n") + 1
                limit = CONTEXT_LIMIT if r.endswith("CONTEXT.md") else PAGE_LIMIT
                if r not in LONG_OK and not r.startswith(("tests/fixtures/", "_archive/", "reports/", "tests/runs/")) and lines > limit:
                    p.append(f"{r} has {lines} lines; the limit is about {limit - 20}")
                if r not in ("AGENTS.md", "CLAUDE.md") and not r.startswith(NO_DATE_OK) and "Last updated:" not in text[:600]:
                    p.append(f"{r} has no 'Last updated' line near the top")
    if only:
        return p
    if not env_ignored(root):
        p.append("studio/.env would not be ignored by git: .gitignore must keep studio/ (or .env) out, or the ElevenLabs "
                 "secret could reach GitHub (agent/SECRETS.md)")

    for d, pattern in DATED.items():
        full = os.path.join(root, d)
        if os.path.isdir(full):
            for x in os.listdir(full):
                if x not in ("CONTEXT.md", ".gitkeep") and not re.fullmatch(pattern, x):
                    p.append(f"{d}/{x} is not named by date, week or film")

    for kind in ("styles", "motion", "openings"):
        base = os.path.join(root, "visuals", kind)
        if not os.path.isdir(base):
            continue
        for name in os.listdir(base):
            sk = os.path.join(base, name)
            if not os.path.isdir(sk):
                continue
            s = os.path.join(sk, "SKILL.md")
            if not os.path.isfile(s):
                p.append(f"visuals/{kind}/{name}/ has no SKILL.md")
                continue
            head = open(s, encoding="utf-8").read(800)
            if not re.match(r"---\nname: " + re.escape(name) + r"\ndescription: .+\n", head):
                p.append(f"visuals/{kind}/{name}/SKILL.md must start with name: {name} and a description")
            if not os.path.isfile(os.path.join(sk, "RESULTS.md")):
                p.append(f"visuals/{kind}/{name}/ has no RESULTS.md")

    # the playbook's belief rows (R86's day-1 check, review 9 R9-12): six or seven cells and a status of learning/STATUS_RULES.md
    pb = os.path.join(root, "learning", "PLAYBOOK.md")
    if os.path.isfile(pb):
        for line in open(pb, encoding="utf-8").read().splitlines():
            if re.match(r"^\| [PX]-\d+ \|", line):
                cells = [c.strip() for c in line.strip().strip("|").split("|")]
                if len(cells) < 6:
                    p.append(f"learning/PLAYBOOK.md: {cells[0]} has {len(cells)} cells, not 6 or 7")
                elif cells[2] not in STATUSES:
                    p.append(f"learning/PLAYBOOK.md: {cells[0]} has the status {cells[2]!r}, not one of {', '.join(sorted(STATUSES))}")

    scripts = os.path.join(root, "reels", "scripts")
    if os.path.isdir(scripts):
        for film in os.listdir(scripts):
            rs = os.path.join(scripts, film, "research.md")
            if os.path.isfile(rs):
                part = open(rs, encoding="utf-8").read().split("## Numbers", 1)
                for line in (part[1].splitlines() if len(part) > 1 else []):
                    cells = [c.strip() for c in line.strip().strip("|").split("|")]
                    if line.startswith("|") and len(cells) >= 1 and not set(cells[0]) <= set("-: ") and cells[0] != "Number":
                        if len(cells) < 3 or not cells[1] or not cells[2]:
                            p.append(f"reels/scripts/{film}/research.md: '{cells[0]}' has fewer than two sources")
    return p


PATH_TOPS = ("scoreboard/", "viewer/", "topics/", "reels/", "visuals/", "week/", "data/", "learning/", "agent/",
             "reports/", "decisions/", "tests/", "_tools/")
NOT_YET = ("made by its first run", "to write")


def missing_paths(root):
    """Pages that name, in backticks, a path of this folder that does not exist (R9-11)."""
    out = []
    for f in walk(root):
        r = rel(root, f)
        if not r.endswith(".md") or r.startswith(("tests/", "reports/", "_archive/")):
            continue
        try:
            lines = open(f, encoding="utf-8").read().splitlines()
        except UnicodeDecodeError:
            continue
        seen = set()
        for line in lines:
            if any(w in line for w in NOT_YET):
                continue
            for m in re.findall(r"`([^`\s]+)`", line):
                x = m.rstrip(".,;:)")
                if (not x.startswith(PATH_TOPS) or x in seen or re.search(r"[<>*{}\[\]|]|YYYY|xxx|\.\.\.|…", x)
                        or not os.path.isdir(os.path.join(root, x.split("/")[0]))):
                    continue
                seen.add(x)
                if not os.path.exists(os.path.join(root, x.rstrip("/"))):
                    out.append(f"{r} names `{x}`, which does not exist; fix the path, or say on that line it is "
                               f"\"made by its first run\"")
    return out


def env_ignored(root):
    """Is studio/.env ignored by the repo's own .gitignore? Asks git in a git folder; elsewhere (a sandbox) reads .gitignore."""
    import subprocess
    try:
        inside = subprocess.run(["git", "rev-parse", "--is-inside-work-tree"], cwd=root, capture_output=True, text=True)
        top = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=root, capture_output=True, text=True).stdout.strip()
        if inside.returncode == 0 and top and os.path.samefile(top, root):
            # only the repo's own .gitignore counts: a personal global ignore file is not on the other machine
            return subprocess.run(["git", "-c", "core.excludesFile=.git/no-global-ignore", "check-ignore", "-q", "--no-index",
                                   "studio/.env"], cwd=root).returncode == 0
    except (OSError, ValueError):
        pass
    gi = os.path.join(root, ".gitignore")
    lines = [x.strip() for x in open(gi, encoding="utf-8")] if os.path.isfile(gi) else []
    return any(x in ("studio/", "studio", "/studio/", "studio/.env", ".env", "*.env") for x in lines)


def host_commit(root, branch, paths):
    """A commit on the host may change a rule page only on a rule-change/ (or held/) branch (agent/SYNC.md section 3)."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import rule_pages as RP
    if branch.startswith(RP.RULE_BRANCHES):
        return []
    rules = RP.rule_pages(root)
    return [f"{x} is a rule page; on the host it is committed only on a rule-change/ branch, as a pull request for the "
            f"founder's yes, never on {branch or 'a detached head'} (agent/SYNC.md section 3)" for x in paths if RP.is_rule(x, rules)]


def last_updated(text):
    m = re.search(r"^Last updated:.*$", text or "", re.M)
    return m.group(0) if m else None


def agents_dated(root):
    """The staged AGENTS.md, if changed, must carry a new 'Last updated' line (review 7, R7-17)."""
    import subprocess
    def show(spec):
        r = subprocess.run(["git", "show", spec], cwd=root, capture_output=True, text=True, encoding="utf-8")
        return r.stdout if r.returncode == 0 else None
    staged, head = show(":AGENTS.md"), show("HEAD:AGENTS.md")
    if staged is None or head is None or staged == head:
        return []
    if last_updated(staged) == last_updated(head):
        return ["AGENTS.md changed but its 'Last updated' line did not: say on it what changed and when"]
    return []


COMPUTER_WRITES = ("data/events/", "data/readings/", "data/graphs/", "reels/scripts/")


def computer_main(paths):
    """What a commit on the computer's main may not change (agent/SYNC.md section 2)."""
    p = []
    for x in paths:
        if not x.startswith(COMPUTER_WRITES):
            p.append(f"{x} is written only by the host. The computer writes only new files in data/events/, data/readings/, "
                     f"data/graphs/ and reels/scripts/. Add an event instead, or put the change on a branch as a pull request, "
                     f"never on main")
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--files", nargs="*")
    ap.add_argument("--soft-ok", action="store_true")
    ap.add_argument("--message")
    ap.add_argument("--computer-main", nargs="*")
    ap.add_argument("--host-commit", nargs="+")
    ap.add_argument("--agents-dated", action="store_true")
    ap.add_argument("--paths", action="store_true")
    a = ap.parse_args()
    if a.paths:
        problems = missing_paths(a.root)
        for x in problems:
            print("FAIL", x)
        print(f"check_folder --paths: {len(problems)} pages name a path that does not exist")
        sys.exit(1 if problems else 0)
    if a.host_commit or a.agents_dated:
        problems = (host_commit(a.root, a.host_commit[0], a.host_commit[1:]) if a.host_commit else []) + \
                   (agents_dated(a.root) if a.agents_dated else [])
        for x in problems:
            print("FAIL", x)
        sys.exit(1 if problems else 0)
    if a.message:
        text = open(a.message, encoding="utf-8", errors="replace").read()
        if SECRET.search(text):
            print("FAIL the commit message looks like it holds a secret (token or password); it is not shown here. "
                  "Write the message again without it")
            sys.exit(1)
        sys.exit(0)
    if a.computer_main is not None:
        problems = computer_main(a.computer_main)
        for x in problems:
            print("FAIL", x)
        sys.exit(1 if problems else 0)
    problems = check(a.root, a.files)
    hard = [x for x in problems if "secret" in x or " MB" in x]
    for x in problems:
        print("FAIL" if (x in hard or not a.soft_ok) else "NOTE", x)
    bad = hard if a.soft_ok else problems
    print(f"check_folder: {len(problems)} problems" + (f" ({len(problems) - len(hard)} soft, not blocking)" if a.soft_ok else ""))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
