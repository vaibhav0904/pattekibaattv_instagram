# Job: change-notice

Last updated: 22 Dec 2026 · messages go through the one outbox, `_tools/outbox.py` · first version · owner: the founder

**When:** Whenever the agent rewrites a page, moves a belief, changes a score or rank outside the daily re-rank, moves a slot, drops a topic, or proposes a rule change.
**What for:** Tell the founder at once.

Before anything, do the start of every run in `AGENTS.md`. What you may change by yourself, what needs a yes, and what you never do: `agent/CONTEXT.md`.

## Steps

Run `python -I _tools/outbox.py notice --page <path> --before "<what it was>" --after "<what it is now>" --because "<the reels or evidence>" --status done|waiting`. It writes the notice in the format of `reports/FORMATS.md` to the outbox (sent on WhatsApp at once) and its line at the top of `reports/CHANGES.md`. One notice per change; never write either by hand. Routine re-ranking of the bank waits for the nightly update.

## Writes

`reports/outbox.csv` and `reports/CHANGES.md`, only through `_tools/outbox.py`. Nothing else.

## Tests

The cases that test this job are in `tests/cases/` (search for `change-notice.md`).
