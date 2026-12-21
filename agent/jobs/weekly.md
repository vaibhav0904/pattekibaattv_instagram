# Job: weekly

Last updated: 21 Dec 2026 · first version · owner: the founder

**When:** Monday, after the daily job.
**What for:** Review the week, move slots by the fixed rules, propose one test, and send the summary.

Before anything, do the start of every run in `AGENTS.md`. What you may change by yourself, what needs a yes, and what you never do: `agent/CONTEXT.md`.

## Steps

1. Followers per reel by kind, viewer, look, opening, joke style; and the beat table (the usual loss in each beat, by kind and opening).
2. **Slots** by `week/PLAN.md`: three wins add a slot, four misses in a row remove one; show the reels counted. Each move sends a change notice.
3. **Tests** by `learning/BUDGET.md`: report the running tests; propose the next one only if a place is free (one topic test, one look pair).
4. **A beat losing more than usual in three reels** becomes a new guess in the playbook (and, for a kind of shot, a rule proposed for that look's skill).
5. Write `learning/weekly/<year>-W<nn>.md` and next week's page `week/weeks/<year>-W<nn>.md`.
6. Run `python -I _tools/check_folder.py` and report what failed.
7. Send the weekly summary (`reports/FORMATS.md`) and save it in `reports/weekly/`.

## Writes

`learning/weekly/`, `week/weeks/`, `reports/weekly/`, change notices. Nothing else.

## Tests

The cases that test this job are in `tests/cases/` (search for `weekly.md`).
