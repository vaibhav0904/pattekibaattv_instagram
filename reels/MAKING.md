# Making a reel

Last updated: 26 Dec 2026 · the folder stays under 3 GB: room is checked before a reel and a render; working files go once the reel is scheduled (founder) · 23 Dec 2026 · `studio/work/` named; leftovers of a reel on the shelf go on the cleanup list, and `cleanup.py shelf` finds a copy anywhere in `studio/` (review 8, R8-03) · a follow-up to a hit made before this folder (review 8, R7-09) · step 10: a follow-up's made event names its hit (`follow_up_of`, review 7) · step 11: only `upload.mp4` and the cover go to the shelf, checked by `cleanup.py shelf` (review 7, R7-30) · step 9 runs the packaging check (R45) · gate 1 runs `_tools/gate1.py` (case R88) · both gates run `_tools/check_making.py` (U-E4) · 22 Dec 2026 · no second copy of finished reels (founder) · 22 Dec 2026 · a reel is checked before it is offered (batch 6) · the three files a yes is given to are named

This runs on the founder's computer, by Claude or another tool, when the computer is on. The engine is `studio/engine/`; the topic, tags, forecast and four text files come from this folder.

## Before anything

1. **Pull the latest from GitHub.** If the pull fails, stop and say so. Do not make a reel from old rules. Never run `git clean` in this folder: it would delete the studio.
2. **Read:** `learning/PLAYBOOK.md`, the week's page in `week/weeks/` (its make requests come first: `agent/local/making.md`), and the topic's row in `topics/BANK.md` or `topics/TRENDING.md`, or the hit's kept script for a follow-up.

## The steps

| # | Step | Read | Write |
|---|---|---|---|
| 1 | Open the reel's folder: `reels/scripts/<film>/` for the text, `studio/making/<film>/` for the heavy files | | the two folders |
| 2 | Research: check every number in two sources | `reels/FACTS.md` | `research.md`, with the "Who it's for" block |
| 3 | Write the script, using the playbook's beliefs | `reels/RECIPE.md`, `learning/PLAYBOOK.md` | `script.txt`, with a line listing the belief IDs used |
| 4 | Gate 1: first `python -I _tools/gate1.py --film <film>` (advice, a party or leader named, a number with fewer than two independent sources: any line it prints stops the reel), then score the script | `reels/RECIPE.md`, `reels/FACTS.md` | the score in `research.md`, then `python -X utf8 -I _tools/check_making.py gate <film> 1`. FAIL (under 18, or a must-pass missed): stop; it names the lines that lost points |
| 5 | Plan the shots and beats | `visuals/SHOW.md`, the look's and motions' `SKILL.md` | `shots.md` |
| 6 | Run `python -I _tools/space.py check --new <film>` first, and `python -I _tools/space.py check` before each render; STOPPED means no start (`agent/local/making.md` step 3). Make the reel in the house look, or the look the week's page names. Once the final video is made, delete its render bundle (`studio/making/<film>/bundle*/`, about 230 MB) | the skills | `studio/making/<film>/` |
| 7 | Watch it start to finish as a viewer | | |
| 8 | Write the beat map from the reel's own timeline: each beat's start and end second, line and shot | `data/COLUMNS.md` | `beats.csv` |
| 9 | Gate 2: score the finished reel, and check its packaging (`reels/PACKAGING.md`; `python -I _tools/packaging.py check --film <film>` must pass) | `reels/RECIPE.md` | the score in `research.md`, then `python -X utf8 -I _tools/check_making.py gate <film> 2`. FAIL (under 18, or a must-pass missed), or packaging incomplete: it does not go to the desk |
| 10 | Write the reel's tags, forecast and the beliefs it tests in `reels/scripts/<film>/tags.json`. **Then run `python -I _tools/ledger.py precheck --film <film>`: if it refuses, stop; the reel is not offered, and a `failed` event names each missing item** (the host refuses such a reel too, and the slot is filled by `week/SWAP.md`). Only if it passes, add a `made` event with the fingerprints of the upload file (`studio/making/<film>/upload.mp4`), the caption (`reels/scripts/<film>/caption.txt`) and the cover (`studio/making/<film>/cover.png`), written with `_tools/events.py`; a follow-up's `made` event also carries `follow_up_of` with the hit's film, so `_tools/due.py` can tell whether it was made within 48 hours of the flag | `reels/TAGS.md`, `agent/SYNC.md` | `tags.json`, `data/events/` (the host adds the ledger row; `ledger.py` refuses missing tags or a missing `beats.csv`) |
| 11 | Move exactly two files from `studio/making/<film>/` to `studio/shelf/<film>/`: `upload.mp4` (the copy that is uploaded) and the cover the `made` event names. Nothing else goes to the shelf: no other cut or render, no full-size master, no plates, stills, contact sheets, voice takes or build folders. Those stay in `studio/making/<film>/` or `studio/work/<film>/` (below) until the reel is scheduled; then the cleanup deletes them. Then `python -I _tools/cleanup.py shelf` must print 0 extra files and no copy; the reel now waits at the desk | `agent/local/approval.md` | `studio/` |
| 12 | Push `reels/scripts/<film>/` and the event | `agent/SYNC.md` | |

## The studio's folders

- **`studio/making/<film>/`:** the reel while it is made (step 6).
- **`studio/work/<film>/`:** working copies kept out of the shelf: voice takes, plates, builds, contact sheets, full-size renders and the cut the upload copy was made from (S193 to S195 left 2.4 GB there on 23 Dec 2026). Like `studio/making/<film>/`, it is not a place to keep a reel: once the reel's `upload.mp4` is on the shelf, both are leftovers, and they go by themselves once the reel is scheduled on Instagram (founder, 26 Dec 2026). While it is not scheduled, `python -I _tools/cleanup.py list` puts them on the cleanup list for the founder's yes (`agent/local/cleanup.md`). A folder of a reel not yet on the shelf, or one that is not a reel (a dry run, a scene test), is never listed.
- **`studio/shelf/<film>/`:** only `upload.mp4` and the cover (step 11), until the reel is live.

`python -I _tools/cleanup.py shelf` fails on any file elsewhere under `studio/` with the same bytes as a shelf `upload.mp4`, so a second copy is seen wherever it is.

## Posting

Only after the founder's yes at the desk (`agent/local/approval.md`, `agent/local/posting.md`). Approved reels are scheduled ahead in Business Suite at once, for every slot of the next 7 days, so a slot does not need the computer on.

## After posting

**There is no second copy** (founder, 22 Dec 2026): a finished reel waits only in `studio/shelf/<film>/` on his drive. If it is lost before posting, it is made again from `reels/scripts/<film>/`. The cleanup (`agent/local/cleanup.md`) deletes the reel's `studio/shelf/<film>/` (and anything left in `studio/making/<film>/`) once the daily pull finds it live. The text files in `reels/scripts/<film>/` stay, with the caption and the cover's text.

## Follow-up to a hit

Made fresh from the hit's kept `script.txt` and `shots.md`, since its audio and pictures are gone; for a hit made before this folder (S182 and older), from `studio/old_texts/instagram/films/` (the old folder's text files, kept on the founder's computer when it was deleted). Made within 48 hours of the hit flag, by the deadline `_tools/due.py` prints (the week page shows the same).
