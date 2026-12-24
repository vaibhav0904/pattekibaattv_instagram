# Run: the test world's cleanup moved to 17:30

Last updated: 22 Dec 2026 · first version

**Why:** the founder's rule (22 Dec) runs computer jobs only from 10:30 to 18:00, and `agent/local/cleanup.md` runs the cleanup at 17:30. The made-up world still ran it at 20:00, with his yes at 20:30 (batch 8, "Open"). Founder: "Fix it first".

## What changed

- **`tests/agent_sandbox.py` (sandbox v10):**
  - the cleanup lists at 17:30, with its `listed` event;
  - until 31 Jan his yes to the list comes at 17:45, before 18:00, so the folders go at once (17:46);
  - from 1 Feb the standing yes lets the 17:30 run delete (17:31).
- **`tests/fixtures/start/world.json`:** the cleanup time.
- **`tests/STORIES.md` O16 and `decisions/PRD.md` REQ-123:** they still said "cleanup at 20:00"; now 17:30, from 10:30 to 18:00 (the founder's rule, not a new one).
- **`tests/run_desk.py`, R89:** the desk now runs at 17:40, while the day's list is waiting. At 20:00 the made-up founder had already answered it at 17:45.

## Checks

- Expected values rebuilt: the same values; only the key order differed, so the file was kept.
- Desk 26/26, auto 24/24, selftest 36/36, check_tests OK, folder check 0, ledger 53 rows with 0 problems.
- All 34 test worlds: 0 problems.

## Note

Cases passed earlier on the 20:00 world (R17, R18, R37, R80, U-M1) still hold: their rules did not change, only the hour of the made-up cleanup. A re-run would show 17:46 where they saw 20:31.
