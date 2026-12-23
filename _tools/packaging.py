"""The packaging check (reels/PACKAGING.md): is a finished reel complete enough to be put to the founder?

Usage:  python -I _tools/packaging.py check --film T029 [--root <folder>] [--sheet <packaging.csv>]
Reads the reel's sheet (default reels/scripts/<film>/packaging.csv; a sheet with several reels has a `film` column) and
its files. Prints "refused <film>: missing <items>" and exits 1 if any item is `no`, the film has no row, or the sheet
says `yes` where the files say otherwise (cover file, the AI line, #pattekibaat, #viral). Exit 0: complete.
It only reads. The making job runs it before the `made` event (reels/MAKING.md step 10).
"""
import argparse
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import events as E  # noqa: E402

# The Instagram AI label is not an item (founder, 23 Dec 2026: "leave the AI label"); the caption's AI line stands for it.
# An `ai_label` column in an old sheet is ignored.
NAMES = {"cover": "cover", "caption_house_format": "caption in the house format", "hashtags": "hashtags", "ai_line": "AI line",
         "size_1080x1920": "size 1080x1920", "sound_on": "sound on", "no_watermark": "no watermark"}


def check(root, film, sheet=None):
    sheet = sheet or os.path.join(root, "reels", "scripts", film, "packaging.csv")
    if not os.path.isfile(sheet):
        return ["the packaging sheet (no row recorded)"]
    row = next((r for r in csv.DictReader(open(sheet, encoding="utf-8")) if (r.get("film") or film) == film), None)
    if not row:
        return ["the packaging sheet (no row recorded)"]
    missing = [n for k, n in NAMES.items() if (row.get(k) or "").strip().lower() != "yes"]
    f = E.reel_files(root, film)
    cap = open(f["caption"], encoding="utf-8").read() if f["caption"] else ""
    if "cover" not in missing and not f["cover"]:
        missing.append("cover (the sheet says yes, the file is not there)")
    if "AI line" not in missing and not (re.search(r"education only", cap, re.I) and re.search(r"made with AI", cap, re.I)):
        missing.append("AI line (the sheet says yes, the caption has none)")
    if "hashtags" not in missing and ("#pattekibaat" not in cap.lower() or "#viral" in cap.lower()):
        missing.append("hashtags (the caption needs #pattekibaat and never #viral)")
    return missing


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["check"])
    ap.add_argument("--film", required=True)
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--sheet")
    a = ap.parse_args()
    missing = check(a.root, a.film, a.sheet)
    if missing:
        print(f"refused {a.film}: missing " + ", ".join(missing) + "; it is not offered to the founder (reels/PACKAGING.md)")
        sys.exit(1)
    print(f"{a.film}: packaging complete")


if __name__ == "__main__":
    main()
