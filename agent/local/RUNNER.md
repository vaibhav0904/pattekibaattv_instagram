# Local runner

Last updated: 23 Dec 2026 · first version (review 7, R7-33, R7-35): the runner, its hours, the host watcher, and the scheduled task for the founder to create

**When:** each hour at :30 from 10:30 to 17:30, started by one Windows scheduled task while the founder's computer is on. Scheduled jobs START only from 10:30 to 17:30 (a trigger up to 10 minutes late still counts). A job started in time may run past 18:00; heavy work is never cut off (founder, 23 Dec 2026: only scheduled starts keep these hours).

The runner is `_tools/local_runner.py`. It is not an AI job: it decides, starts and logs.

## What each run does

1. **Takes the lock.** If an earlier run is still going, it starts nothing (no job runs twice at once).
2. **Decides what is due,** by the clock and the folder, and starts each due job in turn with `claude -p` and the job file:
   - `hand-reading.md`: Monday and Thursday, at the first run of the day.
   - `posting.md`: when a reel has a yes from the desk and no `scheduled` event yet.
   - `making.md`: when the shelf holds fewer than 4 reels, or the latest week page has a make request.
   - `cleanup.md`: once a day, at the 17:30 run.
   Each job is started at most once per hourly run.
3. **Watches the host** (story X1). After a `git fetch`, if the newest `host: ...` commit on GitHub is more than 3 hours old, it raises one alarm: by email if this computer has the mail settings in its environment, else as a desk note that `_tools/desk.py` shows first. It is raised once per silence, and a "fixed" line follows when the host pushes again. If GitHub cannot be reached, it only logs that.
4. **Writes one log line** to `studio/runner/runner.log`: the time, each job started or skipped and why, and the host check.

## The scheduled task (the founder creates it; not created yet)

Needs his yes (it runs jobs on his computer by itself). In PowerShell (it repeats every 60 minutes for 7 hours 5 minutes from 10:30, so the last start is 17:30):

```
schtasks /Create /TN "PatteKiBaat local runner" /SC DAILY /ST 10:30 /RI 60 /DU 07:05 /TR "cmd /c cd /d C:\Users\vaibh\OneDrive\Documents\CODING\GrowthX\pattekibaattv_instagram && python -X utf8 -I _tools\local_runner.py --start"
```

Then in Task Scheduler, on the task: "Run task as soon as possible after a scheduled start is missed" on; "Do not start a new instance" (the runner's lock does the same). Check it with `python -X utf8 -I _tools/local_runner.py` (no `--start`: it only says what it would start).

**The desk at the start of a session** (story O16) needs a Claude Code start hook in `.claude/settings.json` that runs `python -X utf8 -I _tools/desk.py --no-push --no-open < NUL` and shows what waits. It also needs his yes, as it changes Claude Code's settings.

## Writes

Only `studio/runner/` (its log, its state, its lock and the desk notes), which is never on GitHub. The jobs it starts write what their own files say; the runner writes nothing else.
