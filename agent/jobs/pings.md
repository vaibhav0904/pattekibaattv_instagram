# Job: pings

Last updated: 22 Dec 2026 · first version (REQ-90; named in `agent/SYNC.md` but not written until the first case runs showed the gap) · owner: the founder

**When:** 10:00 and 20:00 every day.
**What for:** One WhatsApp message that lists everything waiting at the desk, with deadlines, so every deadline gets a ping at least 2 hours before it: 20:00 for the next day's noon reel, 10:00 for that evening's reel.

Before anything, do the start of every run in `AGENTS.md`.

## Steps

1. Run `python -I _tools/outbox.py ping`. It applies new events first, so nothing already answered is listed. Then it writes one message to the outbox: each reel waiting with its slot and the deadline for its yes, then everything queued for the ping since the last one (alarms and notes on the `ping` channel). With nothing waiting and nothing queued it writes nothing.
2. Never ask for a yes on WhatsApp, and never take one from there. The message says the answer is given at the desk.

## Writes

`reports/outbox.csv` (through `_tools/outbox.py`), and the ledger and event state through `ledger.py apply-events`. Nothing else.

## Tests

The cases that test this job are in `tests/cases/` (search for `pings.md`).
