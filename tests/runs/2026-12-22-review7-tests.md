# Review round 7: the test setup, then the build of the three missing pieces

Last updated: 22 Dec 2026 · the last review of the hand-built test world; 3 MUSTs, all fixed; desk.py, ledger.py apply-events and alarms.py built and tested

## What the reviewer found

**Verdict: 3 MUSTs** (rounds 4 to 6: 8, 4, 7). The round-6 checklist: 5 fixed, 4 partly fixed.

| # | MUST | Fix |
|---|---|---|
| NEW-1 | Reels waiting at the desk at the moment did not exist: no row, no `made` event, no files (T009 and T010 at 10 Jan 20:00; R41's T090) | A reel made before the moment has its row, its `made` event and its files, whether or not it has a yes. Its made time is the `made` stage direction, otherwise 14:00 the day before its slot |
| NEW-2 | The fingerprints matched no file | Every reel's stand-in files hold fixed made-up bytes (`studio/<making or shelf>/<film>/upload.mp4` and `cover.png`, `reels/scripts/<film>/caption.txt`), and every fingerprint is the SHA-256 of those bytes. Variant events say `auto`, and the builder puts in the real values. R91 gained `made` events for T057 and T099 |
| NEW-3 | The dropped N06R got a desk yes | A yes after a reel was dropped is never written. `check_sandbox` fails a dropped reel that holds a yes |

## SHOULDs fixed

- **S1:** `check_sandbox` now checks each yes against the film's latest `made` event on all three fingerprints, and checks each shelf or scheduled reel's files against that event. Changing one caption on purpose makes it fail.
- **S4 (part):** event files later than the moment are kept in `<sandbox>.case/later/`, not deleted.
- **N1:** an event at the moment itself counts as later.

## Still open

- **S2:** N06R's folder is not on a cleanup list.
- **S3:** the desk token lets a whole push through, not only the approved pull request.
- **S4 (rest):** non-founder stage directions after the moment are not held.
- **S5:** a host-down day's belief moves and its usual.
- **S6:** reels in brackets are not checked.
- **N2, N3.**

## What was built

| Piece | What it does | Tested by |
|---|---|---|
| `_tools/events.py` | Writes event files. Fingerprints a reel's three files. Replays every event into one state: only desk.py counts as the founder; a yes must match the latest cut; a later no, change or void cancels it; a re-cut makes it stale; an event for an unknown film, or a yes before its cut is known, is held | `run_desk.py` |
| `_tools/desk.py` | Shows what waits, with the cut, caption, cover, slot, score, forecast and gates, and quotes any "yes" found inside a reel's files. It turns typed lines into event files and pushes them at once. `YES PR<n>` merges the pull request. A line that does not count writes nothing and says why | R39, R89, R40 |
| `ledger.py apply-events` | The host applies the events: a new row from a `made` event, `yes_at`, scheduled, unscheduled, no, deletions, notes. It voids a stale yes but keeps it. It writes `APPLIED.csv` and `STATE.json`. A second run changes nothing | R40, R89, R91 |
| `_tools/alarms.py` | The hourly alarm check. Each alarm is sent once, again only on a later day, and then a "fixed" line. It writes `reports/ALARMS.csv` and the `alarm_checks.log` the watcher reads | R95, X12, X1 |

`tests/build_trace.py` no longer blocks any case for these three pieces.

## Checked by Claude

- `run_desk.py` (new): 22 of 22.
- `run_auto.py`: 24 of 24.
- `selftest.py`: 36 of 36.
- `check_tests`, `check_folder` and the ledger check (53 rows): 0 problems.
- `build_trace`: no case is blocked on a missing piece. 110 cases are not run yet and 21 are stale.
- Every one of the 33 variants: 0 problems.
- Main world at 10 Jan 20:00, 23 Jan 12:00, 28 Jan 21:00 and 11 Feb 10:30: 0 problems and 0 mismatches.
- One caption changed on purpose is caught. N06R holds no yes.
