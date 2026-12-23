# Review 9: the open stories, round 3

Last updated: 23 Dec 2026 · first version

Independent reviewer, read only. Nothing in the project was edited except this page. Scope:
1. Each round-2 MUST (R8-01 to R8-07), and each round-1 MUST that round 2 called not fixed or partly fixed, checked against the code and data, not the fix notes.
2. Every story whose trace status is not "passed".
3. Spot checks of passed stories the fixes touched: the founder-answer rules (`events.founder_origin`, `answer.py`, `job_guard.py`, posting, cleanup).

All runs went into `C:/Users/vaibh/AppData/Local/Temp/claude/s/286799173359/scratchpad/rev9/`. On the real folder I only read:
- `bank.py check`, `cleanup.py shelf` and `list`, `due.py`, `week_page.py check`;
- `rule_pages.py --audit` for 24 Dec 08:00;
- `local_runner.decide` and `waiting_to_post`, imported, not run.

`build_scoreboard` ran on a `git archive` copy. Forgery and deletion tests ran on made-up event folders and on a copy of run_desk's R102 world.

HEAD moved while I worked: 5dc2f45, then 811a563 (17:27, `GROUP_REELS.md`), then ef4c96f. The runners straddle that move. `git status` was clean before and after.

## Runs

| Runner | Result |
|---|---|
| `run_units.py` | 43 of 44. U-A1 fails on the real `NOW.md` (R9-13) |
| `run_auto.py` | 28 of 28 |
| `run_posting.py` | 54 of 54 |
| `run_desk.py` | 39 of 39 |
| `run_safety.py` | 61 of 61 (R92 11, R93 8, R96 14, U-B2 7, U-L1 8, U-O14 5, U-O8 8) |
| `run_messages.py` | 16 of 16 |
| `harness/selftest.py` | 39 of 39 |
| `check_tests.py`, `check_sync.py`, `check_folder.py` | pass |

## Counts

