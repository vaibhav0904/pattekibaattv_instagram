# Job: graph

Last updated: 21 Dec 2026 · first version · owner: the founder

**When:** 7 days after a reel, with the reading.
**What for:** Read the retention graph against the beat map.

Before anything, do the start of every run in `AGENTS.md`. What you may change by yourself, what needs a yes, and what you never do: `agent/CONTEXT.md`.

## Steps

1. Record the graph as points into `data/graphs/<film>.csv` (second, share still watching).
2. Join with `reels/scripts/<film>/beats.csv`. For each beat: the share watching at its start and end, and the loss.
3. Fill `hold_hook` … `hold_end`, `drop_second`, `drop_beat` with `ledger.py set`. Under 500 views at 7 days: `graph_weak` = yes.
4. Write the plain reading into the reel's verdict (`learning/verdicts/<film>.md`).
5. Until the agent's reading has matched a careful reading on three reels, mark it "unchecked" in the verdict.

## Writes

`data/graphs/`, the ledger, the verdict. Nothing else.

## Tests

The cases that test this job are in `tests/cases/` (search for `graph.md`).
