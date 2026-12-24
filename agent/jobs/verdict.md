# Job: verdict

Last updated: 24 Dec 2026 · step 3: no graph line while the graph switch is off (founder) · step 2: the verdict's one form (review 19) · 23 Dec 2026 · step 7: group rows in `viewer/GROUP_REELS.md` (review 9) · step 6b: the evidence goes to `viewer/EVIDENCE.md`, a data page, since `viewer/VIEWER.md` is a rule page the host's hooks hold back (review 8, R8-04) · step 8: a look test is judged by `_tools/look_test.py` (case R74) · the reels come only from _tools/due.py (first live run judged an unposted test reel) · steps 6 and 6b: his note, and evidence under the viewer's profile lines (batch 7) · step 5: a listed-only reel is still written under its belief; step 4: 'badly wrong' at small forecasts (batch 4) · step 8: a finished test sends a notice and a proposal (case runs, batch 3) · a verdict after a failed pull is marked late (case runs, batch 2) · only beliefs the reel tests may move; a follows belief waits for the follows half (independent review, 22 Dec)

**When:** At the first pull 7 days after a reel; again at 28 days.
**What for:** Say whether the reel beat the usual reel, why, and what it teaches.

Before anything, do the start of every run in `AGENTS.md`. What you may change by yourself, what needs a yes, and what you never do: `agent/CONTEXT.md`.

## Steps

**Which reels: only those `python -I _tools/due.py --today <today>` lists under "verdict" (7 days) and "28-day check".** Never pick reels yourself, and never a film without a ledger row (a test reel is never judged). If it lists none, change nothing and add no outbox row. Write no outbox row about the job starting or finishing; only what the steps below send.

**A late verdict.** If the pull a verdict was due on failed (`data/pulls/FAILED-<date>.txt`), or the host was down that day (no pull folder, no update; `due.py` then shows "(late: a pull was missed)" beside the film), do it at the next pull, write "late: due <date>, the pull failed" (or "the host was down") at the top of the verdict, and add the same as a nightly row (`_tools/outbox.py add --kind update --channel nightly`).

**At 7 days**, write `learning/verdicts/<film>.md`. **Follows come only from a reading taken 7 days or more after posting** (`reading_on` in the ledger; readings are Monday and Thursday). If none exists yet, write the views half now, mark the follows half "pending until the reading of <date>", and finish it, with any belief move that rests on follows, at that reading:
1. The numbers: views, skip, watch time, shares, saves, follows, against the usual reel and the usual follow rate.
2. Set the ledger's `verdict` in one form only, `<views>/<follows>`, for example `above/usual` or `below/pending` (`_tools/ledger.py set` refuses a sentence; the numbers go in the verdict page). `verdict` = views above/usual/below (above: 1.5 times usual or more; below: under 0.67 times) / follows per 1,000 the same way.
3. The graph reading (from `graph.md`). **While the graph switch is off** (`data/READING_GUIDE.md` "The graph switch"), leave this line out and keep the other numbers.
4. The forecast against the result. If it was badly wrong (off by 3 follows or more, or by half of the forecast or more when the forecast is 4 or more; below that a one- or two-follow gap is noise), name the belief that misled it.
5. For each belief in the reel's `tests_beliefs` (and only those), decide for or against by that belief's own test in `learning/PLAYBOOK.md`, add the reel under it in `PLAYBOOK.md` (a reel that is listed but does not count, such as one under 500 views for a follows belief, is still added, marked "under 500 views: does not count"), and set `beliefs` in the ledger. Then apply the status rules **exactly as written**. A belief about follows moves only when the follows half is in (above). Under 500 views at day 7: it counts as against a belief judged on views, and is listed but does not count for any other belief (`learning/STATUS_RULES.md`). A status move sends a change notice.
6. A line for the founder's note: his `NOTE` from the desk if he has given one (the ledger's `founder_note`, from `founder_note` events), quoted; otherwise left empty for him. A note he gives later is added to the verdict when it arrives.
6b. **The viewer's profile:** a reel whose verdict is above or below usual on views or on follows bears on its `profile_line`. Add one row to `viewer/EVIDENCE.md` (the line word for word, the film, its views and follows bands, for or against, and the date), by that page's rules. Never change `viewer/VIEWER.md`: it is a rule page, and the wording of a line is the founder's (`viewer/CONTEXT.md`). A usual verdict adds nothing. A reel under 500 views counts by its views band only, never by its follows (the founder's 500-view rule, `learning/STATUS_RULES.md`).
7. If it is a Manoj or Sonu reel, say so in the verdict; the weekly review counts them in `viewer/GROUP_REELS.md`. No group verdict before three reels; a change to who a group is (`viewer/TEST_GROUPS.md`, a rule page) goes as a pull request.

8. **If this verdict completes a test** (the last pair of a look test, or the last reel of a topic test, `learning/BUDGET.md`): judge it by the minimum difference there: for a look test run `python -I _tools/look_test.py --look <look>` and use its result as printed (never add up follows or count pairs by hand); write the result in the verdict, and if there is a winner send a change notice marked waiting and open the proposal as a pull request (a house-look or rule change, `agent/CONTEXT.md`); the founder decides at the desk. "No clear difference" also gets a change notice. **A finished look test always ends with a proposed outcome for the challenger** (`visuals/TESTS.md` step 7): house if it won; otherwise rotation (it won for one kind of reel) or retired, sent as a change notice marked waiting. The house look stays until the founder's yes. The weekly review reports it again.

**At 28 days:** add the 28-day views. The verdict changes only if views at least doubled since day 7; then say so and send a change notice.

## Writes

`learning/verdicts/`, `learning/PLAYBOOK.md`, `viewer/EVIDENCE.md` (step 6b), the ledger, change notices. Nothing else.

## Tests

The cases that test this job are in `tests/cases/` (search for `verdict.md`).