- **Open stories: 46.**
  - Failing: A1.
  - Blocked: F2.
  - Stale: S12 (R92's result has an old hash).
  - Not run: O9, O11, O12, Z4, Z8.
  - Partly: the other 38.
- **Round-2 MUSTs (7):** fixed 5 (R8-02, 03, 05, 06, 07); partly 2 (R8-01, R8-04).
- **Round-1 MUSTs still open after round 2 (8):** fixed 5 (R7-09, 21, 25, 30, 32); partly 3 (R7-19, 33, 35). What is left of those three is mostly the founder's.
- **New findings: 15.** 4 MUST, 9 SHOULD, 2 NIT.

---

## Earlier MUSTs: are they really fixed?

| ID | Verdict | What I found in the code and data |
|---|---|---|
| R8-01 | **partly** | Done:<br>- `founder_origin` is used by `state`, `draft_yes`, posting, cleanup and the runner.<br>- `answer.py --by whatsapp` is refused.<br>- R102 passes 7 of 7, and R89 plants `chat`-on-host and `whatsapp` events.<br>- P2, P13, N4, REQ-86 and REQ-121 are reworded.<br>The host can still forge or erase a founder answer, and I proved both: see R9-01. |
| R8-02 | fixed | `!agent/SECRETS.md` is in `.gitignore`, the page is committed (43d2144), U-O14 passes 5 of 5, and `run_safety` no longer crashes. Left over: REQ-63, REQ-78 and the missing-path check (R9-11). |
| R8-03 | fixed (tooling) | `cleanup.py shelf` prints 3 COPY lines on the real studio and exits 1. `list` offers `studio/work/S193` to `S195` (2,551.9 MB) for his yes, and U-O8 passes 8 of 8. The real copies stay until he says yes. New side effect: R9-07. |
| R8-04 | **partly** | Fixed for `VIEWER.md`: `viewer/EVIDENCE.md` exists, the hooks accept it, and U-B2 passes through them. The same collision remains in two jobs:<br>- the weekly job, still told to write `TEST_GROUPS.md` (R9-03);<br>- the daily job, which writes `topics/CALENDAR.md` (R9-04). |
| R8-05 | fixed (differently) | The audit now looks only at the host's own commits; the founder allowed this (LOG, 23 Dec). For 24 Dec 08:00 it names 0 commits on `origin/main` and 3 on the host's branch (R9-09). |
| R8-06 / R7-21 | fixed | R98 was rewritten to what happened, and LOG records S193 to S195 as approved shelf reels. Its two live lines wait for the host's 24 Dec runs. |
| R8-07 | fixed | `bank.made_topics` uses ledger rows, or a `made` event plus `tags.json`. `rank` moves made topics to "## Made", and `check` fails while one is still ranked. R01 has 4 lines, and the sandbox only lays down history. On the real bank today, `bank.py check --today 2026-12-23` prints 4 FAILs: TB-04, TB-05 and TB-01 still ranked, and TB-07 above TB-10. The host's next daily run should clear them. R7-05 (S116) is still open (R9-12). |
| R7-09 | fixed | There is one deadline (`due.deadline`). `week_page.py check` names W52's 09:23 against 25 Dec 08:00. Still open, for the founder or live: DRAFT S035g, or the lapse. |
| R7-19 | **partly** | S12 still says "the host … cannot merge". The host's key has "Pull requests read and write" (`HOSTING.md`), so it can merge. R92 still has an [auto] line, "the host's identity cannot merge", tested only against a stand-in (R9-10). |
| R7-25 | fixed | R99's Needs line names the watched run. |
| R7-30 | fixed (tooling) | As R8-03. |
| R7-32 | fixed | As R8-02. |
| R7-33 | partly | R93 passes 8 of 8 and O16 is reworded. The task and the start hook need his yes. |
| R7-35 | **partly** | Done: the watcher checks all three silences, and the alarms go into the mail queue. Not done:<br>- The task is not created (his yes).<br>- The design cannot meet X1 as written (R9-08). |

---

## New findings

### P, N · The founder's answers, approval, posting

**R9-01 · MUST · P2, P13, N4 (R8-01 not fully fixed); `_tools/job_guard.py`, `_tools/hooks/pre-commit`, `pre-push`, `_tools/events.py` `founder_origin`.** A founder answer can still be erased, or forged, on the host. Checked on made-up event folders:
- **Deletion and edits are not refused.** `job_guard.py` checks only files that exist, and `data/events/` is SHARED.
  - A host job that deletes the founder's `no` passed with "ok: 1 changed files".
  - So did one that rewrote a `made` event.
  - With the `no` gone, `events.state` counts his earlier yes again ("no deleted: True"). Posting would then schedule a reel he refused.
- **`machine` is only a field the writer fills in.** A yes written as `machine: computer, by: chat` counts, and nothing is listed as ignored.
- **Only the wrapper's `job_guard.py` stops such a yes.** The host's AI runs with `--yolo` and holds the push key. The hooks check only rule pages and secrets. So a `git commit && git push` the AI makes itself is never checked for founder events.

**Fix:**
- `job_guard.py` refuses any deleted or changed file already under `data/events/` (events are never edited), and any new event whose name or `machine` says `computer`.
- Run the same event check in the host's pre-commit and pre-push hooks (`pkb.machine host`).
- Add both attacks to R89 and R102.

**R9-02 · MUST · O16, P6, R93; `_tools/local_runner.py` `waiting_to_post`, `agent/local/RUNNER.md`, `agent/local/posting.md`.**
- **It would start posting every hour, for nothing.** `waiting_to_post` counts any film whose last event is a yes with no `scheduled` event. It does not check for a slot. Today `decide` for 24 Dec 10:30 returns posting due for "S193, S194, S195". These are shelf reels with no slot, so once the task exists, posting would start at every hourly run indefinitely.
- **The posting it starts is unattended.** It is a `claude -p` run of `posting.md`. But the only adapter is "Claude in Chrome … with the founder watching" (`posting.md` "The live run", LOG, 23 Dec). An unattended run would act in his logged-in Business Suite with no one watching.

**Fix:**
- Start posting only for films in `posting.py plan`'s schedule or unschedule list.
- Until a programme adapter exists, have the runner leave a desk note and an email saying "a watched posting run is due" instead of starting `posting.md`.
- Add a line to R93.

**R9-05 · SHOULD · P2, R102; `_tools/answer.py`.** `answer.py` never checks that the recorded line is in the founder's words. On a copy of the R102 world, `--words "theek hai, jo tumhe sahi lage" "YES T010"` was recorded as a yes (exit 0). P2 says "ok … counts as nothing". **Fix:** refuse unless the line (case-insensitive) is in `--words`, and add it to R102.

**R9-06 · SHOULD · O16, P6, P9 (supersedes R8-21); `_tools/posting.py` `hours_ok` (FIRST 10:30, LAST 18:00), used by `record`.** A posting run may start at 17:30 and finish later (O16, LOG 23 Dec). But `posting.py record` refuses any step from 18:00. So a reel scheduled in Business Suite at 18:05 gets no `scheduled` event, and the next plan offers it again. **Fix:** let `record` accept a step of a run that started in hours (pass the run's start, or read the runner's lock), and test it at 18:10.

**R9-07 · SHOULD · O8, M3; `_tools/cleanup.py` `plan` (leftovers) and `desk_yes` (standing).** The new leftover listing deletes `studio/work/<film>/` of a reel not yet posted. That folder holds the full-size renders. A `YES STANDING CLEANUP` would delete them with no fresh yes, though whether a master is kept is still the founder's call (LOG). **Fix:** leftovers of a reel not yet live need a dated list yes, never the standing yes, until he decides.

### B, I, W · Rule pages a job still writes (same collision as R8-04)

**R9-03 · MUST · I1, B4, B2 (passed), R09; `agent/jobs/weekly.md` step 2, `tests/cases/rehearsal.md` R09.** The 811a563 and ef4c96f fix changed weekly's Writes line to `viewer/GROUP_REELS.md`. Two places still say the opposite:
- **Step 2.** It still says every Manoj or Sonu reel "is added … under its group in `viewer/TEST_GROUPS.md`".
- **R09.** Its third line still expects the evidence in `TEST_GROUPS.md`.

An agent that follows step 2 writes a file that is not on its Writes list. `job_guard.py` then holds the whole Monday review; failing that, the rule-page path moves the page aside. **Fix:**
- Point step 2 and R09 at `GROUP_REELS.md`.
- Re-run R09's line, and U-B2's group-reels line through the hooks.

**R9-04 · MUST · W5 (passed), R81; `agent/jobs/daily.md` step 4 and Writes, `agent/SYNC.md` section 3.**
- **The collision.** The daily job writes "the `## Checked <year>` section of `topics/CALENDAR.md`". But `CALENDAR.md` is on the rule list with no section exception: `rule_pages.py` lists it, unlike `SOURCES.md`, which is excluded "(its rules section)".
- **What happens.** On the first daily run of January (1 Jan 2027), the yearly check is put on a `rule-change/` branch. He is pinged that "a page of the rules was changed", and the check is not live.
- **Test gap.** R81 never runs through the hooks.

**Fix:**
- Move the checks to a data page (for example `topics/CALENDAR_CHECKS.md`), or mark `CALENDAR.md` as rules-section-only the way `SOURCES.md` is.
- Add a hooks line to R81.

### S, X · Sync, the audit, alarms

**R9-08 · SHOULD · X1, X15, REQ-103a; `agent/local/RUNNER.md`, `local_runner.py` watch.**
- **X1 cannot pass as written.** It promises an email "by 23:45 (no nightly update by 23:30)". The runner starts only from 10:30 to 17:30, so a missed nightly is seen at 10:30 the next day.
- **REQ-103a describes another design.** It still says "checked by a GitHub Action, outside the host".
- **The watcher stops with the computer.** With the computer off, nothing watches the host.

**Fix:** reword X1 and REQ-103a to what the runner does, and get the founder's yes to the gap. Otherwise, add an evening watch-only start (for example a second task at 23:45 that runs only `--watch-only` and the mail step).

**R9-09 · SHOULD · S12, X-alarms; `_tools/rule_pages.py --audit` in the host's 08:00 run.** The read-only audit for 24 Dec 08:00 on `phase-a-desk-outbox-cases` (the host's branch) names three commits:
- d1f21e9c and aead18b1: the verdict job writing `VIEWER.md`;
- d54e7518: the "undo the first live morning" commit.

