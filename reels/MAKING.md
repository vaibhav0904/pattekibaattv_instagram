# Making a reel

Last updated: 21 Dec 2026 · first version · owner: the founder

This runs on the founder's computer, by Claude or another tool, when the computer is on. Until the studio is set up (build Phase D), reels are made in the old folder with the old engine, but the topic, tags, forecast and four text files come from this folder.

## Before anything

1. **Pull the latest from GitHub.** If the pull fails, stop and say so. Do not make a reel from old rules. Never run `git clean` in this folder: it would delete the studio.
2. **Read:** `learning/PLAYBOOK.md`, the week's page in `week/weeks/`, and the topic's row in `topics/BANK.md` or `topics/TRENDING.md`.

## The steps

| # | Step | Read | Write |
|---|---|---|---|
| 1 | Open the reel's folder: `reels/scripts/<film>/` for the text, `studio/making/<film>/` for the heavy files | | the two folders |
| 2 | Research: check every number in two sources | `reels/FACTS.md` | `research.md`, with the "Who it's for" block |
| 3 | Write the script, using the playbook's beliefs | `reels/RECIPE.md`, `learning/PLAYBOOK.md` | `script.txt`, with a line listing the belief IDs used |
| 4 | Gate 1: score the script | `reels/RECIPE.md` | the score in `research.md`. Under 18, or a must-pass missed: stop |
| 5 | Plan the shots and beats | `visuals/SHOW.md`, the look's and motions' `SKILL.md` | `shots.md` |
| 6 | Make the reel in the house look, or the look the week's page names | the skills | `studio/making/<film>/` |
| 7 | Watch it start to finish as a viewer | | |
| 8 | Write the beat map from the reel's own timeline: each beat's start and end second, line and shot | `data/COLUMNS.md` | `beats.csv` |
| 9 | Gate 2: score the finished reel | `reels/RECIPE.md` | the score in `research.md`. Under 18: no slot |
| 10 | Add the reel to the ledger, with all its tags and its forecast | `reels/TAGS.md` | `python -I _tools/ledger.py add …` (refuses missing tags or a missing `beats.csv`) |
| 11 | Put it on the shelf, or in its slot | `week/SHELF.md` | `week/SHELF.md` |
| 12 | Push the four text files and the ledger row to GitHub | | |

## Posting

Only after the founder's yes (`agent/local/posting.md`). The reel is scheduled ahead in Business Suite from the founder's computer, so the slot does not need the computer on.

## After posting

The cleanup (`agent/local/cleanup.md`) deletes the reel's `studio/making/<film>/` once the daily pull finds it live. The four text files stay.

## Follow-up to a hit

Made fresh from the hit's kept `script.txt` and `shots.md`, since its audio and pictures are gone. Posted within 48 hours of the hit flag.
