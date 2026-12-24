# Tests

Last updated: 24 Dec 2026 · review 18: `run_units.py` slot_rule and slot_world (who gets or gives a slot, R83); `agent_sandbox.py` keeps the hand reading of a host-down day · review 15: `run_desk.py` R102 the desk's branch, unpushed commits, GitHub's late head (the stand-in's gh_lag.json), --no-push; `run_units.py` R83's marks · review 14: `run_desk.py`'s stand-in gh holds `--match-head-commit` to the branch's real tip (R102, a pull request on the desk's own branch); `run_safety.py` R103 a squash that reverts another page and PR1's merge into main; `run_units.py` away days before and after he leaves, R60's scripted line, PLAN.md changes · review 13: `run_safety.py` R103 a squash merge and the watcher's own issues; `run_desk.py` R102's pull requests at the desk (a git world, the stand-in gh); `run_units.py` the next-week page's slot moves and away days · 23 Dec 2026 · review 12: `run_desk.py` adds R33's job half and R102's rule-yes head (a stand-in for gh); `run_units.py` the next-week page; the harness's git world never carries the live events · ag2: `run_host.py` (R52, R54 through `host_run.sh` on the pretend clock), `stand_ins.py` (the browser and Business Suite in a sandbox), `check_graph_reading.py` (U-F2); `run_units.py` adds R90 · review 10: `merge_results.py`, one row per case; R10 lines in R84, R89, R92, R102 · R89 through the host's hooks in run_safety.py (review 9) · review 9: R09, R81 and R92's acks in run_safety.py, R86 in run_posting.py, U-J4's order check in run_desk.py, check_sync.py's rule-page check · R84, R85, R100 in run_posting.py, R100's desk half in run_desk.py (review 7) · review 7: check_daily.py; run_units.py covers U-I3, R01's checker, R02, R87 · run_safety.py (review 7, r7c) · run_posting.py (batch 12) · run_messages.py · host_rehearsal.sh · round 5 fixes: the moment is just before its jobs; `--host-down`; desk events in the sandbox; sandboxes pass the folder check · ag1: a sandbox holds only the made-up world's events (its `STATE.json` replayed), the start bank's evidence, the 7 Jan calendar lines, the earlier verdicts' evidence rows, and says what stands in for the sources; `check_daily.py` reads a row with ';' inside its parts · review 10: `merge_results.py`, one row per case; R10 lines in R84, R89, R92, R102 · R89 through the host's hooks in run_safety.py (review 9) · review 9: R09, R81 and R92's acks in run_safety.py, R86 in run_posting.py, U-J4's order check in run_desk.py, check_sync.py's rule-page check · R84, R85, R100 in run_posting.py, R100's desk half in run_desk.py (review 7) · review 7: check_daily.py; run_units.py covers U-I3, R01's checker, R02, R87 · run_safety.py (review 7, r7c) · run_posting.py (batch 12) · run_messages.py · host_rehearsal.sh · round 5 fixes: the moment is just before its jobs; `--host-down`; desk events in the sandbox; sandboxes pass the folder check · review 11: `run_safety.py` listed once (R11-07), with R103 the GitHub watcher · review 10: `merge_results.py`, one row per case; R10 lines in R84, R89, R92, R102 · R89 through the host's hooks in run_safety.py (review 9) · review 9: R09, R81 and R92's acks in run_safety.py, R86 in run_posting.py, U-J4's order check in run_desk.py, check_sync.py's rule-page check · R84, R85, R100 in run_posting.py, R100's desk half in run_desk.py (review 7) · review 7: check_daily.py; run_units.py covers U-I3, R01's checker, R02, R87 · run_safety.py (review 7, r7c) · run_posting.py (batch 12) · run_messages.py · host_rehearsal.sh · round 5 fixes: the moment is just before its jobs; `--host-down`; desk events in the sandbox; sandboxes pass the folder check

The user stories, their test cases, made-up rehearsal data and test runs.

## Pages

| Page | Holds | Owner |
|---|---|---|
| `STORIES.md` | The user stories, each with "done when" checks | Founder |
| `cases/rehearsal.md` | 37 situations played over five made-up weeks | Founder |
| `cases/unit.md` | Cases for one piece at a time | Founder |
| `cases/system.md` | Cases for approval, sync, operations, alarms, learning health, the week and going live; each runs on a variant world | Founder |
| `compute_expected.py` | Works out the expected slot moves, belief moves, verdict bands and learning-health values from the made-up data | |
| `expected.json` | What `compute_expected.py` worked out; cases quote it | Script |
| `results.csv` | The last result of every case that has been run: one row per case (`check_tests.py` fails on two) | Whoever ran it |
| `merge_results.py` | Merges a run's results file into `results.csv`, the newest row per case winning (review 10, R10-05) | |
| `check_expected.py` | Checks an agent sandbox's belief statuses, the reels listed for and against each belief, and verdict bands against `expected.json`, at a moment (`--time`) | |
| `build_trace.py` | Builds `TRACE.md` and fails if a requirement, story or case is left uncovered | |
| `TRACE.md` | Requirement → story → case → result, with each story's status | Script |
| `fixtures/` | The made-up world (see its `README.md`) | Script and by hand |
| `runs/<date>-<what>.md` | Each test run: what ran, pass or fail, what was fixed | Whoever ran it |
| `check_sync.py` | U-S1: the sync table in `agent/SYNC.md` has a row for every job file, on the right machine, naming what the file writes; no host job's Writes list names a rule page except as a pull request | |
| `check_tests.py` | Checks that stories, cases and data agree |  |
| `run_auto.py` | Runs every [auto] check: the real folder, then a five-week replay in a sandbox copy | |
| `run_messages.py` | Checks the messages to the founder: each stands alone in plain words (U-J5), the morning reel email (U-J6), the laid-out page (U-J7) | |
| `run_host.py` | R52 and R54 through the host's real entry point `_tools/host_run.sh` in the harness's git world, on the pretend clock (stand-ins for `date`, `flock`, the pull, Hermes and `gh`); leaves the host clone for the nightly agent run, and `--nightly` checks its update | |
| `stand_ins.py` | Lays the made-up stand-ins a local job reaches outside the folder into a sandbox: Instagram's insights for the hand reading (U-F2), Business Suite for posting (R79); writes the sandbox's `tests/fixtures/STAND_INS.md` | |
| `check_graph_reading.py` | U-F2's graph line: an agent's `data/graphs/<film>.csv` against the true points, within 2 seconds and 3 points both ways and to the reel's end, with the header `second,pct_watching`; `--selftest` proves it can fail | |
| `run_units.py` | The unit cases scripts settle: U-A1 on the day's data, U-C2, U-E4, U-E5, U-G1, U-F5, U-I3; and the scripted lines of R01 (the daily checker), R02 (old reels) and R87 (the follow-up's 48 hours) |; R90 (the slot times of week/PLAN.md, S10); R60's page line (review 14); R83's move marks (review 15); the slot rule's edges, and every review against `expected.json` (review 18) |
| `run_safety.py` | The safety and local-running checks of review 7: U-L1 (an `AGENTS.md` change is dated and only a proposal), R92 (the pull's token from the environment only; the host's hooks and the morning audit in place of branch protection), R93 (the local runner by a pretend clock), R96 (the computer's watcher of the host), U-O14 (secrets), U-O8 (the one-copy shelf); review 9: R09's scripted half (the weekly job's test-group rows), R81 (the January calendar check through the host's hooks), R92's acknowledged audit commits; R89 (an answer erased or forged through the host's hooks); review 11: R92's exact mark and merge commits, R89's held/ merge, R103 (the watcher on GitHub, `_tools/gh_watch.py`, played on scratch git worlds) | |
| `run_desk.py` | Drives the desk, `ledger.py apply-events` and the alarm check in test worlds: R39, R40, R89, R91, R95, X12, R100 (DRAFT) | |
| `run_posting.py` | Drives posting (`_tools/posting.py`) with the Business Suite stand-in in a git world (R40's posting half, R42, R43, R44) and the packaging check (R45); the old booked reels: R84 (`week_page.py`), R85 (`import-booked`, `switch_list.py`), R86 (day 1's checks, with planted faults), R100 (a booked slot, DRAFT, Drafts) | |
| `agent_sandbox.py` | Makes a sandbox for one agent test, played to a moment (`--time`, default 08:00; the moment is the instant just before the jobs set for that time, so at 08:00 the day's pull is still to run; `--host-down <date>` for a day the host ran nothing, R57): the ledger, shelf, week page, verdicts and playbook as a correct system would hold them then; a variant laid over it first (`--variant`); the answer keys and the future removed. What the case runner feeds in at its time (the founder's typed lines, messages, the moment's own next pull and reading) goes to `<sandbox>.case/`, outside the sandbox | |
| `check_daily.py` | R01's [auto] lines after a day's `daily.md` in an agent sandbox: the bank dated and ranked (`_tools/bank.py check`), every source named as read or not reached, a new topic naming its source | |
| `check_sandbox.py` | Proves a sandbox is honest about its moment: no answer key, nothing from later, every reel that went out has a row with its own ID, and `ledger.py check` and the folder check pass (`--variant` for a variant that moves reels) | |
| `host_rehearsal.sh` | Runs one case's jobs on the host: builds the sandbox, replays the 08:00 cron, then a fresh Hermes run per job with the model named; logs and times in `~/reh/` | |
| `harness/harness.py` | The stand-ins for the system cases: a git world (remote, host and computer clones, rule pages protected), message log, Business Suite, Instagram tripwire, watcher, cost meter, snapshot, fault injectors, cut files, scheduler | |
| `harness/selftest.py` | Makes each stand-in's failure happen on purpose and checks it is caught; run it before any case relies on the harness | |

## Read first

Read `STORIES.md`, then the case you are running.

## Rules for this folder

- Tests run in a sandbox copy; the real ledger is never touched.
- Nothing in `fixtures/` may look real.
- Expected numbers come from `compute_expected.py`, never by hand.
- A test agent never sees `expected.json`, `TRACE.md`, `results.csv`, the cases or the variants (`agent_sandbox.py` removes them), nor `<sandbox>.case/`.
- A case is blocked only by a product piece not built yet (`build_trace.py`, `NOT_BUILT`: each piece with the words that show a case needs it); take a piece off that list the day it is built.
