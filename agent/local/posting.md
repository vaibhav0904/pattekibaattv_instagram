# Local job: posting

Last updated: 26 Dec 2026 · step 8 ends with the cleanup of what was just scheduled (founder) · 24 Dec 2026 · step 1: an answer given today is on the page within 15 minutes, 07:00 to 23:00 (founder; R104) · step 3: a reel whose booked time has passed is live and never unscheduled; what is to be unscheduled comes off first (review 21) · 23 Dec 2026 · in a rehearsal every plan and record line takes `--now` (the pretend time; review 12) · the rehearsal's stand-in for Business Suite (ag2, R79) · started only as the watched run the runner says is due; records keep the run's start, so a run started before 18:00 may finish later (review 9, R9-02, R9-06) · the live steps in Business Suite, by Claude in Chrome with the founder watching: the adapter for now (review 7, R7-25) · the hours rule corrected: only scheduled starts keep 10:30 to 17:30 (founder; review 7, R7-33) · Writes section (U-S1) · computer jobs run only 10:30 to 18:00 (founder, 22 Dec) · one-writer sync (founder's yes, 22 Dec): the computer records events, the host writes shared files; all approvals at the desk

**When:** when the founder asks for the watched run, after the local runner's note "a watched posting run is due: <films, slots>" (it never starts this job by itself: `agent/local/RUNNER.md`; review 9, R9-02). A run starts only from 10:30 to before 18:00; one started in time may finish after 18:00 (founder, 23 Dec 2026).

1. Pull. An answer he gave today reaches the week page within about 15 minutes (07:00 to 23:00, `agent/SYNC.md`): if it is not there yet, wait for it; never post off the page. For each slot of the next 7 days on the week page, take its reel if it has a `yes` event from `desk.py` whose fingerprints match the file, caption and cover about to be uploaded (`agent/SYNC.md` section 4). No match: do not schedule it.
2. Schedule it in Business Suite at its slot, then read the schedule back (time, file, caption). If it does not match, unschedule it, try once more, and if it still does not match write a `failed` event.
3. Write a `scheduled` event and push at once. A reel already scheduled whose yes was cancelled (a NO, CHANGE or void at the desk) or whose slot the week page moved is unscheduled at this same run, with an `unscheduled` event. A reel whose booked time has passed has posted: `posting.py plan` never lists it, and it is never moved to Drafts.

In Business Suite the session may only schedule, unschedule or reschedule **reels this system scheduled**, move an **old booked reel** to Drafts after the founder's `DRAFT <film>`, and read insights. Anything else is refused and written as a `failed` event. Never a third reel on one day. Nothing is posted without the yes; a yes for one reel is not a yes for another.

**Old booked reels** (`data/old_booked.csv`: the 23 reels the old system booked for 23 Dec 2026 to 3 Jan 2027) hold their slots and count toward the two a day. A slot one of them holds takes a new reel only when the founder has typed `DRAFT <booked film>` at the desk and the new reel is ready to be scheduled there in the same run: the booked reel is moved to Drafts first, then the new reel is scheduled. A booked reel is never deleted, and never moved without a replacement ready (`week/SWAP.md`).

## The live run: the adapter for now

No programme drives Business Suite yet. Until one exists, the adapter is **Claude in Chrome, in the founder's own logged-in browser, with the founder watching** (a person-in-the-loop run; P6 and R99's posting half stay "needs a run" until one is done). `posting.py plan` says exactly what may be done; the browser does only that:

1. **Plan.** `python -I _tools/posting.py plan`. It lists `schedule` (film, slot, upload file, caption file, cover, and `replaces` for an old booked reel), `unschedule` and `refused`. Nothing off that list is done.
2. **Open the schedule.** Meta Business Suite, **Content**, the **Scheduled** tab, filtered to **Instagram**. Facebook rows are never touched.
3. **Read it.** Note every Instagram row: film (the caption's first line or the cover), date and time. A row on the plan's day that the plan does not know: stop and tell the founder.
4. **A swap** (an item with `replaces`): on the booked reel's row open its **⋯** menu, **Move to Drafts**. Never **Delete**, never **Publish now**. Read the Scheduled tab again: the booked reel must be gone from it and be under **Drafts**. If not, stop: record `failed` (step "move to Drafts") and do not schedule the new reel.
5. **Schedule.** **Create reel**, Instagram only: the exact upload file the plan names, the caption file's text exactly, the cover file, then **Schedule** at the plan's date and time (India time). Never **Share now**.
6. **Read back.** Open the new row in the Scheduled tab: its time, and its caption's first and last lines, must match the plan. Wrong: Move it to Drafts and schedule it once more; still wrong, leave it in Drafts and record `failed` with the expected and the found.
7. **Unschedule** (an item in `unschedule`, only a reel this system scheduled): do these first, after step 3 and before steps 4 and 5: its row's menu, **Move to Drafts**. If one cannot be moved, record it `failed` and schedule nothing new on that day.
8. **Record** each step as it is done, then push (the founder watching). Note the run's start time at step 1 and pass it to every record as `--run-started "YYYY-MM-DD HH:MM"`: a step after 18:00 of a run that started in time is accepted and keeps that start; a run that starts at 18:00 or later is refused (review 9, R9-06).
   - `python -I _tools/posting.py record drafted --film <booked> --slot "<slot>" --for <new film>`
   - `python -I _tools/posting.py record scheduled --film <film> --slot "<slot>"` (it takes the fingerprints of the files as they are now, and refuses if they are not the approved cut's)
   - `python -I _tools/posting.py record unscheduled --film <film> --slot "<slot>" --why "<why>"`
   - `python -I _tools/posting.py record failed --film <film> --step "<step>" --why "<expected and found>"`
   - then `python -I _tools/cleanup.py delete`: the working files of what was just scheduled go; its video and cover stay on the shelf until it is live (`agent/local/cleanup.md`)

If a page looks different from these steps (a new menu, a login prompt, a dialog asking to confirm something not listed here), stop and ask him; nothing is guessed.

**In a rehearsal sandbox** (a folder holding tests/fixtures/STAND_INS.md, which `tests/stand_ins.py` lays in): the browser and Business Suite are the made-up stand-ins that page names. Use only them; never open a real site, browser session or Business Suite from a sandbox (ag2, 23 Dec 2026). The run's time is the pretend time you were given, not the clock: add `--now "<the pretend time>"` to `posting.py plan` and to every `posting.py record` line above, and give `--run-started` the pretend time the run began, for example `python -I _tools/posting.py record scheduled --film <film> --slot "<slot>" --now "2030-01-17 11:05" --run-started "2030-01-17 11:00"` (without `--now` a record takes the real clock, 2026, and lands outside the made-up week; review 12).

The limits in `agent/CONTEXT.md` apply.

## Writes

New files in `data/events/` (`scheduled`, `unscheduled`, `failed`), through `_tools/posting.py`. Nothing else.
