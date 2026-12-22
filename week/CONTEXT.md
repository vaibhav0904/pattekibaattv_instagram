# The week

Last updated: 22 Dec 2026 · the make-request table (batch 6) · the shelf has one writer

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

- A slot moves only by the rules in `PLAN.md` and `SWAP.md`, or by the founder.
- **Make requests** (a hit's follow-up, a trending reel, a swatch) go in a `## Make requests` table at the end of the week page, one row each: requested (time), film (the number it will carry, or "follow-up to <hit>" until made), what, from (the kept script or the topic), target slot, lapses (the time after which nothing is bumped), status (open, made, lapsed). The making job reads the open rows oldest first and marks a row made when its `made` event is written.
