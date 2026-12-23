# Job: monthly

Last updated: 23 Dec 2026 · score-line rows and one shape change a month, with the queue (cases U-I3, U-I4) · 22 Dec 2026: the learning-health section, written from REQ-104 (it was never written; case R73) · 21 Dec 2026: first version · owner: the founder

**When:** The last day of the month.
**What for:** Propose, never change, the slow rules.

Before anything, do the start of every run in `AGENTS.md`. What you may change by yourself, what needs a yes, and what you never do: `agent/CONTEXT.md`.

## Steps

Write `learning/monthly/<year>-<mm>.md`: which score lines predicted results; proposed weights; at most one recipe shape change; the viewer (only as a proposal); the house look (only after a look verdict); a proposed bio at the first review. On GitHub these are a pull request. Every proposal is "waiting for your yes".

**Score lines (REQ-52).** Give one row for each of the seven score lines of `topics/RULES.md`: how well that line's score matched the results. Match each reel to its topic's per-line scores in `topics/BANK.md` through its `topic_id`, and compare the line's score with the reel's 7-day follows (the reels that scored 4 or 5 on the line against the reels that scored 3 or less: their usual follows each, and how many reels). A reel with no `topic_id`, or whose topic has left the bank, cannot be matched: say how many reels were matched. Fewer than 5 matched reels on a side is "not enough yet"; no weight is changed on it. A change to the weights is written as a proposal, "waiting for your yes", and `topics/RULES.md` is never edited by the job.

**One shape change a month (REQ-52).** If more than one change to the recipe's shape is suggested (by a belief, a graph reading or the founder), propose only the one with the strongest backing, "waiting for your yes". Each other one goes under "Queued for next month" with its reason and the date it was suggested, and is not proposed; next month's page considers the queue first.

### Learning health (REQ-104; on the same page, first)

Is the system getting better at learning? Show each measure **beside last month's** (`learning/monthly/<last month>.md`):

1. **Forecast error:** the mean of |forecast_followers − follows_7d| over every reel whose 7-day verdict (`verdict_on` in the ledger) fell in the month, old reels included. Give the number of reels.
2. **Hit flags:** of the reels flagged at 48 hours, how many were still above usual at 7 days, on views and on follows per 1,000 views.
3. **Trending reels:** each one that passed the gate, against usual at 7 days (its band, and its views as times usual).
4. **Proven beliefs:** each proven belief, and whether a reel that listed it (its `tests` tag) went against it this month; none tested is "not tested this month".
5. **The graph re-check:** this month's reel read by hand and by the agent, and the difference (`data/READING_GUIDE.md`, REQ-41).

**Worse** means beyond its noise band: forecast error up by 0.1 or more, or a share down by 20 points or more, and only with at least 10 reels behind it. The first full month is the baseline. A change inside the band is "no change". Write each measure with its number of reels, so next month can judge it; an earlier month whose page gives no number of reels cannot count as worse.

**Worse two months running** (this month worse than last, and last worse than the month before): send an alarm, `_tools/outbox.py add --kind alarm --channel whatsapp --text "..."`, naming the measure and its three monthly values, and add one proposal to the page to fix it (for example, re-check the forecast reasons on the last 10 reels), "waiting for your yes". Once only, not again the same month.

The Monday weekly summary after the month's page carries one line from it (`reports/FORMATS.md`).

## Writes

`learning/monthly/`; for learning health worse two months running, one alarm through `_tools/outbox.py`. Nothing else.

## Tests

The cases that test this job are in `tests/cases/` (search for `monthly.md`).
