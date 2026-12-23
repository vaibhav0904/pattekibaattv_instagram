# How the host and the computer share GitHub

Last updated: 23 Dec 2026 · event files never edited or deleted, enforced on the host by its hooks (review 9, R9-01); two files marked made by their first run (R9-11) · the January date checks are `topics/CALENDAR_CHECKS.md`, a data page (review 9, R9-04); the `audit_ack` event (R9-09) · the test groups' reels and verdicts are `viewer/GROUP_REELS.md`, a data page (review 9) · the verdicts' evidence is `viewer/EVIDENCE.md`, a data page; `viewer/`'s three pages stay rule pages (review 8, R8-04) · who may write a founder answer: desk or chat on the computer, never the host (review 8, R8-01); the runner's task emails its alarms (R7-35) · the 08:00 run adds the old booked reels' rows and rebuilds the week pages; the `draft_yes` event (review 7) · review 7 (R7-19, R7-33): without GitHub Pro the host's own hooks refuse a rule page on the working branch and a morning audit alarms on any that slipped through; the local runner's row · missed days, the pause switch and the spending limit (batch 14) · rows for change-notice and questions, exact pushes per job (U-S1) · how the host and the computer enforce this (batch 13: pkb.machine, a conflict is stopped and alarmed, a rule-page change goes to a branch, GitHub unreachable is told) · a damaged ledger stops every job (case R61) · a follow-up's or trending reel's yes is placed within the hour (batch 5) · the scouting job's row (batch 4) · no browser on the host: insights are read on the computer (founder, 22 Dec) · computer jobs run only 10:30 to 18:00 (founder, 22 Dec) · the computer never writes the ledger, even before Phase C; desk.py merges an approved pull request (round 3 review)

GitHub is the only meeting point. The host and the computer never talk to each other directly. Requirements: `decisions/PRD.md` 5.14.

## 1. Every job: pull first, push last

**A damaged ledger stops every job that writes** (case R61): any script that reads it stops with "ledger damaged, nothing written" and names the problems (a changed header, a cut-off row, dates not in YYYY-MM-DD form). The job then writes nothing and ends; the day's pull is still saved, and the alarm check sends one alarm naming the problems and the last good commit of `data/ledger.csv`. It is mended from that commit by a pull request, never by hand-editing the damaged file. A job pulls before it reads anything and pushes before it ends. A job that cannot pull uses its last copy and says so; a job that cannot push keeps its commits, tries again at its next run, and raises the sync alarm after two failures. **Never force a push.** What `_tools/host_run.sh` does (cases R48 to R54): it pulls with its own uncommitted files set aside; a push refused because the remote moved is pulled and tried once more; a conflict is undone (the clone is left as it was) and the sync alarm names the file, the job and both versions, saying that only one agent may run; any other failed push is kept and the alarm comes at the second failure in a row; GitHub being out of reach is told in the nightly update; a page problem never stops the push (the host's pre-push hook lets it pass, and the nightly update names it); a change to a rule page is never pushed to `main`: it goes on a `rule-change/...` branch for his yes. A conflict Git cannot merge stops the job, leaves the files as they are, and raises the sync alarm.

