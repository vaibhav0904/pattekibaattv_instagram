# Job: pings

Last updated: 24 Dec 2026 · only his own pull requests (`--author @me`): the repo is public (review 13) · 23 Dec 2026 · each pull request by its real title and what it changes (the first live ping said "Some title") · 22 Dec 2026 · the ping also names the cleanup list and open pull requests (case R46) · first version (REQ-90; named in `agent/SYNC.md` but not written until the first case runs showed the gap) · owner: the founder

**When:** 10:00 and 20:00 every day.
**What for:** One WhatsApp message that lists everything waiting at the desk, with deadlines, so every deadline gets a ping at least 2 hours before it: 20:00 for the next day's noon reel, 10:00 for that evening's reel.

Before anything, do the start of every run in `AGENTS.md`.

## Steps

1. List his own open pull requests (`gh pr list --state open --author @me`; the repo is public, so never a stranger's): rule changes and proposals, such as a pin (`week/PROFILE.md`), wait for his `YES PR<n>` at the desk.
2. Run `python -I _tools/outbox.py ping --pr "PR<n> <what it changes, in plain words>"`, one `--pr` for each open pull request, with its real title from step 1 put in plain words (`reports/PLAIN.md`), never a made-up one. If step 1 cannot list the pull requests, pass none and say so in a note on the `ping` channel. It applies new events first, so nothing already answered is listed. Then it writes one message to the outbox: each reel waiting with its slot and the deadline for its yes (a reel with no slot is named as on the shelf, with no deadline), the computer's cleanup list if it has no answer yet (its `listed` event, `agent/local/cleanup.md`), each pull request, then everything queued for the ping since the last one (alarms and notes on the `ping` channel). With nothing at all to list it writes nothing.
3. Never ask for a yes on WhatsApp, and never take one from there. The message says the answer is given at the desk.

## Writes

`reports/outbox.csv` (through `_tools/outbox.py`), and the ledger and event state through `ledger.py apply-events`. Nothing else.

## Tests

The cases that test this job are in `tests/cases/` (search for `pings.md`).