None of them is in `reports/outbox.csv`, so tomorrow's first email is an ALARM about something already handled (LOG 23 Dec; the evidence moved to `EVIDENCE.md`). It asks him to say whether to keep each change. **Fix:** before 08:00, add an outbox line naming the three commits and saying they were handled (the audit then skips them). Or put that answer in tonight's nightly update.

**R9-10 · SHOULD · S12, N2 (R7-19); R92, `tests/STORIES.md` S12, `PRD.md` REQ-126.**
- **R92 shows as stale.** Its result was recorded with hash 51e9e4bafda9, from before 69c0915 changed the case (17:07). It passes 11 of 11 on today's code: record it again.
- **S12 is still untrue.** It still says the host "cannot merge", and R92's [auto] line still tests that only against the harness's stand-in. The host's key can merge.

**Fix:** re-record R92. Reword S12 to "the host's merges are audited each morning; real protection is the founder's (GitHub Pro or a key without pull-request write)". Turn R92's merge line into [read].

### O, A, docs · Leftovers

**R9-11 · SHOULD · O14, O10, N2 (R8-02's other two bullets).**
- **The requirements are unchanged.** REQ-63 still says "no email login is stored anywhere", but the host holds `SMTP_APP_PASSWORD` (`agent/SECRETS.md`). REQ-78 still lists "the WhatsApp link" and not the SMTP or Sarvam keys.
- **The folder check does not catch a missing path.** `check_folder.py` does not fail on a backticked path that does not exist. `data/events/APPLIED.csv` and `data/graph_checks.csv` are still named in `agent/SYNC.md`, `data/CONTEXT.md`, `monthly.md` and others, and neither exists.

**Fix:**
- Rewrite REQ-63 and REQ-78 from `SECRETS.md`.
- Add the missing-path check, or mark such files as "made by the first run".

**R9-12 · SHOULD · round-2 SHOULDs not done (R8-16, R8-17).**
- **Wording.** Still stale:
  - REQ-60 (nightly "sent on WhatsApp") and REQ-61;
  - REQ-85 / P8 ("stands in for the AI label");
  - K3 ("nothing changes before I say `YES PR<n>` at the desk", though chat now counts);
  - O11 and X15, not marked deferred until WhatsApp.
- **R7-16, J4.** The live `CHANGES.md` is still out of order (09:25, 09:45, then 03:18), with an empty "before" on the 09:25 line. Neither an order check nor a before/after check exists.
- **R7-05.** `data/old_booked.csv` has S116 "CTC vs in-hand pay" booked for 28 Dec 18:00. S194 (TB-05, "CTC 12 lakh, haath mein itna kam?") is the same topic and is now an approved shelf reel. `week_page.py compare` offers approved shelf reels for archived slots, yet the repeat filter does not know booked reels.
- **R7-40, Z4.** R86 still names no command for the bank, playbook, week and shelf checks, and has no planted fault, so it cannot fail.
- **R7-12, R7-18, R7-27 to R7-29, R7-31:** as round 2 said.

**Fix:** as round 2 said, one pass each. For R7-05, add the booked reels' topics to the repeat check, then run it on S194 against S116.

**R9-13 · SHOULD · A1 / U-A1 (R8-12).** Still failing:
- `build_scoreboard` on a copy of HEAD gives 0.22 and 0.23 follows per 1,000. The real `NOW.md` shows 0.25 and 0.26.
- `NOW.md` was last committed at 08:01, and the ledger at 10:07 (`host: agent pings`). That run was before the rebuild-after-agent fix.

**Fix:** re-run U-A1 after tonight's 20:00 pings or 22:00 nightly. If `NOW.md` still differs, it is a `host_run.sh` bug.

**R9-14 · NIT · J3; `reports/CHANGES.md` 23 Dec 09:25 row.** Its cause still reads "3x usual 1,528", the 48-hour usual. `due.py` now compares S182 at 86 hours (1,484; 3.1 times). **Fix:** the next notice that touches the S182 request states the late-read comparison.

**R9-15 · NIT · C1; `_tools/bank.py` `made_topics`.** It takes any `made` event as making a topic, whatever its origin. A host-written `made` event would take a topic out of the ranking. **Fix:** count only `made` events written on the computer (the same rule as R9-01).

---

## Closable now on made-up data

- **P2, P13, N4:**
  - R9-01's two attacks in R89 and R102 (a deleted `no`; a self-committed `machine: computer` yes) and the event check in the host hooks;
  - R9-05's words check;
  - R102's [read] `YES LIST <date>` from chat. `answer.py` and the desk alone settle it; only `YES PR<n>`'s merge needs his GitHub login.
- **O16, P6:** R9-02 (the runner starts posting only for a planned slot, never the unattended browser run) and R9-06 (`record` after 18:00), as R93 lines.
- **B2, I1, B4:** R09 and weekly step 2 pointed at `GROUP_REELS.md`, then R09's line re-run (R9-03).
- **W5:** R81 through the host hooks after R9-04.
- **S12, N2:** R92 re-recorded (R9-10).
- **A2, C1, C6, D3, J1, J2, F1 (scripted part):** R01's agent days (daily, nightly, weekly) in `agent_sandbox.py`, as rounds 1 and 2 said.
- **H1, J3:** R02's [read] line.
- **E6:** R87's [read] make-request line.
- **I3:** U-I3's monthly page.
- **J4:** the order and before/after checks.
- **Z4:** R86 with named commands and a planted fault.
- **S4, S6, S8, S10, X11:** the sandbox nightly and weekly lines of R90, R52 and R54.
- **W3:** R79's posting half (stand-in adapter).
- **F2:** the 2-second part from `fixtures/graphs/`.

## Needs the live system

- **Z9, P1, P8:** R98's two live lines, after the host's 24 Dec 08:00 (rows) and 08:30 (bank) runs on the PR 1 branch.
- **C1:** the real bank's 4 FAILs gone after the daily `bank.py rank`.
- **W3, E6:** R101, after the host's 24 Dec `week_page.py build` (W53, deadline 25 Dec 08:00). Then the S182 follow-up by 25 Dec 08:00, or its lapse recorded.
- **A1:** U-A1 after tonight's agent runs (R9-13).
- **F1:** three host mornings.
- **O8:** the real `studio/work/S193` to `S195` cleared after his yes.
- **O9, O12:** the host rebuild, and the after-a-week memory read.
- **Z8, P6, J6, P2:** R99, the test week, with one watched live posting run.

## Needs the founder

- **O16, X1, X15:** his yes to the runner's Claude scheduled task (after R9-02) and to the desk start hook. Also whether a next-morning alarm for a missed nightly is acceptable (R9-08).
- **S12, N2:** real protection: GitHub Pro with branch protection, or a key without pull-request write.
- **Z2, Z5, Z6:** the switch day and which old jobs go off:
  - "PKB daily numbers" is still on (24 Dec 09:15);
  - `pkb-instagram-read` (Mon and Thu 10:30) is today the only reading;
  - the way back, tested once.
- **Z8:** the first test-week day.
- **E6:** DRAFT S035g for S182's follow-up, or let it lapse.
- **O8, R9-07:** whether a full-size master is kept until a reel is live; and his yes or no to the 2.55 GB leftover list.
- **F2:** three real reels read by hand.
- **L1:** the three root lines of `AGENTS.md`.
- **J4:** whether a withdrawal is a notice.
- **O14:** a read of the host's `.env`.
- **O11, X15:** when WhatsApp is set up, and with it the WhatsApp gateway that writes its own events (never the host's AI).
