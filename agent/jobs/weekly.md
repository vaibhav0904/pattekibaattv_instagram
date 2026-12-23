# Job: weekly

Last updated: 23 Dec 2026 · step 7: the send line gives `--now` (ag1) · step 2 and Writes: the test groups' rows go to `viewer/GROUP_REELS.md`, never `TEST_GROUPS.md` (review 9, R9-03) · step 5: ISO week names and the row form of `week/CONTEXT.md`; old booked reels stay in their slots (review 7) · step 4: only checked graph readings add a belief (R77); the WAITS line (R82) · slots and followers gained by _tools/slot_count.py, never by hand (host rehearsal) · step 4: 'more than usual' is 3 points (batch 4) · step 3: a picked look is queued with its start date (batch 4) · step 2: test-group evidence lines (case runs, batch 2) · messages go through the one outbox, `_tools/outbox.py` · step 5: the review rewrites the current week's page too (round 3 review)

**When:** Monday, after the daily job.
**What for:** Review the week, move slots by the fixed rules, propose one test, and send the summary.

Before anything, do the start of every run in `AGENTS.md`. What you may change by yourself, what needs a yes, and what you never do: `agent/CONTEXT.md`.

## Steps

1. Followers per reel by kind, viewer, look, opening, joke style; and the beat table (the usual loss in each beat, by kind and opening).
2. **Slots** by `week/PLAN.md`: three wins add a slot, four misses in a row remove one. **Never count by hand:** run `python -I _tools/slot_count.py --today <today>` (with `--since <group>=<date>` for each group whose slot moved, from the last weekly page) and use its counted reels and its move exactly; show its lines. **If it prints WAITS** (the group giving a slot has only one), the split does not change: add one row on the `ping` channel (`_tools/outbox.py add --kind update --channel ping --text ...`, `reports/PLAIN.md`) asking for the founder's yes at the desk, and send no slot-move notice. The summary's followers gained is its first line. Each move sends a change notice. Every Manoj or Sonu reel counted is added as one row, with its 7-day views and win or miss, under its group in `viewer/GROUP_REELS.md`, a data page; a group verdict goes in its second table only after the group's third reel. Never write `viewer/TEST_GROUPS.md`: who the groups are is a rule page, the founder's, and a change to it goes to him as a pull request.
3. **Tests** by `learning/BUDGET.md`: report the running tests; propose the next one only if a place is free (one topic test, one look pair). **A look the founder picked** (`visuals/IDEAS.md`) is queued as the next look pair, never started beside a running one; the review says when it can start: once the running look test's third pair is posted (`learning/BUDGET.md`), citing that pair.
4. **A beat losing more than usual in three reels** (3 points or more above its usual loss, the reel's `drop_beat`: `jobs/graph.md` step 3) becomes a new guess in the playbook, **but only from reels whose graph reading was checked when it was read** (`python -I _tools/graph_check.py status --on <the reading's date>`). If any of the three was unchecked, add no belief and write "<pattern>: unchecked, not added" in the weekly page and the summary, naming the three reels. A rule for a look's skill, for one kind of shot, is the graph job's (step 6); the review only reports it.
5. Write `learning/weekly/<year>-W<nn>.md`, and (first saving the founder's slots with `week_keep.py list`, last checking them with `week_keep.py check`: `week/CONTEXT.md`) rewrite the current week's page `week/weeks/<year>-W<nn>.md` (the review runs Monday 09:00, so this week's slots follow the split it just set) and next week's page. Name each by its Monday's ISO week and keep the row form of `week/CONTEXT.md`, a film in every slot; a slot an old booked reel holds keeps it unless the swap rule replaces it, noted "replaces old booked <film>" (`week/SWAP.md`). Then run `python3 -X utf8 -I _tools/week_page.py check`.
6. Run `python -I _tools/check_folder.py` and report what failed.
7. Save the weekly summary (`reports/FORMATS.md`) in `reports/weekly/`, **adding under part 6 the learning-health line if a monthly page for the month just ended exists and no summary has carried it yet** (the forecast error beside last month's, how many hit flags were still above, any measure worse; read it from `learning/monthly/<year>-<mm>.md`), then send it: `_tools/outbox.py --now "<now>" add --kind summary --channel whatsapp --text "<the summary>"` (`--now` is the job's own time). Each slot move's change notice goes through `_tools/outbox.py notice`.

## Writes

`learning/weekly/`, `week/weeks/`, the test groups' reel rows and verdicts in `viewer/GROUP_REELS.md` (step 2; never the rule page of who the groups are), `learning/PLAYBOOK.md` (new guesses only, step 4), `reports/weekly/`, change notices; a skill rule only as a pull request. Nothing else.

## Tests

The cases that test this job are in `tests/cases/` (search for `weekly.md`).
