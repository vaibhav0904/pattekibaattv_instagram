# Patte Ki Baat on Instagram: the map

Last updated: 26 Dec 2026 · the 3 GB limit in place of the old folder line (founder) · 23 Dec 2026 · start step 3: the pause and the spending limit (`_tools/gate.py`) · the slot count left to its page · the secrets line made true: never in git, the one allowed file is `studio/.env` (review 7, R7-17, R7-32) · 21 Dec 2026 · first version

**What this is.** The system that chooses, makes and learns from the Instagram reels of Patte Ki Baat (Kalu, Chinki and Nana explain money in Hindi). The goal is in `scoreboard/GOAL.md`. Every reel is made for one viewer, described in `viewer/VIEWER.md`. Instagram only.

## Start of every run

1. Read `scoreboard/NOW.md`, `learning/PLAYBOOK.md`, and the last two weeks of `decisions/LOG.md`.
2. Then open only the folder the task needs (table below). Read its `CONTEXT.md` first.
3. If a `PAUSE` file is in this folder, or `python -I _tools/gate.py <job>` prints "skip" (the monthly spending limit is reached), do only the pull, the alarms and the nightly update, and nothing else.
4. Stop when the task is done. Do not read `_archive/` unless asked.

## The folders

| Folder | What is in it |
|---|---|
| `scoreboard/` | The goal, and where we stand today |
| `viewer/` | Who every reel is for, why he sends a reel, the test groups |
| `topics/` | Topic rules, the evergreen bank, trending news, his year, sources |
| `reels/` | The recipe, tags, fact rules, the making steps, each reel's kept text files |
| `visuals/` | The show's fixed rules, look and motion skills, visual tests, ideas |
| `week/` | The slots, the swap rule, the shelf, the profile |
| `data/` | The ledger (one row per reel), daily pulls, readings, graphs |
| `learning/` | The playbook of beliefs, the learning budget, verdicts, reviews |
| `agent/` | The agent's job files, local jobs, hosting notes, what needs a yes |
| `reports/` | Every update sent to the founder, and every change notice |
| `decisions/` | The dated decision log, the proposal, the build plan |
| `tests/` | User stories, test cases, made-up rehearsal data, test runs |
| `_tools/` | The small scripts |
| `studio/` | Making: voice, pictures, renders. Never on GitHub |
| `_archive/` | Retired pages |

## Where to go

| When asked… | Go to | Stop at |
|---|---|---|
| How are we doing? | `scoreboard/NOW.md` | the pace line |
| Who is this for? | `viewer/VIEWER.md` | the profile table |
| What should we make next? | `topics/BANK.md`, `topics/TRENDING.md` | the top of the list |
| Is this topic allowed? | `topics/RULES.md` | the filters |
| Make a reel | `reels/MAKING.md` | its last step |
| How should it look? | `visuals/CONTEXT.md` | the skill named there |
| What is posting this week? | `week/weeks/` (latest) | |
| Why did a reel do well or badly? | `learning/verdicts/<film>.md` | |
| What have we learned? | `learning/PLAYBOOK.md` | |
| What happened today, or this week? | `reports/daily/`, `reports/weekly/` (latest) | |
| What changed, and why? | `reports/CHANGES.md` | |
| What did we decide? | `decisions/LOG.md` | |
| What needs the founder's yes? | `agent/CONTEXT.md` | |
| Run or check the tests | `tests/CONTEXT.md` | |

## Three lines that apply everywhere

- Nothing is posted, replied to or changed on Instagram without the founder's yes (`agent/CONTEXT.md`).
- Secrets (tokens, passwords) never enter git; the only secrets file in this folder is the git-ignored `studio/.env`, and the host's live only in its private `.env` (`agent/SECRETS.md`).
- This folder stays under 3 GB: check with `python -I _tools/space.py size` (`agent/local/cleanup.md`; founder, 26 Dec 2026).
