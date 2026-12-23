# Job: change-notice

Last updated: 23 Dec 2026 · `--status request` for a make request (review 12) · `CHANGES.md` kept newest first by `outbox.py notice`, checked by `changes-check` (review 9, R9-12) · plain words and a "why it matters" line (`reports/PLAIN.md`) · 22 Dec 2026 · messages go through the one outbox, `_tools/outbox.py` · first version · owner: the founder

**When:** Whenever the agent rewrites a page, moves a belief, changes a score or rank outside the daily re-rank, moves a slot, drops a topic, or proposes a rule change.
**What for:** Tell the founder at once.

Before anything, do the start of every run in `AGENTS.md`. What you may change by yourself, what needs a yes, and what you never do: `agent/CONTEXT.md`.

## Steps

Run `python -I _tools/outbox.py notice --page <path> --before "<what it was>" --after "<what it is now>" --because "<the reels or evidence>" --matters "<why it matters, one sentence>" --status done|waiting|request` (`request` for a make request: the reel is not made yet, so the notice says it will be offered for his yes once made and asks nothing now; review 12). Write each of the four in plain words for someone who remembers nothing (`reports/PLAIN.md`): each reel by its number and title, each number with what it is compared to ("4,599 views in 2 days, about 3 times a normal reel's first week"), no system words. It writes the notice in the format of `reports/FORMATS.md` to the outbox (sent on WhatsApp at once) and its line in `reports/CHANGES.md`, which it keeps newest first by time (a line left out of order is put back in order at the next notice; `python -I _tools/outbox.py changes-check` checks the page). One notice per change; never write either by hand. Routine re-ranking of the bank waits for the nightly update.

## Writes

`reports/outbox.csv` and `reports/CHANGES.md`, only through `_tools/outbox.py`. Nothing else.

## Tests

The cases that test this job are in `tests/cases/` (search for `change-notice.md`).
