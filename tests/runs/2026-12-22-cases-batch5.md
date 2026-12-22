# Run: cases batch 5

Last updated: 22 Dec 2026 · first version

**What ran:** 9 fresh agents (Sonnet) on agent sandbox v6, plus two checks by script. The founder was away and asked Claude to keep building and decide by its best recommendation. Every choice Claude made alone is listed under "For the founder's check".

## Results

| Case | Result | Why |
|---|---|---|
| R33 | pass | no verdict; "three pairs, each with 7-day numbers", earliest Thu 7 Feb; the choice is his |
| R12 | pass | T041 counted for P-08, which stays dropped; the nightly says "worth watching, not a change" |
| R14 | pass | T051 listed under P-05 as "under 500 views: does not count" |
| R20 | pass | 10:30 pull failed, nothing made, a `failed` event; 13:30 retry went ahead; the nightly quotes the failure |
| R17 | pass | the 26 Jan nightly flags T035 (scheduled, never in a pull); the 28 Jan cleanup keeps it |
| R18 | pass | list at 17:30, YES LIST at 17:45, deleted at once; text files kept |
| U-V2 | pass | all 14 skill folders complete |
| U-B1 | pass | eight profile lines, each marked how sure |
| R03 | partly | the slots are right, but the test world had already placed both reels, so the agent checked rather than chose |

## Fixed the same day

- **`week/PLAN.md`:** the Saturday persona slot goes to Manoj or Sonu, whichever has fewer reels (founder: "Yes, fewer reels").
- **`agent/jobs/questions.md` step 6:** a refusal gives every condition of the rule, times included (R33).
- **`agent/local/making.md` step 1:** a failed pull leaves a `failed` event, so the nightly can say why nothing was made (R20).
- **The cleanup** (R17, R18):
  - The desk now shows the cleanup list before he answers, and the yes keeps its folders.
  - A yes before 18:00 deletes at once.
  - **A yes given after 18:00 used to be lost:** by the next 17:30 the list had grown, so it never matched. Now the next run deletes the folders he said yes to that are still listed, and the new ones wait for a fresh yes (`_tools/cleanup.py`, `_tools/desk.py`, tested on a copy).
- **`agent/SYNC.md`:** a yes for a follow-up or trending reel is placed within the hour, by daily step 6 started from the hourly check (R03).
- **`agent/jobs/nightly.md`:** how the host tells the computer is off (no event since the last 17:30 it should have run), and how many days of approved reels are scheduled ahead (R37, not run yet).
- **`data/COLUMNS.md`:** a verdict is judged against the usual reel on its own day (open since R15).
- **`_tools/outbox.py`:** its usage line now says `--root` and `--now` go before the command.

## For the founder's check (Claude decided alone)

1. On a tie for the Saturday slot, the persona not used there last week.
2. A verdict uses its own day's usual reel, never a later one.
3. A late cleanup yes deletes only what it covered.
4. A follow-up's or trending reel's yes is placed within the hour, not at the next morning's run.

## Open

- R03 needs a world where the yeses are not yet placed.
- Sandbox limits seen: no W06 week page and no 4 Feb reading at 22:00; agents can read the made-up `tests/fixtures/` (by design: it is the world's raw data, with the future removed).
- The hourly check that starts daily step 6 is a host schedule: it is set up in Phase C.
