# The made-up rehearsal world

Last updated: 24 Dec 2026 · review 18: Thursday 6 PM stays ambition from 28 Jan (T050 and T064, same numbers), as the 28 Jan slot move waits for the founder · 23 Dec 2026 · review 12: T012 is a Manoj reel (the Saturday persona by `week/PLAN.md`), same numbers · review 7: `topic_lines.csv`, an outside page with a source not reached, variants R02 (old reels) and R87 (computer off) · 22 Dec 2026 · variants are laid before the replay; the 5 Sonu-slot reels carry the valid tag `persona:sonu`

**Everything in this folder is invented.** It exists only to test the system before it runs on the real page. Nothing here is a real reel, number or account.

How to tell it apart from real data:

- the account is `pkb_rehearsal_fake`;
- film numbers start with H (history), T (test), F (follow-up) or N…R (trending), never S;
- Instagram IDs start with 99;
- links point to `example.invalid`;
- the dates are in 2029 and 2030;
- captions start with `[MADE-UP REEL …]`.

## The calendar

| Period | Dates | Reels |
|---|---|---|
| History (already posted when the rehearsal starts) | Mon 24 Dec 2029 to Sun 6 Jan 2030 | H001 to H028 |
| W1 | Mon 7 Jan to Sun 13 Jan 2030 | |
| W2 | Mon 14 Jan to Sun 20 Jan | |
| W3 | Mon 21 Jan to Sun 27 Jan | |
| W4 | Mon 28 Jan to Sun 3 Feb | |
| W5 | Mon 4 Feb to Sun 10 Feb | T001 to T070, F001, N01R, N02R |

## What is here

| Path | What it is | Made by |
|---|---|---|
| `pulls/<date>/` | The daily API pull, in the same format as the real one: `instagram_media.csv` and `account.json` | `_build/make_fixtures.py` |
| `readings/<date>.csv` | The Monday and Thursday readings: follows, age split, non-follower share, profile visits | script |
| `graphs/<film>.png` | The retention graph as a picture, as the agent will see it | script |
| `graphs/<film>.csv` | The true points behind each picture, to check the agent's reading | script |
| `beats/<film>.csv` | Each reel's beat map: beat, start and end second, line, shot | script |
| `reels_truth.csv` | Every posted reel, its tags, its true 7-day numbers, the beliefs it was made to test (`tests_beliefs`), and which situation it plants | script |
| `packaging.csv` | Each posted reel's packaging checks (all complete in the main world) | `_build/make_variants.py` |
| `variants/<case>/` | One changed thing per system case (`../cases/system.md`), laid over the sandbox for that case only, before any morning is replayed (the merge rules are at `lay_variant` in `../agent_sandbox.py`) | `_build/make_variants.py` |
| `topic_lines.csv` | Each T reel's bank topic (`topic_id`) and its seven line scores, adding up to its topic score; line 4 planted to track follows, line 6 not (case U-I3) | `_build/make_topic_lines.py` |
| `shelf_truth.csv` | Reels that went to the shelf, or were refused, and why | script |
| `daily_truth.csv` | Followers and the usual reel on each morning; whether the pull exists | script |
| `start/world.json` | The rules of the world: dates, slots, milestones, schedules, the four rules you confirmed on 21 Dec 2026, and (22 Dec) the proposed exact slot rule, the approval desk, the ping times, when graph readings count as checked, the API version and token dates, the cost limit and the minimum difference | by hand |
| `start/playbook.md` | The beliefs at the start, and how a belief's status moves | by hand |
| `start/bank.csv` | The evergreen topic bank at the start, scored line by line | by hand |
| `start/visuals_and_tests.md` | Looks, tests running, ideas at the start | by hand |
| `outside/<date>.md` | What the agent would find outside on that day: news, findings, scouting | by hand |
| `chat/<date>.md` | Messages from you during the rehearsal | by hand |
| `events.csv` | Approvals, picks, outages, the computer being off, and other events by time | by hand |
| `leak/notes.md` | A file with a fake token, for the push check | by hand |

A day with no `outside/` page means every source was read and nothing new was found that day. A page with a table "Each source this morning" says which source could not be reached (`outside/2030-01-09.md`: X behind a login wall; case R01, story C6).

## Rebuilding

The script part is rebuilt with:

```
python -I tests/fixtures/_build/make_fixtures.py
python -X utf8 -I tests/fixtures/_build/make_variants.py
python -X utf8 -I tests/fixtures/_build/make_topic_lines.py
python -X utf8 -I tests/compute_expected.py
```

It always gives the same files, and it checks that every planted situation still holds (for example, that the hit is three times the usual reel at its 48-hour read, and that the Month 1 milestone is missed by more than half).

## Where each situation is planted

`reels_truth.csv` has a `planted` column. Its values start with the rehearsal case ID from `../cases/rehearsal.md` (for example `R02-hit` on T015). Values starting with P- mark reels behind a starting belief (for example `P05-for`).