| Job | Runs on | When | Pushes |
|---|---|---|---|
| pull, `ledger.py apply-events`, `ledger.py import-booked`, `week_page.py build`, `ledger.py fill`, scoreboard | Host | 08:00 | `data/pulls/`, ledger, `week/weeks/`, `scoreboard/NOW.md` |
| `daily.md` | Host | 08:30 | `topics/BANK.md`, `topics/TRENDING.md`, `topics/CALENDAR_CHECKS.md` (January), `learning/PLAYBOOK.md` (new guesses), the week page and make requests (`week/weeks/`), `week/SHELF.md`, `decisions/LOG.md` (checkpoint line) |
| alarm check | Host | every hour, 07:00–23:00 | alarm records |
| pings (`jobs/pings.md`) | Host | 10:00 and 20:00 | the ping, in `reports/outbox.csv`; the ledger and event state (`ledger.py apply-events`) |
| `change-notice.md` | Host | whenever the agent changes a page, belief, score, slot or topic | `reports/outbox.csv` and `reports/CHANGES.md`, through `outbox.py` |
| `questions.md` | Host | whenever the founder asks | `decisions/LOG.md`, a pull request for a decision, the outbox |
| `readings.md`, `graph.md` | Host | Mon and Thu, after the computer's 10:30 reading arrives | ledger, verdicts (from `data/readings/` and `data/graphs/`) |
| verdicts, early read | Host | after the pull that makes them due | `learning/verdicts/`, `learning/PLAYBOOK.md`, `viewer/EVIDENCE.md`, the ledger |
| `nightly.md` | Host | 22:00 | `reports/daily/` |
| `weekly.md` | Host | Monday 09:00 | `learning/weekly/`, `week/weeks/`, `reports/weekly/`, `viewer/GROUP_REELS.md`, `learning/PLAYBOOK.md` (new guesses), proposals as pull requests |
| `monthly.md` | Host | month end | `learning/monthly/`, `topics/SOURCES.md` (the source scorecard), `data/graph_checks.csv` (the graph re-check; made by its first run), `reports/daily/` (the roll-up only), one alarm in the outbox, proposals as pull requests |
| `scouting.md` | Host | Monday 21:00 | `visuals/IDEAS.md`, swatch make requests on the week page |
| `making.md` | Computer | each hour 10:30–17:30 while it is on (local runner) | `reels/scripts/<film>/`, events |
| the desk (`local/approval.md`) | Computer | when the founder opens it | one event per answer, **pushed at once** |
| `posting.md` | Computer | each hour 10:30–17:30 while it is on | events |
| `cleanup.md` | Computer | 17:30 while it is on | events |
| the local runner (`local/RUNNER.md`) | Computer | each hour 10:30–17:30 while it is on (a Claude desktop scheduled task, which also emails the watcher's alarms) | nothing: its log, state and mail queue stay in `studio/runner/`; the jobs it starts push their own |
| insights reading (`local/hand-reading.md`) | Computer | Mon and Thu 10:30 | new files in `data/readings/` and `data/graphs/` only; the host's next run copies them into the ledger |

**A day the host was down** (case R57, REQ-107): at its next run the host catches up, and marks it late. `nightly.md` writes the missed day's update first ("late: written on <day>, the host was down on <day>"); `_tools/due.py` shows each check that came a day late, and `verdict.md` and `early-read.md` mark it so. Nothing is guessed: no number is made up for the missed day. The outside watcher has already told the founder by email (no push by 10:00; no nightly update by 23:30).

**The pause switch and the spending limit** (cases R59, R64): every hosted AI job asks `_tools/gate.py` first (`_tools/host_run.sh`). With a `PAUSE` file in the folder, or this month's spending at the limit, only the pull, the alarm check, the chat link and the nightly update run; a job that is stopped leaves one plain note for the nightly update.

## 2. Who writes what

- **The host is the only writer** of the ledger, `week/` (week pages and shelf), `topics/BANK.md`, `topics/TRENDING.md`, `learning/`, `reports/`, `viewer/EVIDENCE.md`, `viewer/GROUP_REELS.md`, `topics/CALENDAR_CHECKS.md` and `scoreboard/NOW.md`.
- **The computer writes only:** new files in `data/events/`; new files in `data/readings/` and `data/graphs/` (the insights reading); and `reels/scripts/<film>/` (the host never writes there).
- **The hook refuses** a commit on the computer, to `main`, that touches anything else (the machine is named once in each clone: `git config pkb.machine computer`, or `host`). Every local job starts with `_tools/local_pull.py`, which stops if the hooks are off and pulls without losing his own uncommitted edits.
- **The founder's own changes, and build sessions like the one that built this folder,** go on a branch as a pull request. The hook allows any file on a branch. Nothing on the branch counts until the founder types `YES PR<n>` at the desk; `desk.py` then merges it at once, on his computer, with his own GitHub login (the host's identity can never merge). `NO PR<n>` closes it.

## 3. Rule pages

These change only by pull request, approved by the founder at the desk: `AGENTS.md`, every `CONTEXT.md`, `scoreboard/GOAL.md`, `viewer/VIEWER.md`, `viewer/SENDING.md`, `viewer/TEST_GROUPS.md`, `topics/RULES.md`, `topics/SOURCES.md` (its rules section), `topics/CALENDAR.md`, `reels/RECIPE.md`, `reels/TAGS.md`, `reels/FACTS.md`, `reels/MAKING.md`, `reels/PACKAGING.md`, `visuals/SHOW.md`, `visuals/TESTS.md`, every `SKILL.md`, `week/PLAN.md`, `week/SWAP.md`, `week/PROFILE.md`, `learning/STATUS_RULES.md`, `learning/BUDGET.md`, `data/COLUMNS.md`, `agent/` and `_tools/`.

