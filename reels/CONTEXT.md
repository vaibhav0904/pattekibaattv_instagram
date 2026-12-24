# Reels

Last updated: 23 Dec 2026 · `old_tags.json` for the old booked reels (review 7) · PACKAGING.md · first version

How a reel is built and checked, and the text kept from every reel.

## Pages

| Page | Holds | Owner |
|---|---|---|
| `RECIPE.md` | The shape of a reel, the 10 checks and the two gates (18 of 24) | Founder |
| `TAGS.md` | The tags every reel carries, and their allowed values | Founder |
| `FACTS.md` | Two sources for every number; no advice; no party or leader | Founder |
| `PACKAGING.md` | What a finished reel carries before it is offered (cover, caption, hashtags, the AI line, the quality checks) | Founder |
| `MAKING.md` | The making steps, from pulling the repo to pushing back | Founder |
| `scripts/<film>/` | Kept for every reel: `script.txt`, `shots.md`, `research.md`, `beats.csv`. For an old booked reel (`data/old_booked.csv`) only `old_tags.json`: the tags the old folder's files give, read for `ledger.py import-booked` | Making job |

## Read first

To make a reel, read `MAKING.md` and follow it. It says which other pages to open.

## Rules for this folder

- No reel goes to the ledger without its tags, its forecast and its beat map.
- The four text files are kept after the video files are deleted.
