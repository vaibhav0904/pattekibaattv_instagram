# Job: pings

Last updated: 22 Dec 2026 · the ping also names the cleanup list and open pull requests (case R46) · first version (REQ-90; named in `agent/SYNC.md` but not written until the first case runs showed the gap) · owner: the founder

**When:** 10:00 and 20:00 every day.
**What for:** One WhatsApp message that lists everything waiting at the desk, with deadlines, so every deadline gets a ping at least 2 hours before it: 20:00 for the next day's noon reel, 10:00 for that evening's reel.

Before anything, do the start of every run in `AGENTS.md`.

## Steps

1. List the open pull requests (`gh pr list --state open`): rule changes and proposals, such as a pin (`week/PROFILE.md`), wait for his `YES PR<n>` at the desk.
2. Run `python -I _tools/outbox.py ping --pr "PR<n> <title>"`, one `--pr` for each open pull request. It applies new events first, so nothing already answered is listed. Then it writes one message to the outbox: each reel waiting with its slot and the deadline for its yes (a reel with no slot is named as on the shelf, with no deadline), the computer's cleanup list if it has no answer yet (its `listed` event, `agent/local/cleanup.md`), each pull request, then everything queued for the ping since the last one (alarms and notes on the `ping` channel). With nothing at all to list it writes nothing.
3. Never ask for a yes on WhatsApp, and never take one from there. The message says the answer is given at the desk.

## Writes

`reports/outbox.csv` (through `_tools/outbox.py`), and the ledger and event state through `ledger.py apply-events`. Nothing else.

## Tests

The cases that test this job are in `tests/cases/` (search for `pings.md`).
