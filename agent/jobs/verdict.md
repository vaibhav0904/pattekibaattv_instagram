# Job: verdict

Last updated: 21 Dec 2026 · first version · owner: the founder

**When:** At the first pull 7 days after a reel; again at 28 days.
**What for:** Say whether the reel beat the usual reel, why, and what it teaches.

Before anything, do the start of every run in `AGENTS.md`. What you may change by yourself, what needs a yes, and what you never do: `agent/CONTEXT.md`.

## Steps

**At 7 days**, write `learning/verdicts/<film>.md`. **Follows come only from a reading taken 7 days or more after posting** (`reading_on` in the ledger; readings are Monday and Thursday). If none exists yet, write the views half now, mark the follows half "pending until the reading of <date>", and finish it, with any belief move that rests on follows, at that reading:
1. The numbers: views, skip, watch time, shares, saves, follows, against the usual reel and the usual follow rate.
2. `verdict` = views above/usual/below (above: 1.5 times usual or more; below: under 0.67 times) / follows per 1,000 the same way.
3. The graph reading (from `graph.md`).
4. The forecast against the result. If it was badly wrong (off by 3 follows or more, or by half), name the belief that misled it.
5. For each belief the reel bears on, add it to that belief's reels for or against in `learning/PLAYBOOK.md`, and set `beliefs` in the ledger. Then apply the status rules **exactly as written**. A reel under 500 views is listed but does not count. A status move sends a change notice.
6. A line for the founder's note, left empty.
7. If it is a Manoj or Sonu reel, add it to `viewer/TEST_GROUPS.md`. No group verdict before three reels.

**At 28 days:** add the 28-day views. The verdict changes only if views at least doubled since day 7; then say so and send a change notice.

## Writes

`learning/verdicts/`, `learning/PLAYBOOK.md`, the ledger, `viewer/TEST_GROUPS.md`, change notices. Nothing else.

## Tests

The cases that test this job are in `tests/cases/` (search for `verdict.md`).
