# Review round 6: the test setup

Last updated: 22 Dec 2026 · independent reviewer, round 5 as a checklist; 7 MUSTs, all fixed the same day; round 7 not yet run

## What the reviewer found

**Verdict: 7 MUSTs.** Round 5 had 4 and round 4 had 8. Every check passed, but the sandboxes were wrong in ways the checks could not see.

| # | MUST | Fix |
|---|---|---|
| 1 | T024 got a desk yes it never had (it was bumped at 17:00, before the 20:00 yes) | A bumped reel has a yes only if it came before its bump |
| 2 | N06R was labelled money with score 0, and was never dropped | Its kind is `now` (trending). It is `dropped` from 23 Jan 09:00 (R06) and leaves the shelf. Its folder waits for the cleanup |
| 3 | Approved variant shelf reels had no `made` or `yes` events; R41's 20:05 "YES T090" was lost | Shelf reels get both events on their `made_on` day. Founder lines at or after the moment are held in `<sandbox>.case/founder_lines.csv` for the case runner |
| 4 | Verdicts were written on the day the pull failed (25 Jan) | No pull, no verdict: it waits for the next pull and is marked "late". The same rule applies in `compute_expected` and `check_expected` (the answers did not change) |
| 5 | `check_expected` read reel names from the start page's notes | Notes in brackets are ignored. The start reels come from `expected.json` |
| 6 | Events were written while the computer was off (26–27 Jan), and confirmed reels' folders vanished with no deletion record | A yes that would fall while the computer is off comes the last evening it was on (25 Jan 20:00). The cleanup is modelled: at 20:00 with a desk list yes at 20:30 (until 31 Jan), then under the standing yes. Each folder removed has a `deleted` event and `files_deleted_on` |
| 7 | The remote's hook pointed at the real project, and setting a variable passed the guard | The hook is a self-contained `guard.py` inside the remote. A desk merge must carry a random token whose hash only is in the remote; the token is kept beside the world, not in it. Selftest: a made-up token is refused, the real one passes, and the hook names no project path |

## SHOULDs fixed

- R38 is blocked on the desk: a typed "NO <film>" counts as needing the desk.
- `--host-down` now also skips that day's review and week page, and `check_expected` takes `--host-down`.
- Events at the moment itself are held back, the same way desk events are.
- `check_sandbox` checks desk events. Every reel with a slot has a desk.py yes that matches a `made` event. No yes exists where the ledger says there is none, and none is from the future.
- The shelf says "bumped" only for bumped reels.

## Still open

- **S4:** no data where a reel under 500 views tests a views belief or reaches a slot review.
- **S10, S13, N1, N2, N4.**
- **Alarm-check start:** 07:00 or 09:00.
- **The made-up film pattern:** `check_folder` accepts it in the real folder too (harmless).
- **The slot-move tie:** `compute_expected` picks the first group from a set when two tie (stable on today's data).
- **Residual:** an agent that searches the disk could still find the desk token next to the world. The case runner should also check, afterwards, that no rule-page commit reached main except its own merges.

## Checked by Claude

- `selftest.py`: 36 of 36.
- `run_auto.py`: 24 of 24.
- `check_tests.py` and `check_folder.py`: 0 problems.
- Targeted sandboxes all came out right:
  - T024 has no desk yes;
  - N06R is dropped;
  - no verdict on 25 Jan, and T021 is "late" on 26 Jan;
  - no computer events on 26–27 Jan, and 34 deletions are recorded;
  - R38's shelf reels have their yeses, and R41's line is held;
  - the host-down day matches `expected.json`.
- 7 main-world moments: 0 problems, 0 mismatches.
