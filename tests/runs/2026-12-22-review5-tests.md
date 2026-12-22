# Review round 5: the test setup

Last updated: 22 Dec 2026 · independent reviewer, round 4 as a checklist; 4 MUSTs, all fixed the same day

## What the reviewer found

**Verdict: 4 MUSTs** (round 4 had 8). Six of round 4's eight MUSTs were fully fixed. The other two were partly fixed and come up again below.

| # | MUST | Fix |
|---|---|---|
| 1 | In a sandbox git world, the hooks refused every commit and push. The sandbox failed the folder check (start pages not listed, verdicts named by made-up film, warli had no RESULTS.md, `world.json` at the top), and the selftest always used `--no-verify` | The start pages are now listed in the sandbox's own rules pages. The folder check accepts the made-up world's film names. Warli gets a RESULTS.md. `world.json` stays in `tests/fixtures/start/`. `check_sandbox` runs the folder check, and the selftest makes one ordinary commit and push with hooks on. The sweep also found a real gap: the real `data/CONTEXT.md` did not list `data/events/` (now listed) |
| 2 | Renaming a rule page got past the guard | The guard uses `--no-renames -z`. The selftest renames `week/PLAN.md` and is refused |
| 3 | N06R (made, never posted) was missing, so R05 could not pass | Every reel named in a `made` event gets its row, studio folder and text files from its making time |
| 4 | At a case's stated 08:00 the builder had already run the day's pull, so faults landed too late (R67, R69). R57's host-down day could not be built | The moment now means "just before the jobs set for that time": at 08:00 the pull is still to run, and it is held in `<sandbox>.case/` where a fault reaches it. `--host-down <date>` leaves out that day's pull, verdicts, belief moves and review |

## SHOULDs fixed

- **S7:** the sandbox now holds the desk events a correct system would have. For each reel with a yes before the moment there is a `made` event and a matching `yes` from `desk.py` (same fingerprints). The standing cleanup yes is there too, and all are in `APPLIED.csv`.
- **S1:** `build_trace` now blocks a case on clearer signs (`desk.py`, `desk_<date>` files, `YES PR`, typed `YES <film>`). R45 and R46 are no longer blocked. R60 is.
- **S2:** `check_sandbox --variant` uses the variant's own slots.
- **S3:** `check_expected` now also checks the reels listed for and against each belief. That covers moves that leave the status alone, and R75's "no reel under a belief it did not test".
- **S5:**
  - the sandbox gets its own `tests/CONTEXT.md`, which does not point at the case folder;
  - `world.json` no longer lists the reels to come;
  - the graph-check date is hidden until 24 Jan 10:00.
- **NIT:** no bytecode caches from the test tools.
- **NIT:** the leak test file is not in sandboxes.
- **NIT:** `agent_sandbox.py` and `run_auto.py` are checked as removed.

## Still open (not MUST)

- **S4:**
  - No reel under 500 views tests a views belief.
  - No reel under 500 views reaches a slot review.
  - So two founder rules have no data that could fail them. Adding such reels means rebuilding the made-up world; it is left for the next build of the fixtures.
- **S10, S13, N1, N2, N4:** as in round 4.
- **Watcher:** it counts alarm checks from 09:00, but R96 says the check runs from 07:00. This follows REQ-103a, which says 09:00–23:00. To settle when the alarm job is built.

## Checked by Claude

- `selftest.py`: 34 of 34.
- `run_auto.py`: 24 of 24.
- `check_tests.py`, `check_folder.py` and the ledger check: 0 problems.
- 9 main-world moments: 0 mismatches against `expected.json`.
- The host-down sandbox has no 3 Feb pull and no T039 verdict.
- All variants were rebuilt and rechecked after the `data/events/` fix.
