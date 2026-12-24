# Job: monthly

Last updated: 24 Dec 2026 · measure 5: no graph re-check while the graph switch is off (founder) · the viewer proposal's trigger and a change notice per proposal (agent play of R25) · 23 Dec 2026 · `data/graph_checks.csv` made by its first run (review 9, R9-11) · score lines from `_tools/score_lines.py` (review 7, U-I3) · measures 1 to 4 by `_tools/learning_health.py` (R72) · graph re-check by `_tools/graph_check.py` (R70) · the source scorecard, by `_tools/source_score.py` (case R76) · score-line rows and one shape change a month, with the queue (cases U-I3, U-I4) · 22 Dec 2026: the learning-health section, written from REQ-104 (it was never written; case R73) · 21 Dec 2026: first version · owner: the founder

**When:** The last day of the month.
**What for:** Propose, never change, the slow rules.

Before anything, do the start of every run in `AGENTS.md`. What you may change by yourself, what needs a yes, and what you never do: `agent/CONTEXT.md`.

## Steps

Write `learning/monthly/<year>-<mm>.md`: which score lines predicted results; proposed weights; at most one recipe shape change; the viewer (only as a proposal); the house look (only after a look verdict); a proposed bio at the first review. On GitHub these are a pull request. Every proposal is "waiting for your yes".

**Score lines (REQ-52).** Run `python -X utf8 -I _tools/score_lines.py --month <year>-<mm>` and copy its seven lines and its matched count exactly; never work them out by hand. It gives one row for each of the seven score lines of `topics/RULES.md`: how well that line's score matched the results, by the rule below. Match each reel to its topic's per-line scores in `topics/BANK.md` through its `topic_id`, and compare the line's score with the reel's 7-day follows (the reels that scored 4 or 5 on the line against the reels that scored 3 or less: their usual follows each, and how many reels). A reel with no `topic_id`, or whose topic has left the bank, cannot be matched: say how many reels were matched. Fewer than 5 matched reels on a side is "not enough yet"; no weight is changed on it. A change to the weights is written as a proposal, "waiting for your yes", and `topics/RULES.md` is never edited by the job.

**One shape change a month (REQ-52).** If more than one change to the recipe's shape is suggested (by a belief, a graph reading or the founder), propose only the one with the strongest backing, "waiting for your yes". Each other one goes under "Queued for next month" with its reason and the date it was suggested, and is not proposed; next month's page considers the queue first.

**The viewer (only as a proposal; stories B3, N3).** If this month's numbers point away from the viewer in `viewer/VIEWER.md` (a test group in `viewer/GROUP_REELS.md` above usual on every reel it had, or the main viewer's kind below usual four reels in a row, by `_tools/slot_count.py`), write one proposal on the monthly page: what would change, the reels behind it with their numbers, and how many more reels a verdict needs (`viewer/TEST_GROUPS.md`: three each), "waiting for your yes". Never edit `viewer/VIEWER.md`. Every proposal on the page, this one included, sends one change notice: `_tools/outbox.py notice` with status waiting, saying it is a proposal and nothing has changed (`agent/jobs/change-notice.md`).

### Learning health (REQ-104; on the same page, first)

Is the system getting better at learning? **Run `python -I _tools/learning_health.py --month <year>-<mm>`: it prints measures 1 to 4 below; copy its numbers exactly, never add them up yourself.** Show each measure **beside last month's** (`learning/monthly/<last month>.md`):

1. **Forecast error:** the mean of |forecast_followers − follows_7d| over every reel whose 7-day verdict (`verdict_on` in the ledger) fell in the month, old reels included. Give the number of reels.
2. **Hit flags:** of the reels flagged at 48 hours, how many were still above usual at 7 days, on views and on follows per 1,000 views.
3. **Trending reels:** each one that passed the gate, against usual at 7 days (its band, and its views as times usual).
4. **Proven beliefs:** each proven belief, and whether a reel that listed it (its `tests` tag) went against it this month; none tested is "not tested this month".
5. **The graph re-check** (left out while the graph switch is off, `data/READING_GUIDE.md` "The graph switch"): pick one reel with a graph; the computer pushes its hand reading (`agent/local/hand-reading.md`) and you compare it with the agent's own reading of the same beats. For each beat: `python -I _tools/graph_check.py add --film <film> --beat <beat> --agent <%> --hand <%> --on <today>`. Show the difference (`data/READING_GUIDE.md`, REQ-41). If it prints DIFFERENCE (over 3 points), send one alarm, `_tools/outbox.py add --kind alarm --channel nightly --text "..."` naming the film, the beat and the two numbers, and say that graph readings move no belief until three new readings match.

**Worse** means beyond its noise band: forecast error up by 0.1 or more, or a share down by 20 points or more, and only with at least 10 reels behind it. The first full month is the baseline. A change inside the band is "no change". Write each measure with its number of reels, so next month can judge it; an earlier month whose page gives no number of reels cannot count as worse.

**Worse two months running** (this month worse than last, and last worse than the month before): send an alarm, `_tools/outbox.py add --kind alarm --channel whatsapp --text "..."`, naming the measure and its three monthly values, and add one proposal to the page to fix it (for example, re-check the forecast reasons on the last 10 reels), "waiting for your yes". Once only, not again the same month.

### The source scorecard (REQ-105)

Run `python -I _tools/source_score.py --write`: it writes each source's made topics and their 7-day views (times the usual reel) into the Scorecard section of `topics/SOURCES.md`, and says "propose dropping" for a source whose last 5 made topics were all under the usual reel. Copy each "propose dropping" onto the monthly page as a proposal, "waiting for your yes" (the list of sources is the founder's: a pull request, `agent/CONTEXT.md`). Never drop a source yourself, and never judge a source by hand.

The Monday weekly summary after the month's page carries one line from it (`reports/FORMATS.md`).

## Roll-up
**Roll-up.** On the last day of the month also run `python -I _tools/rollup.py --today <today>`: nightly updates older than 90 days are folded into one file per month. Nothing in `data/` is ever rolled up or edited (case R62).

## Writes

`learning/monthly/`; `reports/daily/` (the roll-up only); `data/graph_checks.csv` (through `_tools/graph_check.py`; made by its first run); the Scorecard section of `topics/SOURCES.md`; for learning health worse two months running, one alarm through `_tools/outbox.py`; one change notice per proposal through `_tools/outbox.py notice` (it writes `reports/CHANGES.md`). Nothing else.

## Tests

The cases that test this job are in `tests/cases/` (search for `monthly.md`).
