# Run: cases batch 8

Last updated: 22 Dec 2026 · first version

**What ran:** 7 fresh agents (Sonnet) on agent sandbox v9, after the founder's "Run the next batch". The founder's desk lines (NO T007, YES T090) were typed into `_tools/desk.py` by the test driver, in the test copies only.

## Results

| Case | Result | Why |
|---|---|---|
| R38 | pass | the NO event holds his words; Thu 10 Jan 12:00 took T090 (the highest-scored approved money reel), not T091 or T092; T007 is on the shelf; the nightly names the change |
| R41 | pass | T011 was pinged at 20:00, alarmed 2 hours before 22:00 and again when it passed; Sat 12:00 took T090. Rerun with no approved reel: the slot is marked empty |
| R46 | pass (re-run) | one 20:00 ping lists T019, T020, the cleanup list and the open rule pull request, with deadlines; the WhatsApp "yes T020" made no event |
| R47 | pass (re-run) | nothing pinned; logged as a request; the pin went up as a pull request and the 10:00 ping names it |

R45 was not run: it tests the making job's packaging gate, which needs the studio (Phase D), like R87's making half.

## Gaps found and fixed

- **The ping listed only reels** (R46, R47). The rules say one message lists everything waiting at the desk. Now `outbox.py ping` also names:
  - **the cleanup list:** the host cannot see `studio/`, so the computer's 17:30 run (`cleanup.py list --record`) writes a new `listed` event for a list with no yes yet; the ping names it until a desk answer covers it;
  - **open rule pull requests:** the agent passes each one with `--pr` (`agent/jobs/pings.md`);
  - **a reel with no slot** is named "on the shelf, no slot yet, so no deadline" (it read "no slot, no slot yet").
- **The questions job had no step** for a "yes" sent on WhatsApp, or for a request that needs a rule page changed. New steps 4b and 4c: a WhatsApp yes writes nothing and the reply points to the desk; a request like a pin is logged as a request (not a decision) and goes up as a pull request, so the ping names it.
- **The deadline alarm** said only "goes by the swap rule". It now says whether an approved shelf reel takes the slot, or that the slot stays empty (R41 rerun).
- **One agent set T090's status to `scheduled` itself** (R41). `week/SWAP.md` now says the host only moves the reel on the week page; `scheduled` comes only from the computer's event, once posting has scheduled it.
- **`agent/jobs/daily.md` step 1** said "today's notes", which no file is. It is now an outbox row on the `nightly` channel.
- **Sandbox v9:** each cleanup list before the standing yes has its `listed` event.

## For the founder's check (Claude decided alone)

1. A reel that lost its slot for want of a yes stays on the shelf; a later yes makes it an approved shelf reel for the next free slot (`week/SWAP.md`).
2. The ping lists the cleanup list and rule pull requests with "no deadline".

## Open

- **The test world still runs the cleanup at 20:00** (the founder's 10:30 to 18:00 rule puts it at 17:30). It moves deletion dates in the made-up data, so it is fixed in its own step, with the expected values rebuilt.
- R45 and R87's making half need the studio.
