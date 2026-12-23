"""The gate on a look moving forward (visuals/CONTEXT.md: only the founder moves a look from swatch to pilot).

Usage:  python -I _tools/look_gate.py check <look> [--root <folder>]
Exit 0 and "allowed" only if the desk wrote a `look_pick` event for that look (`PICK <look>` at the desk,
`_tools/desk.py`). A pick in any other form (a chat line, a note, an event not written by desk.py) is no pick.
Exit 1 and "refused" otherwise. It only reads. Any job that sets a look's stage to pilot runs this first.
"""
import argparse
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import events as E  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["check"])
    ap.add_argument("look")
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    a = ap.parse_args()
    picks = [e for e in E.state(a.root)["look_pick"] if (e.get("detail") or {}).get("look") == a.look.lower()]
    if picks:
        print(f"allowed: the founder picked {a.look} at the desk on {picks[-1]['at']}")
        return 0
    print(f"refused: no desk pick for {a.look}; only his PICK {a.look} at the desk moves a look to pilot")
    return 1


if __name__ == "__main__":
    sys.exit(main())
