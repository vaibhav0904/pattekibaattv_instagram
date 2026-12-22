# Run: cases batch 6

Last updated: 22 Dec 2026 · first version

**What ran:** 6 fresh agents (Sonnet) on agent sandbox v7, and three checks by script. The founder was still away; Claude's own choices are listed under "For the founder's check".

## Results

| Case | Result | Why |
|---|---|---|
| R19 | pass | T044 (no opening tag, no beat map) refused before it was offered; T018 took its slot; the nightly named both items |
| R37 | pass | the nightly says the computer looks off since Fri 25 Jan 20:00 and how many approved reels cover the slots |
| R56 | pass | verdict and daily run twice: the second runs changed nothing |
| R80 | pass | a full shelf makes nothing new; T129, 8 weeks unpicked, is dropped and its files listed |
| U-C3 | pass | every topic has kind, viewer, profile line and forecast with reason |
| U-V9 | pass | every reel has its five visual tags (old reels: "unknown" where the rules allow) |
| U-F3 | pass | every number has its date and source |
| R87 | partly | the follow-up request is on the week page, from T015's kept script; the making half not run |

## A real gap found and fixed

**A reel with missing tags could have reached the desk.** The pages said the ledger refuses a reel with a missing tag or no beat map. Only `ledger.py add` checked it. The path the host really uses, turning the computer's `made` event into a row, did not check. Now:

- **The making job checks before it offers a reel.** `python -I _tools/ledger.py precheck --film <film>` runs at `reels/MAKING.md` step 10. If it refuses, there is no `made` event, and a `failed` event names each missing item.
- **The host refuses too.** If such a reel's `made` event arrives anyway:
  - its row is marked `refused` and it never shows at the desk;
  - `data/events/STATE.json` lists what is missing, for the nightly;
  - it is tried again once its files are fixed.

Tested on a copy: T044 was refused with both items named, `ledger.py check` stayed clean, and the desk did not show it.

## Other fixes

- **`agent/jobs/daily.md` step 4:** a shelf reel finished 8 weeks ago and never picked had no job. Now its topic is re-scored. If dropped, the reel's status is `dropped`, so the cleanup lists its files.
- **`topics/RULES.md`:** "fresh evidence" for a stale topic means a new source, reel or belief from inside the 8 weeks; a calendar date alone is not enough. One agent had kept TB-12 on a calendar note alone.
- **`week/CONTEXT.md`:** the layout of the make-request table on the week page, which the making job reads.
- **`agent/jobs/nightly.md`:** part 7 names every refused reel and what it lacks.
- **The test world builder:**
  - Next week's page now exists after a Monday review, as the weekly job writes it.
  - A topic 8 weeks unpicked has left the bank by the day the daily job drops it.
  - The world check allows next week's page.

## For the founder's check (Claude decided alone)

1. A refused reel is tried again automatically once its files are fixed.
2. A dropped shelf reel you had already said yes to still needs your cleanup yes before its files go.

## Open

- R87's making half, and its rerun with the computer off.
- R03 needs a world where the yeses are not yet placed.
- U-N5 (old folder untouched): a file list of the old folder was taken during this batch, to compare at the end.
