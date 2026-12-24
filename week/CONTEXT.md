# The week

Last updated: 23 Dec 2026 · ISO week names and a film in every slot, `week_page.py` (review 7) · a slot the founder set is his, `week_keep.py` (case R79) · the make-request table (batch 6) · the shelf has one writer

Which reel goes in which slot, and how that changes.

## Pages

| Page | Holds | Owner |
|---|---|---|
| `PLAN.md` | The 14 slots and how the split between kinds changes | Founder |
| `SWAP.md` | The swap rule for trending reels and hit follow-ups | Founder |
| `SHELF.md` | Finished reels waiting for a slot | Agent (from events) |
| `PROFILE.md` | The pinned reels and the bio promise | Founder |
| `weeks/<year>-W<nn>.md` | One page per week: planned and posted | Agent proposes; founder may change |

## Read first

Read the latest page in `weeks/`. Read `PLAN.md` or `SWAP.md` only to change a slot.

## Rules for this folder

- **A slot the founder set is his** (story W3). A line of a week page that the last non-host commit changed (a pull request he merged) is his: no job moves or rewrites it, whatever the swap rules say; a swap rule's bump of it needs his words. Before a job rewrites a week page it runs `python -I _tools/week_keep.py list --page <page> --out <file>`; after, `python -I _tools/week_keep.py check --page <page> --kept <file>`, and puts back any slot it says is BROKEN.
- **A week page is named by its Monday's ISO week** (`date.isocalendar()`: 28 Dec 2026 to 3 Jan 2027 is `2026-W53`) and has one row per slot: `| Slot | Film | Kind | Topic score | Test | Pair | Plan | Note |`, the old booked reels included (`data/old_booked.csv`). The host's 08:00 run (`_tools/week_page.py build`) fixes the name and fills each slot's film, and does so again within 15 minutes of a new answer of the founder's (07:00 to 23:00); a job that rewrites a page keeps this row form.
- A slot moves only by the rules in `PLAN.md` and `SWAP.md`, or by the founder.
- **Make requests** (a hit's follow-up, a trending reel, a swatch) go in a `## Make requests` table at the end of the week page, one row each: requested (time), film (the number it will carry, or "follow-up to <hit>" until made), what, from (the kept script or the topic), target slot, lapses (the time after which nothing is bumped), status (open, made, lapsed). The making job reads the open rows oldest first and marks a row made when its `made` event is written; for a follow-up, `_tools/week_page.py build` marks it (`made: <film>`, or `lapsed` the day after its deadline) and puts the made reel, once he has said yes, in the target slot if that slot is empty or its old booked reel has his DRAFT.
