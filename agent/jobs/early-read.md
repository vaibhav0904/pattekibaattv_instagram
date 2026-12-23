# Job: early-read

Last updated: 23 Dec 2026 · the follow-up's 48 hours judged by `_tools/due.py`; old reels with a blank 48-hour number are never due (review 7) · the reels come only from _tools/due.py (first live run picked seven old reels) · a late read is marked and sent as a nightly row (case runs, batch 2) · a hit writes a make request (not while he is away: then one `ping` row says the follow-up was not made, `week/SWAP.md`); the yes is given at the desk (round 3 review)

**When:** At the first pull 48 hours or more after a reel posts.
**What for:** Find hits early; nothing else.

Before anything, do the start of every run in `AGENTS.md`. What you may change by yourself, what needs a yes, and what you never do: `agent/CONTEXT.md`.

## Steps

**Which reels: only those `python -I _tools/due.py --today <today>` lists under "early-read".** Never pick reels yourself. If it lists none, change nothing and add no outbox row. A reel marked late (a failed pull, or the host was down) is read the same way, and tonight's update says it was late.

0. If no pull came after 48 hours (a failed pull), wait for the next one and say so tonight: a nightly row "late: <film>'s 48-hour read was due <date>, the pull failed" (`_tools/outbox.py add --kind update --channel nightly`). A follow-up is never proposed without the hit flag.
1. Read the reel's `views_48h` in the ledger, and the usual reel from `scoreboard/NOW.md`.
2. **At 3 times the usual reel or more:** set `hit` = yes; write a make request on the week page (the follow-up, from the hit's kept `script.txt`, for the earliest slot by `week/SWAP.md` within 48 hours). Send a change notice and ping the founder that a follow-up is coming to the desk. His yes is given at the desk once it is made (deadline: 1 hour before its slot). Whether it was made in time is the last line of `_tools/due.py` ("follow-up (48 hours from the flag)"; the follow-up's `made` event names the hit in `follow_up_of`): "made in time", "waiting" with its deadline, or "follow-up not made in time". Not made, or no yes, by 48 hours: the request lapses, nothing is bumped, and the nightly says so in those words.
3. **Below 3 times:** nothing changes. No belief moves at 48 hours.

## Writes

the ledger (`hit`), the make request on the week page, a change notice. Nothing else.

## Tests

The cases that test this job are in `tests/cases/` (search for `early-read.md`).
