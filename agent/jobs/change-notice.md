# Job: change-notice

Last updated: 21 Dec 2026 · first version · owner: the founder

**When:** Whenever the agent rewrites a page, moves a belief, changes a score or rank outside the daily re-rank, moves a slot, drops a topic, or proposes a rule change.
**What for:** Tell the founder at once.

Before anything, do the start of every run in `AGENTS.md`. What you may change by yourself, what needs a yes, and what you never do: `agent/CONTEXT.md`.

## Steps

Send the notice in the format in `reports/FORMATS.md` (page, before, after, because, status), and add its line at the top of `reports/CHANGES.md`. Routine re-ranking of the bank waits for the nightly update.

## Writes

`reports/CHANGES.md`. Nothing else.

## Tests

The cases that test this job are in `tests/cases/` (search for `change-notice.md`).
