# Local job: posting

Last updated: 23 Dec 2026 · the hours rule corrected: only scheduled starts keep 10:30 to 17:30 (founder; review 7, R7-33) · Writes section (U-S1) · computer jobs run only 10:30 to 18:00 (founder, 22 Dec) · one-writer sync (founder's yes, 22 Dec): the computer records events, the host writes shared files; all approvals at the desk

**When:** each hour from 10:30 to 17:30 while the computer is on, for reels with a yes from the desk. A scheduled run starts only from 10:30 to 17:30; one started in time may finish after 18:00 (founder, 23 Dec 2026).

1. Pull. For each slot of the next 7 days on the week page, take its reel if it has a `yes` event from `desk.py` whose fingerprints match the file, caption and cover about to be uploaded (`agent/SYNC.md` section 4). No match: do not schedule it.
2. Schedule it in Business Suite at its slot, then read the schedule back (time, file, caption). If it does not match, unschedule it, try once more, and if it still does not match write a `failed` event.
3. Write a `scheduled` event and push at once. A reel already scheduled whose yes was cancelled (a NO, CHANGE or void at the desk) or whose slot the week page moved is unscheduled at this same run, with an `unscheduled` event.

In Business Suite the session may only schedule, unschedule or reschedule **reels this system scheduled**, and read insights. Anything else is refused and written as a `failed` event. Never a third reel on one day. Nothing is posted without the yes; a yes for one reel is not a yes for another.

The limits in `agent/CONTEXT.md` apply.

## Writes

New files in `data/events/` (`scheduled`, `unscheduled`, `failed`), through `_tools/posting.py`. Nothing else.
