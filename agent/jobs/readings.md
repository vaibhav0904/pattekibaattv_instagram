# Job: readings

Last updated: 21 Dec 2026 · first version · owner: the founder

**When:** Monday and Thursday, 10 AM (once the insights-only login is proven; until then `agent/local/hand-reading.md`).
**What for:** Read the numbers the API does not give.

Before anything, do the start of every run in `AGENTS.md`. What you may change by yourself, what needs a yes, and what you never do: `agent/CONTEXT.md`.

## Steps

Follow `data/READING_GUIDE.md` for every reel posted in the last 28 days. Write `data/readings/<today>.csv`, then run `ledger.py fill`. Use only the insights-only login (`agent/HOSTING.md`). If a number cannot be seen, leave it blank and say so tonight.

## Writes

`data/readings/`, `data/graphs/`, the ledger. Nothing else.

## Tests

The cases that test this job are in `tests/cases/` (search for `readings.md`).
