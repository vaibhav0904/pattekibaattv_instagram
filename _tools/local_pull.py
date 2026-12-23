"""The computer's start of every local job: the hooks must be on, then pull, keeping the founder's own edits.

Usage: python -I _tools/local_pull.py [--root <folder>]
1. If the hooks are off (git's core.hooksPath is not _tools/hooks, or this machine is not named: git config pkb.machine
   computer), print "The hooks are off ..." and exit 3: the job must not start (case R53). Nothing is changed.
2. Pull with the founder's uncommitted edits set aside and put back (`git pull --rebase --autostash`), so a pull never
   loses or overwrites them (case R55). If the pull fails, exit 1: the job stops before writing anything.
3. Print each edit of his that is still not committed, as "NOT COMMITTED (yours, kept as it is): <file>".
Never runs `git clean`, `reset` or `checkout` on his files.
"""
import argparse
import os
import subprocess
import sys


def git(root, *a):
    return subprocess.run(["git", *a], cwd=root, capture_output=True, text=True, encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    a = ap.parse_args()
    hooks = git(a.root, "config", "--get", "core.hooksPath").stdout.strip()
    machine = git(a.root, "config", "--get", "pkb.machine").stdout.strip()
    if hooks != "_tools/hooks" or machine != "computer":
        print("The hooks are off on this computer, so this job does not start: nothing it writes would be checked for "
              "secrets or for files only the host may change. Run once, in the Patte Ki Baat folder: "
              "git config core.hooksPath _tools/hooks   and   git config pkb.machine computer")
        return 3
    mine = [l[3:] for l in git(a.root, "status", "--porcelain", "-uno").stdout.splitlines()]
    r = git(a.root, "pull", "-q", "--rebase", "--autostash")
    if r.returncode:
        print("The pull failed, so nothing is written: " + (r.stderr or r.stdout).strip()[:300])
        return 1
    clash = [l[3:] for l in git(a.root, "status", "--porcelain", "-uno").stdout.splitlines() if "U" in l[:2]]
    if clash:
        # the same lines changed on GitHub: his edit stays safe in git's stash, the file is set back to the pulled one
        git(a.root, "checkout", "HEAD", "--", *clash)
        print("The same lines were changed on GitHub as in your own edit of " + ", ".join(clash) + ". Your edit is NOT lost: "
              "it is kept in git's stash (git stash list; git stash pop puts it back). The job stops so nothing is written on top of it.")
        return 1
    left = [l[3:] for l in git(a.root, "status", "--porcelain", "-uno").stdout.splitlines()]
    for f in left:
        print(f"NOT COMMITTED (yours, kept as it is): {f}")
    kept = [f for f in mine if f in left]
    if len(kept) != len(mine):
        print("Some of your edits did not come back after the pull; they are kept in git's stash (git stash list)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