A rule page holds no data the agent changes every day: the current slot split lives on the week page, the belief rows in `learning/PLAYBOOK.md` the evidence rows in `viewer/EVIDENCE.md` (the verdict job's), the test groups' rows in `viewer/GROUP_REELS.md` (the weekly job's) and the January date checks in `topics/CALENDAR_CHECKS.md` (the daily job's) are data, while their status rules live in `learning/STATUS_RULES.md` (to split out of `PLAYBOOK.md`).

**Enforcement, as it stands** (review 7, R7-19): the founder's GitHub plan has no branch protection (it needs GitHub Pro), and the host's key is the founder's own, so GitHub itself cannot stop the host. Instead: on the host, the pre-commit hook refuses a commit that changes a rule page on any branch but `rule-change/...` or `held/...`, the pre-push hook refuses a push that carries one (`_tools/rule_pages.py --pre-push`), and `host_run.sh` keeps a leftover rule page out of the working branch's commit. Each morning `_tools/rule_pages.py --audit` lists every commit the host made in the last day that changed a rule page without coming through a merged pull request, and raises one alarm by email; a commit Claude has already acknowledged as handled (an `audit_ack` event written on the computer, section 4) is listed as acknowledged and not alarmed. Real protection (GitHub Pro with branch protection, or a separate GitHub identity for the host with no merge right) needs the founder: open in `decisions/LOG.md`.

## 4. Event files

One file per action, never edited or deleted after it is written (on the host the hooks and `_tools/job_guard.py` refuse a commit or push that changes or deletes one, or adds a founder answer or an event that says `computer`; review 9, R9-01): `data/events/<YYYY-MM-DD>T<HHMMSS>_<machine>_<type>_<film>_<4 random letters>.json`, India time. The name is its ID.

| Field | Meaning |
|---|---|
| `id` | The file name |
| `type` | `made`, `yes`, `no`, `change`, `void`, `scheduled`, `unscheduled`, `deleted`, `failed`, `away`, `founder_note`, `rule_yes`, `list_yes`, `draft_yes` (the founder's DRAFT for an old booked reel), `listed` (the computer's cleanup list waiting for a yes, so the host's ping names it), `old_folder` (the computer saw the old reel folder change: `_tools/old_folder.py`), `audit_ack` (Claude on the computer marks a host commit the morning rule audit names as already handled, naming each commit and why: `_tools/events.py audit-ack`; the audit lists it as acknowledged, never silently, and an ack from the host never counts) |
| `film` | The reel (or the pull request number for `rule_yes`) |
| `at` | India time of the action |
| `machine` | `computer` or `host` |
| `by` | For a founder answer: `desk.py` (typed at the desk) or `chat` (his own message in his Claude chat, recorded by `_tools/answer.py`), both written on `machine` `computer`; `whatsapp` (written on the `host`) counts only once a WhatsApp gateway exists (`events.WHATSAPP_GATEWAY`, off). Any other origin is ignored and reported, and a host job that adds a founder answer is refused by `_tools/job_guard.py` (founder, 23 Dec 2026; review 8, R8-01). Else the job's name |
| `words` | The founder's exact typed words (desk events) |
| `cut_fp`, `caption_fp`, `cover_fp` | SHA-256 of the exact upload file, the caption text and the cover image |
| `detail` | Anything else (for example the slot, the error) |

**Applying events.** At the start of each run the host applies new events oldest first (by `at`, then `id`), and records each applied `id` in `data/events/APPLIED.csv` (made by its first run). An event already listed there is skipped, so applying twice changes nothing. **A yes for a follow-up or a trending reel is placed at once:** the hourly alarm check that first sees it starts the agent on `agent/jobs/daily.md` step 6 alone, which applies the events and chooses the slot by `week/SWAP.md` from the yes's own time, so the reel does not wait for the next 08:30 daily run.

**When events disagree:** a later `no`, `change` or `void` cancels an earlier `yes` for the same film; a `yes` counts only if its fingerprints match the film's latest `made` event; two `yes` events for the same cut count once. An event for a film the host does not know yet is held and reported, not dropped.
