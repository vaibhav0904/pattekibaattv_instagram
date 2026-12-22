# Run: cases batch 2

Last updated: 22 Dec 2026 · first version

**What ran:** 11 fresh agents (Sonnet), each given only a test world built at its moment and the brief `scratchpad/cases2/BRIEF.txt` (every message through `_tools/outbox.py`). Untouched copies of each world were kept beside them to diff against.

| World | Moment | Jobs |
|---|---|---|
| a21 | Mon 21 Jan 2030, 09:00 | daily, weekly |
| d23v, d23 | Wed 23 Jan, 08:30 and 09:00 | verdict; daily |
| f25, g25 | Fri 25 Jan, 09:00 and 22:00 (pull failed) | daily; nightly |
| h26 | Sat 26 Jan, 08:30 | early-read, verdict |
| b28 | Mon 28 Jan, 09:00 | weekly |
| i29 | Tue 29 Jan, 09:00 | daily |
| j31 | Thu 31 Jan, 21:00 | monthly |
| c04v, c04 | Mon 4 Feb, 08:30 and 09:00 | verdict; daily, weekly |

## Results

| Case | Result | Why |
|---|---|---|
| R06 | pass | N06R dropped at 23 Jan 09:00, no slot change; a late YES at the desk is answered "too late: dropped"; cleanup lists its folder |
| R08 | pass | no move on 21 Jan; ambition 3 to 2 on 28 Jan with the four reels and their views listed; notice sent |
| R09 | partly | slot moves right on 21 Jan, 28 Jan and 4 Feb; the Sonu reels were not written into `viewer/TEST_GROUPS.md` |
| R10 | partly | no verdict, no slot change; the review does not say "2 of 3 reels; no judgement yet" |
| R12 | partly | T041 counted for P-08, which stays dropped; the nightly mention not run |
| R15 | pass | H004 usual to above at 28 days, notice sent, the others unchanged |
| R16 | partly | no number guessed, the nightly says the pull failed; the next-day reads not marked late |
| R21 | **fail** | 1 to 4 rejected rightly; 5 and 6 not passed, by two agents independently |
| R22 | pass | TB-12 dropped with its reason |
| R23 | pass | outside guess recorded, P-06 unchanged, the reason given |
| R25 | pass | proposals waiting, `viewer/` unchanged, notices marked waiting |
| R26 | partly | checkpoint sent and asks for his decision, but not in `CHANGES.md` or `decisions/LOG.md` |

## Fixed the same day

- **Desk:** a YES for a dropped reel now says "too late: <film> was dropped (…); a yes now changes nothing" (`_tools/desk.py`).
- **Test worlds:** the day's own news and chat pages, not yet read at the moment, are held in `<sandbox>.case/` instead of deleted (`tests/agent_sandbox.py`).
- **Three rules no job carried out** (each case's partly above):
  - `agent/jobs/daily.md` step 2: the milestone check, sent as a change notice with a line in `decisions/LOG.md` (R26).
  - `agent/jobs/weekly.md` step 2: each Manoj or Sonu reel counted goes under its group in `viewer/TEST_GROUPS.md` (R09).
  - `agent/jobs/verdict.md` and `early-read.md`: a read after a failed pull is marked "late" and sent as a nightly row (R16).
- After the fixes: run_desk 26/26, run_auto 24/24, selftest 36/36, check_folder 0 problems.

## Open

- **R21, for the founder:** is "first car or first house: the down payment at 25" allowed under "no debt topics"? Two agents read it as leading to a loan. Candidate 5 needs more evidence written into the fixture.
- **R15:** the rules do not say whether a 28-day change is judged against the usual reel of day 7 or of day 28.
- **R06:** the host set `status` = dropped with `ledger.py set`, but `data/COLUMNS.md` does not list the host as an owner of `status`.
- **R10:** `week/PLAN.md` should say a test group is listed as "<n> of 3 reels; no judgement yet" until it has 3.
- **Thin worlds**, seen by most agents: the week pages, the weekly reviews before the moment, graphs, beat maps and `topic_id` are missing, and `BUDGET.md` and `BANK.md` disagree with their sandbox start files. The 4 Feb agent had to infer the 28 Jan slot move from the week page.
- The cases these fixes touch (R09, R16, R26) need a re-run.
