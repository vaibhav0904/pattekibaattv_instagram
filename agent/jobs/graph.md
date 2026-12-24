# Job: graph

Last updated: 24 Dec 2026 · off while the graph switch is off (founder) · 23 Dec 2026 · step 5: checked or unchecked by `_tools/graph_check.py` (cases R70, R77) · step 6: a repeated loss at one kind of shot proposes a skill rule; the columns and drop_beat none defined (batch 4) · no browser on the host: insights are read on the computer (founder, 22 Dec) · read at the first reading on or after day 7; drop_beat defined against each beat's usual loss

**Off while `data/READING_GUIDE.md` "The graph switch" says off (founder, 24 Dec 2026):** then do nothing, write nothing and send nothing.

**When:** at the first reading (Monday or Thursday) on or after day 7; graphs come only with the readings.
**What for:** Read the retention graph against the beat map.

Before anything, do the start of every run in `AGENTS.md`. What you may change by yourself, what needs a yes, and what you never do: `agent/CONTEXT.md`.

## Steps

1. Record the graph as points into `data/graphs/<film>.csv` (second, share still watching). This file comes from the insights reading on the computer (`agent/local/hand-reading.md`); this job, on the host, does steps 2 to 5.
2. Join with `reels/scripts/<film>/beats.csv`. For each beat: the share watching at its start and end, and the loss.
3. Fill `hold_hook` … `hold_end`, `drop_second`, `drop_beat` with `ledger.py set`. **`drop_beat` is the beat that lost the most above its usual loss** (the median loss of that beat over the last 28 checked readings), not the beat with the biggest raw loss: every reel loses most in the hook. Under 500 views at 7 days: `graph_weak` = yes. **The columns:** `hold_hook` … `hold_answer` are the share watching at each beat's end; idea and ending are judged together, and `hold_end` is the share at the last second. **If no beat lost 3 points or more above its usual** (the reading's error), `drop_beat` = `none`. `drop_second` is the steepest one-second fall inside `drop_beat` (inside the hook when it is `none`). The usual loss comes from the last 28 reels with a graph before this one.
4. Write the plain reading into the reel's verdict (`learning/verdicts/<film>.md`).
5. Run `python -I _tools/graph_check.py status --on <today>`. If it says "unchecked", mark the reading "unchecked" in the verdict: the columns are filled, but the reading adds no belief and moves none; the weekly review reports a pattern built on it as "unchecked, not added". If it says "checked", the reading counts.
6. **A repeated loss at one kind of shot:** if this reel's `drop_beat` is the same as at least two earlier reels in the same look, with the same kind of shot at that beat (the `shot` column of `beats.csv`), propose a rule for that look's skill (`visuals/styles/<look>/SKILL.md`), citing the three reels and their losses. Send it as a change notice marked waiting and open it as a pull request. The skill's "Last updated" line names the change once the founder agrees. (A pattern across looks, such as one kind of joke, is a playbook guess for the weekly review.)

## Writes

`data/graphs/`, the ledger, the verdict. Nothing else.

## Tests

The cases that test this job are in `tests/cases/` (search for `graph.md`).
