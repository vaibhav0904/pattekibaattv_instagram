# Job: daily

Last updated: 21 Dec 2026 · first version · owner: the founder

**When:** Every morning, after the 08:00 pull.
**What for:** Keep the topic list fresh and judge any news.

Before anything, do the start of every run in `AGENTS.md`. What you may change by yourself, what needs a yes, and what you never do: `agent/CONTEXT.md`.

## Steps

1. Check today's pull exists: `data/pulls/<today>/`. If there is a `data/pulls/FAILED-<today>.txt` or no folder, write that in today's notes for the nightly update, and use the newest pull. Never guess a number.
2. Run `python -I _tools/ledger.py fill --today <today>` and `python -I _tools/build_scoreboard.py --today <today>` (the host's cron normally does this; check it ran).
3. Read the outside sources in `topics/SOURCES.md`. Note which you read and which you could not reach.
4. **Evergreen:** add new candidate topics that pass every filter in `topics/RULES.md`; score each line with its evidence; re-rank `topics/BANK.md`. A topic that fails a filter is listed under "Not in the bank" with the filter named. A topic unpicked for 8 weeks is re-scored with fresh evidence or dropped.
5. **Trending:** put each news item through the four questions in `topics/TRENDING.md`, with the sources behind each answer. A candidate older than 7 days expires.
6. **If a candidate passes all four:** check the weekly cap (two bumps, Monday to Sunday). Under the cap: ask the founder for a yes, naming the slot and the reel it **would** bump if he said yes now (`week/SWAP.md` rule 5). **When the yes arrives, choose again from the time of the yes**, since slots may have passed; if that changes the slot, say so. Slot changes go on the week page and the bumped reel on `week/SHELF.md`; the making job adds the trending reel's ledger row once it is made with its four text files. At the cap: record "passed, refused: weekly cap".
7. **An outside finding about what works** (a report, a study, another page's numbers) is added to `learning/PLAYBOOK.md` as a new **guess**, with its source, and with our own reels for or against it if any. Where our reels already disagree, say so in the belief; inside wins (`topics/RULES.md`). Send a change notice.
8. Keep a short list of what you did and what failed; the nightly job reads it from the day's change notices, `reports/CHANGES.md` and the pull folder.

## Writes

`topics/BANK.md`, `topics/TRENDING.md`, new guesses in `learning/PLAYBOOK.md`, the week page and `week/SHELF.md` (only by the swap rule), the ledger only through `_tools/ledger.py`, change notices. Nothing else.

## Tests

The cases that test this job are in `tests/cases/` (search for `daily.md`).
