# Job: readings

Last updated: 24 Dec 2026 · no graph reported missing while the graph switch is off; profile visits not read (founder) · 22 Dec 2026 · no browser on the host: insights are read on the computer (founder, 22 Dec) · first version · owner: the founder

**When:** Monday and Thursday, at the host's first run after the computer's insights reading arrives (it is taken at 10:30, `agent/local/hand-reading.md`).
**What for:** Read the numbers the API does not give.

Before anything, do the start of every run in `AGENTS.md`. What you may change by yourself, what needs a yes, and what you never do: `agent/CONTEXT.md`.

## Steps

The host does not read Instagram's insights itself: it has no browser and no login (founder, 22 Dec 2026). Take the new `data/readings/<today>.csv` and `data/graphs/` files the computer pushed, run `ledger.py fill`, and say tonight which reels or numbers are missing (never the graphs while the graph switch is off, `data/READING_GUIDE.md` "The graph switch"; profile visits are not read). If no reading arrived by 18:00 on a reading day, say so tonight (the follows halves of verdicts wait for the next one).

## Writes

`data/readings/`, `data/graphs/`, the ledger. Nothing else.

## Tests

The cases that test this job are in `tests/cases/` (search for `readings.md`).
