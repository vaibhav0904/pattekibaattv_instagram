"""Which changed files are rule pages (agent/SYNC.md section 3), so the host can send them as a pull request, not to main.

Usage: python -I _tools/rule_pages.py [--root <folder>]
Prints, one per line, each file with a change not yet committed (or untracked) that is a rule page. The list of rule
pages is read from the first paragraph of agent/SYNC.md section 3, so the rule lives in one place. Used by
_tools/host_run.sh (case R51). Never writes.
"""
import argparse
import os
import re
import subprocess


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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    a = ap.parse_args()
    rules = rule_pages(a.root)
    out = subprocess.run(["git", "status", "--porcelain", "-z", "--no-renames", "-uall"], cwd=a.root, capture_output=True,
                         text=True, encoding="utf-8").stdout
    for e in out.split("\0"):
        if len(e) > 3 and is_rule(e[3:], rules):
            print(e[3:])


if __name__ == "__main__":
    main()
