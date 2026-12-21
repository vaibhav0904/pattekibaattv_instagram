# Job: early-read

Last updated: 21 Dec 2026 · first version · owner: the founder

**When:** At the first pull 48 hours or more after a reel posts.
**What for:** Find hits early; nothing else.

Before anything, do the start of every run in `AGENTS.md`. What you may change by yourself, what needs a yes, and what you never do: `agent/CONTEXT.md`.

## Steps

0. If no pull came after 48 hours (a failed pull), wait for the next one and say so tonight. A follow-up is never proposed without the hit flag.
1. Read the reel's `views_48h` in the ledger, and the usual reel from `scoreboard/NOW.md`.
2. **At 3 times the usual reel or more:** set `hit` = yes; propose a follow-up made from its kept `script.txt`, to post within 48 hours, in the earliest slot by `week/SWAP.md`. Send a change notice and ask for the founder's yes.
3. **Below 3 times:** nothing changes. No belief moves at 48 hours.

## Writes

the ledger (`hit`), a change notice. Nothing else.

## Tests

The cases that test this job are in `tests/cases/` (search for `early-read.md`).
