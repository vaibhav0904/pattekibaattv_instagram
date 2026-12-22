# Run: cases batch 9

Last updated: 22 Dec 2026 · first version

**What ran:** the morning run's failures by script (R61, R66, R67, R69), 4 fresh agents (Sonnet), and three cases already covered by `tests/run_desk.py` recorded for the first time.

## Results

| Case | Result | Why |
|---|---|---|
| R61 | pass | a damaged ledger stops every job, naming its three problems; the pull is saved; one alarm with the last good commit; the daily job wrote nothing |
| R66 | pass | the token warning 10 days before; on the day, "token expired" and how to renew |
| R67 | pass | the API-version warning 90 days before; a renamed "views" column fails the pull |
| R69 | pass | an all-zero pull fills nothing |
| R73 | pass (re-run) | forecast error worse two months running: one alarm and one proposal |
| R72 | partly | the monthly page matches every computed value; the weekly summary line not run yet |
| R39, R91, R95 | pass | by `tests/run_desk.py` |
| R40, R89 | partly | by `tests/run_desk.py`; their posting or ping parts not run |

## Gaps found and fixed

- **A damaged ledger** (R61): the scripts crashed, and the alarm check raised false alarms ("a post not scheduled by this system"). Now `ledger.py` checks the file's shape first; every job that reads it stops with "ledger damaged, nothing written"; the alarm check sends that one alarm with the last good commit and holds the others. Rule in `agent/SYNC.md`.
- **An all-zero pull** (R69) was filled into two reels' 48-hour numbers, while the alarm said nothing was filled. `ledger.py fill` now skips a failed pull, one with no "views" column, and one with every reel at 0.
- **Pull failures named** (R66, R67): an expired token (Instagram error 190) and a renamed column each write a plain reason; the alarm no longer says "check the token" when the token is not the cause.
- **New warnings:** the token 10 days before it runs out (it was 9), and the API version 90 days before Meta retires it. `agent/HOSTING.md` lists the two dates the host must hold.
- **The monthly learning-health page had never been written** (REQ-104 said "to write"). It is now in `agent/jobs/monthly.md`, with its noise bands, the two-months rule, the alarm and the proposal; the weekly summary carries one line from it.
- **Test data:** the made-up November and December pages now give their number of reels.

## The founder's answers in this batch

Yes to Phase C and Phase D; email when WhatsApp cannot message first; any trend may be the hook if the idea lands on his money; no second copy of finished reels. All in `decisions/LOG.md`.

## Open

- R72's weekly summary line, R40's posting half, R89's ping half.
