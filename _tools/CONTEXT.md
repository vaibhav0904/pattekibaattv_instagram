# Tools

Last updated: 23 Dec 2026 · job_guard.py and the host's hooks refuse an event changed, deleted or forged; answer.py checks his words; local_runner.py never starts posting; posting.py record keeps the run's start; a standing cleanup yes never takes a leftover; check_folder.py names missing paths (review 9) · review 9: `events.py audit-ack` and the audit's ACKED lines, `outbox.py changes-check`, `calendar_check.py checked`, the playbook rows in `check_folder.py` · a founder answer counts by its origin (`events.founder_origin`), job_guard.py refuses one from a host job, answer.py fingerprints the file shown; local_runner.py's three silences and mail queue (review 8) · week_page.py, switch_list.py; ledger.py import-booked; DRAFT at the desk and old booked reels in posting (review 7) · bank.py, the daily bank step, and score_lines.py (review 7); due.py also judges a follow-up's 48 hours · answer.py: a yes in chat or on WhatsApp counts · review 7 (r7c): `local_runner.py`; the host's hooks refuse a rule page on the working branch and `rule_pages.py --audit` alarms on one; `cleanup.py shelf`; the secrets rule · the folder rules on six lines (size limit) · posting.py, the posting job's checks (batch 12) · due.py, slot_count.py (and its WAITS line) · job_guard.py, gate1.py, look_test.py, source_score.py, graph_check.py, week_keep.py, learning_health.py, calendar_check.py · batch 13: hooks know the computer from the host (`git config pkb.machine`), a commit message with a secret is refused, local_pull.py, rule_pages.py · check_making.py · look_gate.py and the desk's PICK line (case U-V6) · email_html.py, laid-out emails · reel_report.py, the morning reel email · due.py, slot_count.py · send_outbox.py, host_run.sh and host_schedule.sh (the host's chat link and timetable entry point) · outbox.py added · events.py, desk.py and alarms.py built; ledger.py apply-events

The small scripts.

## Pages

| Page | Holds | Owner |
|---|---|---|
| `pull_instagram.py` | The daily API pull | Founder |
| `ledger.py` | Adds and updates ledger rows; validates; `import-booked` adds the old system's booked reels (story Z3) | Founder |
| `build_scoreboard.py` | Rebuilds `scoreboard/NOW.md` | Founder |
| `bank.py` | The daily job's bank step: re-ranks `topics/BANK.md` by total (ties: line 7, line 4, the lower ID), dates it, drops a topic 8 weeks unpicked; `check` says whether today's step ran (story C1) | Founder |
| `check_making.py` | Adds up a reel's gate 1 or gate 2 score and applies the must-pass rules; checks that every score line in `topics/BANK.md` has evidence | Founder |
| `cleanup.py` | Lists, then deletes, released reels' video files in `studio/`; `shelf`: lists every file on the shelf beyond `upload.mp4` and one cover | Founder |
| `events.py` | Event files (`agent/SYNC.md` section 4): writes them, fingerprints a reel's files, and works out what the events add up to; `audit-ack`: Claude, on the computer only, marks host commits the morning audit names as already handled, with why | Founder |
| `answer.py` | A founder answer given in his Claude chat (founder, 23 Dec 2026), checked like the desk: one film per yes, only for the reel's current upload file shown to him there (path and fingerprint stored); his exact words stored. WhatsApp is refused until a gateway exists (`events.WHATSAPP_GATEWAY`) | Founder (run by Claude in his chat) |
| `desk.py` | The approval desk (`agent/local/approval.md`): shows what waits; the founder's typed answers become event files, pushed at once | Founder |
| `look_gate.py` | Refuses a look moving from swatch to pilot unless the desk wrote his `PICK <look>` (`visuals/CONTEXT.md`) | Founder |
| `posting.py` | The posting job's checks and records (`agent/local/posting.md`): only a yes for the exact cut, in time, never a third reel a day; schedules through an adapter (the Business Suite stand-in in tests), reads the schedule back, writes `scheduled`, `unscheduled` or `failed` events | Founder |
| `packaging.py` | The packaging check (`reels/PACKAGING.md`): refuses a reel with an item missing, naming each; only reads | Founder |
| `outbox.py` | The one outbox for every message to the founder: change notices (with their `CHANGES.md` line, kept newest first; `changes-check`), the collated ping, replies, updates, alarms | Founder |
| `email_html.py` | Lays out each message as a clear email page (headline band, labelled parts, reel cards); the text stays the record | Founder |
| `reel_report.py` | The morning email of reel numbers in plain words (`reports/FORMATS.md`); only reads, adds one outbox row with --outbox | Founder |
| `due.py` | Which reels are due today for the 48-hour read, the 7-day verdict and the 28-day check (never a reel whose number came too late), and whether each hit's follow-up was made within 48 hours; only reads | Founder |
| `slot_count.py` | The weekly review's numbers: followers gained, the reels each slot group counts, and the move the fixed rules make (`week/PLAN.md`); only reads | Founder |
| `gate1.py` | Gate 1 of making, the part a script decides: advice, a party or leader named, a number with fewer than two independent sources; `ledger.py precheck` runs it (`reels/FACTS.md`); only reads | Founder |
| `look_test.py` | A look test's result: each pair's follows, the totals, the percent difference, the 5-follow floor and the pairs won; "winner" or "no clear difference" (`learning/BUDGET.md`); only reads | Founder |
| `source_score.py` | The source scorecard: each outside source's made topics against the usual reel, and which source to propose dropping (REQ-105); `--write` fills the Scorecard section of `topics/SOURCES.md` | Founder |
| `graph_check.py` | Whether the agent's graph reading is checked (3 matching comparisons in a row, within 3 points), and records each monthly comparison (REQ-41) | Founder |
| `week_page.py` | The week pages: ISO week names (`date.isocalendar()`), a film in every slot, the old booked reels as occupants; `build` (the host's 08:00), `check`, and `compare` (the old booked reels beside this system's choice, story Z1) | Founder |
| `switch_list.py` | The go-live switch list in `agent/GOLIVE.md`: `check` its rules (a comment-reply job off, another platform's job left to the founder), `plan` what goes off; only reads | Founder |
| `week_keep.py` | Lists the slots the founder set on a week page (lines last changed by a non-host commit) and checks that a job's rewrite kept them (story W3) | Founder |
| `score_lines.py` | The monthly score-line check: for each of the seven topic score lines, the reels that scored 4-5 against 3 or less, their mean 7-day follows and the verdict (`agent/jobs/monthly.md`, U-I3); only reads | Founder |
| `learning_health.py` | The monthly learning-health numbers: forecast error, hit flags at 7 days, trending reels against usual, proven beliefs tested (REQ-104); only reads | Founder |
| `calendar_check.py` | `bank`: every topic scoring 4 or 5 on why now cites his year; `checks`: the dates the calendar marks "check"; `checked --year`: each has its line in `topics/CALENDAR_CHECKS.md` (story W5); only reads | Founder |
| `job_guard.py` | Run by the host before it commits a job's work: refuses if a changed file is not on the job's "Writes" list, more than 10 playbook rows changed, or more than 5 change notices were added (REQ-102); only reads | Founder |
| `calendar_check.py` | `bank`: every topic scoring 4 or 5 on why now cites his year; `checks`: the dates the calendar marks "check" (story W5); only reads | Founder |
| `job_guard.py` | Run by the host before it commits a job's work: refuses if a changed file is not on the job's "Writes" list, more than 10 playbook rows changed, or more than 5 change notices were added (REQ-102), or an event is changed, deleted, a founder answer or says `computer` (R9-01; also run by the host's hooks); only reads | Founder |
| `send_outbox.py` | The chat link on the host: sends each outbox row not yet sent (email until WhatsApp is linked) and records it in `reports/sent.csv` | Founder |
| `host_run.sh` | The host's one entry point for scheduled jobs: India time, secrets from the host's private settings, a lock, pull first, then commit and push | Founder |
| `host_schedule.sh` | Puts the host's timetable (`agent/SYNC.md` section 1) into Hermes's scheduler; safe to run again (`--scripts-only` leaves the AI jobs out) | Founder |
| `alarms.py` | The hourly alarm check on the host (`decisions/PRD.md` 5.17): sends each alarm once, again the next day if still true, and a "fixed" line | Founder |
| `gate.py` | The gate in front of every hosted AI job: the `PAUSE` switch and the monthly spending limit; a stopped job leaves a plain note for the nightly update | Founder |
| `rollup.py` | Folds nightly updates older than 90 days into one file per month; never touches `data/` | Founder |
| `old_folder.py` | Watches the old reel folder for changes (reads names and change times only, never writes there); a change becomes one event the nightly update reports | Founder |
| `check_folder.py` | Checks the folder rules; runs before every push; `--paths` names a page that points at a path that does not exist | Founder |
| `sandbox.py` | Makes a sandbox copy of the folder with made-up data, for tests | Founder |
| `hooks/` | `pre-commit`, `commit-msg` and `pre-push`: run `check_folder.py` before every commit (a secret or a big file; on the computer's `main` also: only events, readings, graphs and reels/scripts) and push, and refuse a commit message that holds a secret; refuse an `AGENTS.md` change with no new date line; on the host, refuse a rule page on the working branch, and an event changed or deleted, a founder answer or a computer event (`job_guard.py`) (`git config core.hooksPath _tools/hooks`; name the machine once: `git config pkb.machine computer` or `host`) | Founder |
| `local_pull.py` | The computer's start of every local job: stops if the hooks are off, then pulls without losing the founder's own uncommitted edits | Founder |
| `rule_pages.py` | Lists the changed files that are rule pages (read from `agent/SYNC.md` section 3), so `host_run.sh` sends them on a branch, never to `main`; `--pre-push`: the host's push hook refuses a rule page on any other branch; `--audit`: the morning alarm on a host rule-page commit of the last day that came without a merged pull request; a commit acknowledged by an `audit_ack` event from the computer is listed as ACKED, not alarmed | Founder |
| `local_runner.py` | The computer's runner (`agent/local/RUNNER.md`): started each hour by a scheduled task, it starts the local job that is due by the clock and the folder (only 10:30 to 17:30), never twice, and watches whether the host has gone quiet | Founder |
| `rule_pages.py` | Lists the changed files that are rule pages (read from `agent/SYNC.md` section 3), so `host_run.sh` sends them on a branch, never to `main`; `--pre-push`: the host's push hook refuses a rule page on any other branch; `--audit`: the morning alarm on a rule-page commit of the last day that came without a merged pull request | Founder |
| `local_runner.py` | The computer's runner (`agent/local/RUNNER.md`): started each hour by a scheduled task, it starts the local job that is due by the clock and the folder (only 10:30 to 17:30), never twice, never posting (it tells him a watched posting run is due), and watches whether the host has gone quiet | Founder |

## Read first

Each script's top lines say what it does and how to run it.

## Rules for this folder

- Secrets come only from environment variables on the host or the founder's computer, never from a file in git; the one secrets file in this folder is the git-ignored `studio/.env` (`agent/SECRETS.md`).
- Scripts run with `python -I`.

## How the folder is kept in shape

1. **One fact, one place.** A rule or number is written on one page; other pages point to it. 2. **The map changes only when a folder is added, removed or renamed,** with the founder's yes and a line in `decisions/LOG.md`. 3. **A new page is added to its folder's `CONTEXT.md`** in the same change. 4. **One owner per file.** Others propose.
5. **Every page has a "Last updated" line** with the date and what changed. 6. **Size limits:** `CLAUDE.md` 1 line; `AGENTS.md` about 60 lines; a `CONTEXT.md` about 60 lines; any other page about 150 lines. A page over its limit is split or trimmed. 7. **Retire, don't delete.** A replaced page moves to `_archive/` with the date and the reason. 8. **Dated files are named by date, week or film:** `2030-01-21.md`, `2030-W04.md`, `S190.md`.
9. **Dated folders are rolled up.** Daily reports and raw pulls older than 90 days are folded into one file per month. 10. **No heavy files** outside `studio/`: nothing over 1 MB. 11. **No temporary files** in the folder. 12. **Dropped beliefs stay** in the playbook, marked dropped.

`check_folder.py` checks rules 3, 5, 6, 8 and 10, and that `CLAUDE.md` is one line. It runs before every push, and the agent runs it every Monday.
