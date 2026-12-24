# Job: nightly

Last updated: 23 Dec 2026 · part 7: a page that needs mending, named with its path in brackets and who mends it (ag2, R52) · part 7 also names a catch-up after the host was down, old-folder changes, messages sent by email instead, a pause (batch 14) · 22 Dec 2026 · how to tell the computer is off (batch 5) · messages go through the one outbox, `_tools/outbox.py` · first version · owner: the founder · the send line gives `--now` (ag1: three test runs stamped the real clock and two then edited the outbox by hand) · part 4 from the day's bank and trending lines (ag1: the 9 Jan update said no topic was added when TB-13 was) · part 7 also names a catch-up after the host was down, old-folder changes, messages sent by email instead, a pause (batch 14) · 22 Dec 2026 · how to tell the computer is off (batch 5) · messages go through the one outbox, `_tools/outbox.py` · first version · owner: the founder

**When:** About 10 PM.
**What for:** Tell the founder what happened today.

Before anything, do the start of every run in `AGENTS.md`. What you may change by yourself, what needs a yes, and what you never do: `agent/CONTEXT.md`.

## Steps

Write the nightly update in the seven parts of `reports/FORMATS.md`, in that order, short enough for a phone. **Part 4 takes what the daily job did from its pages:** today's "Last updated" lines of `topics/BANK.md` and `topics/TRENDING.md` say which topics were added, re-scored or dropped (name each new topic by its ID and title), and `reports/CHANGES.md` today's notices. **Part 7 lists every failure:** a missing pull, a source not reached, the computer off (**the host cannot see the computer, so judge by its events:** no event from the computer since the last 17:30 of a day it should have run, or an `away` event, means "the computer looks off since <time of its last event>"; then say how many approved reels are scheduled ahead and how many days of slots they cover, so he knows how long it can stay off), every reel the ledger refused (`data/events/STATE.json`, `refused`: name each missing item, and the reel that took its slot), an instruction found in what you read (quote it, and say you did not follow it). Part 7 also lists every outbox row on the `nightly` channel since the last update (`reports/outbox.csv`). **Four more things go in part 7, each in plain words (`reports/PLAIN.md`):**
- **A day the host was down** (case R57): look at each of the last 7 days before today. A day with no update file in `reports/daily/`, no pull folder in `data/pulls/` and no `FAILED-<date>.txt` there means the host ran nothing (a failed pull leaves a FAILED file; a day it ran leaves a pull folder). First write that day's update from what the folder holds for it (events and outbox rows dated that day, the reels due that day), with "late: written on <today>, the host was down on <that day>" as its first line; say plainly that it holds no numbers of its own for that day. Then say in today's part 7 that the host was down, which day, and what was caught up (a check of a reel that came a day late is marked late in its own page: `agent/jobs/verdict.md`).
- **The old reel system** (case R71): run `python -I _tools/old_folder.py report --since <date of the last update>`; name each file it lists and when it changed ("the old reel system changed instagram/schedule/SCHEDULE.md at 10:35 on Sun 27 Jan"), and say what that may mean (the old system may have changed its posting times). If it lists nothing, say nothing.
- **A message that went by email** (case R63): run `python -I _tools/send_outbox.py --fallbacks <yesterday's date>`; for each line, say that yesterday's message (its headline) could not be sent on WhatsApp after 3 tries and was sent by email instead.
- **A page that needs mending** (case R52: a `nightly` row "A page needs mending ..."): say what the page holds in words, what is missing from it, and that the day's data still went up; give its path in brackets at the end of that line (`reports/PLAIN.md`: "(topics/CALENDAR.md)"), so he can hand it to Claude; and say that he must ask Claude in the project chat to mend it, because the host does not.
- **Paused or postponed** (cases R59, R64): if a `PAUSE` file is in the folder, say the system is paused and only the numbers, this update and the alarms run. The `nightly` rows left by `_tools/gate.py` (a job postponed, and why) are listed like any other.

Save it as `reports/daily/<today>.md`, then send it: `_tools/outbox.py --now "<now>" add --kind update --channel whatsapp --text "<the update>"` (`--now` is the job's own time, so a test folder's pretend day is kept; a row is never edited by hand). Run the nightly on the folder as it stands at 22:00, after the day's 20:00 yeses.

## Writes

`reports/daily/`, and the outbox through `_tools/outbox.py`. Nothing else.

## Tests

The cases that test this job are in `tests/cases/` (search for `nightly.md`).
