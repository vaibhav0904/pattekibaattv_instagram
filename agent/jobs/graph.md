# Job: graph

Last updated: 22 Dec 2026 · no browser on the host: insights are read on the computer (founder, 22 Dec) · read at the first reading on or after day 7; drop_beat defined against each beat's usual loss

**When:** at the first reading (Monday or Thursday) on or after day 7; graphs come only with the readings.
**What for:** Read the retention graph against the beat map.

Before anything, do the start of every run in `AGENTS.md`. What you may change by yourself, what needs a yes, and what you never do: `agent/CONTEXT.md`.

## Steps

1. Record the graph as points into `data/graphs/<film>.csv` (second, share still watching). This file comes from the insights reading on the computer (`agent/local/hand-reading.md`); this job, on the host, does steps 2 to 5.
2. Join with `reels/scripts/<film>/beats.csv`. For each beat: the share watching at its start and end, and the loss.
3. Fill `hold_hook` … `hold_end`, `drop_second`, `drop_beat` with `ledger.py set`. **`drop_beat` is the beat that lost the most above its usual loss** (the median loss of that beat over the last 28 checked readings), not the beat with the biggest raw loss: every reel loses most in the hook. Under 500 views at 7 days: `graph_weak` = yes.
4. Write the plain reading into the reel's verdict (`learning/verdicts/<film>.md`).
5. Until the agent's reading has matched a careful reading on three reels, mark it "unchecked" in the verdict.

## Writes

`data/graphs/`, the ledger, the verdict. Nothing else.

## Tests

The cases that test this job are in `tests/cases/` (search for `graph.md`).
