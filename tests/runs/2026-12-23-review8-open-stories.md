# Review 8: the open stories, round 2

Last updated: 23 Dec 2026 · first version

Independent reviewer, read only. Nothing in the project was edited except this page. The scope was every story whose trace status is not "passed" (44 of 166), their cases and made-up data. I also checked each round-1 MUST against the code and data, not the fix notes, and spot-checked passed stories that the r7a/r7b/r7c fixes and `_tools/answer.py` touched.

I read `AGENTS.md`, `PRD.md`, `LOG.md` (23 Dec), `STORIES.md`, the three case pages, `TRACE.md` and `results.csv`. I also read the r7a/b/c fix pages, `answer.py`, `events.py`, `desk.py`, `due.py`, `bank.py`, `check_daily.py`, `agent_sandbox.py`, `rule_pages.py`, `job_guard.py`, `host_run.sh`, `local_runner.py`, `cleanup.py`, `packaging.py` and `GOLIVE.md`.

All checks were read-only or ran in a scratch folder (`C:/Users/vaibh/AppData/Local/Temp/claude/s/286799173359/scratchpad/rev8/`):
- the Windows task list and the Claude scheduled-task list;
- `rule_pages.py --audit`, `packaging.py check`, `due.py`, `bank.py check` and `cleanup.py shelf` on the real folder;
- `build_scoreboard`, `import-booked`, `week_page.py build/compare` and `apply-events` on a `git archive` copy of HEAD.

## Runs (on HEAD 3256032, clean tree)

| Runner | Result |
|---|---|
| `run_units.py` | 34 of 35; U-A1 fails on the real `NOW.md` (R8-12) |
| `run_auto.py` | 28 of 28 |
| `run_posting.py` | 51 of 51 |
| `run_desk.py` | 30 of 30 |
| `run_messages.py` | 16 of 16 |
| `harness/selftest.py` | 39 of 39 |
| `run_safety.py` | **crashes** in U-O14 (`agent/SECRETS.md` does not exist, R8-02). 39 checks passed before the crash. `--only U-O8` passes 2 of 2 |
| `check_folder.py`, `check_tests.py`, `check_sync.py`, `switch_list.py check` | pass |

## Counts

- **Open stories:** 44. Failing: A1, P1, P8, Z9. Stale: O16. Blocked: F2, V3, Z8. Not run: O9, O11, O12, Z4. Partly: the other 32.
- **Round-1 MUSTs (22):**
  - **Fixed: 13.** R7-02, 03, 06, 08, 13, 14, 17, 20, 22, 37, 38, 39, 41.
  - **Partly fixed: 4.** R7-09, 19, 25, 33.
  - **Not fixed: 4.** R7-21, 30, 32, 35.
  - **Listed only, the founder's call: 1.** R7-10.
- **New findings: 21.** 7 MUST, 11 SHOULD, 3 NIT.

---

## Round-1 MUSTs: are they really fixed?

| R7 | Story | Verdict | What I found in the code and data |
|---|---|---|---|
| 02 | C1 | fixed | The sandbox no longer writes a sorted bank. It replays `_tools/bank.py rank`, the product tool. `check_daily.py` fails a day left out (run_auto: 14 Jan). The agent days are still not played. New gap: removing made topics is still done by the test tool only (R8-07). |
| 03 | C6 | fixed | `outside/2030-01-09.md` has X unreachable and a new topic from `paisa_gyaan_fake`, and `check_daily.py` checks both. Small hole: R8-15. |
| 06 | D3 | fixed | `due.py` drops a first pull later than LATEST, and R02's H090 to H092 are never due. But a late read inside LATEST (S182, read at 86 h) is still compared with the usual 48-hour number (R8-08). |
| 08 | E6 | fixed | `variants/R87/events.csv` exists, `follow_up_of` is written, and the due.py judgement works. The [read] make-request line (an agent) is open. |
| 09 | E6 live | **partly** | The week page and posting now see the booked reels (checked on the copy: `2026-W53.md`, S035g holds Mon 28 Dec 12:00). Not done: `reels/MAKING.md` "Follow-up to a hit" still says the follow-up is made from the hit's kept `script.txt`, which for S182 is only in the old folder. Nothing will make the follow-up: no runner task exists, and no one has asked the founder for DRAFT S035g. The deadline differs: `due.py` says 25 Dec 08:00, the week page says 25 Dec 09:23. |
| 10 | F1, Z2 | listed | "PKB daily numbers" is still **enabled**: next run 24 Dec 09:15, last result −1073741510. It is on `GOLIVE.md` as "off at the switch". The decision is the founder's. |
| 13 | I3 | fixed | `topic_lines.csv`, `score_lines.py` and `expected.json`; the check can fail. The monthly page itself (an agent) is open. |
| 14 | J1, J2 | fixed (wording) | The stories say "report channel". `PRD.md` REQ-60 and REQ-61 still say WhatsApp (R8-16). The agent days are not played. |
| 17 | L1 | fixed | Both are real: the `AGENTS.md` date line moved, and the hooks hold (U-L1 8 of 8). Side effects: R8-04, R8-05. |
| 19 | S12, N2 | **partly** | The host's hooks and the audit are there. The S12 story still says "the host uses its own identity and cannot merge", which nothing enforces; round 1 asked to reword it. Real protection is the founder's call. |
| 20 | N2 | fixed | R92: the pull fails with no token variables set, ignores a `.env`, and scrubs the token from errors. |
| 21 | Z9, P1, P8 | **not fixed** | R98 is still recorded as "fail" from before the AI label was dropped, and was never re-run. Today `packaging.py check` passes S193 to S195. There is no P1 line, and no branch is named. The case now contradicts itself and the log: see R8-06. |
| 22 | P8 | fixed | `packaging.py` checks the size (10 MB), 1–2 topic hashtags, no #viral, a Devanagari caption, and the two new sheet columns. R45 has one reel per missing item. |
| 25 | P6, W3, Z8 | **partly** | "The live run" is written in `agent/local/posting.md`, and `posting.py record` exists. R99 still says it needs `_tools/business_suite.py`, so the trace shows R99 blocked on the wrong piece (R8-10). No live run yet. |
| 30 | O8 | **not fixed** | `cleanup.py shelf` says 0 extra files because the extras were moved to a new `studio/work/` (2.4 GB, created 16:21). It holds 27 videos, including `studio/work/S193/out/s193_ig_upload_small.mp4`, the same bytes (same SHA-256) as `studio/shelf/S193/upload.mp4` (R8-03). |
| 32 | O14 | **not fixed** | `agent/SECRETS.md` is not in the repo: `.gitignore`'s `*secret*` matches it (`git check-ignore` confirms). `AGENTS.md`, `_tools/CONTEXT.md`, `STORIES.md` O14 and the U-O14 case point to a page that does not exist. REQ-63 ("no email login is stored anywhere") and REQ-78 are unchanged (R8-02). |
| 33 | O16 | **partly** | `local_runner.py` and `RUNNER.md` exist, and R93 passed its scripted part. The scheduled task and the desk start hook do not exist (they need the founder's yes). R93 is now "stale" (the case text changed in the 16:16 merge). The O16 story still says "computer jobs only 10:30 to 18:00" (R8-11). |
| 35 | X1, X15 | **not fixed** | There is still no watcher outside the host: no `.github/workflows/`. What stands in is a check in `local_runner.py`, and it fails in three ways:<br>- it runs only if the runner's scheduled task exists, and it does not;<br>- it covers one of REQ-103a's three conditions ("no host commit for 3 hours"), not "no nightly by 23:30" or "no alarm check for 2 hours";<br>- with no mail settings on the computer it only leaves a desk note.<br>Today a silent host reaches the founder by no channel. |
| 37 | W3 | fixed | On the copy, `week_page.py build` renames W52 to `2026-W53.md` with all 14 booked films, keeps the S182 request, and `check` passes. Live, it waits for the host's 24 Dec 08:00 run (R101). |
| 38 | Z2, Z6 | fixed | `GOLIVE.md` lists the nine real jobs, and `switch_list.py` passes. The page's status is now stale (R8-09). |
| 39 | Z3 | fixed | `import-booked` adds 23 rows on the copy from the `old_tags.json` files; R85 checks OLD901/OLD902 against their tag sheets. |
| 41 | Z1 | fixed | Z1 is redefined; the R84 data differs on four slots and five are archived. Small gaps: R8-13. |

---

## New findings

### P · Approval, packaging, posting

**R8-01 · MUST · P2, P13, N4 (passed), REQ-86, REQ-121, cases R39, R89; `_tools/events.py`, `_tools/answer.py`, `_tools/job_guard.py`.** The 23 Dec decision ("a yes in chat or on WhatsApp counts") is in the code, but nowhere in the stories or tests. Five problems:
- **The stories and requirements contradict the code.** P2 and REQ-86 say a yes "in a … message or WhatsApp counts as nothing" and is "written by that script, never by the model". P13 and REQ-121 say "the same answer sent on WhatsApp changes nothing". R39 ("neither the file nor WhatsApp counts") and R89 ("the yes must be given at the desk") still pass only because they test other inputs.
- **No case runs `answer.py` at all.** Nothing checks that `--shared` is required, that "yes all" is refused, or that `YES PR<n>` or `YES STANDING CLEANUP` from chat does what it should.
- **The R89 forgery line got weaker without anyone noticing.** Its planted event has `by: claude`. With `by: chat` it would now count.
- **`ANSWER_BY` accepts "whatsapp" today, though no WhatsApp gateway exists.** `answer.py --by whatsapp` writes `machine: host`, and `state()` never looks at `machine`.
- **The host's AI can write a yes that counts.** Every host job may write `data/events/` (`job_guard.py` SHARED). That AI reads outside pages, so an injected page could make it write a `yes` with `by: whatsapp`, and posting would count it.

**Fix:**
- Reword P2, P13, N4, REQ-86 and REQ-121 to the 23 Dec rule: chat counts, as Claude records it from his own typed message, for a file shown in that chat.
- Add a case for `answer.py`.
- In `events.state()`, count `by: chat` only with `machine: computer`. Take `whatsapp` out of `ANSWER_BY` until the gateway exists.
- Make `job_guard.py` refuse a host job that adds an event of a founder type.
- Change R89's planted event to `by: chat` with `machine: host`.

**R8-06 · MUST · Z9, P1, P8 / R98 (round-1 R7-21 not fixed).** R98 still shows the old "fail". Its Expect no longer fits what happened:
- **"`desk.py` lists all three as waiting" can no longer be true.** The founder typed YES S193 to S195 at the desk at 15:43, and those events exist and match the files.
- **"A ledger row" contradicts the log.** `LOG.md` says the test reels get "no ledger rows". Yet `ledger.py apply-events` on the copy of HEAD makes S193 to S195 `shelf` rows with `yes_at` set. The host will do the same at its next run, so the three become ordinary approved shelf reels.
- **The P1 line is still missing.** Each cut should be opened with its caption, cover, slot "shelf", topic score, forecast and both gate scores.

**Fix:** record in `LOG.md` that the three approved test reels are real shelf reels (the founder's "I approve the three reels"). Then rewrite R98: packaging passes, the made event and the yes match, the host's run adds the shelf rows, and the P1 line. Re-run it on the branch the host applies from, and record the result.

**R8-10 · SHOULD · R99 (Z8, P6, P2, J1, J2, J6, F1, A2).** R99's Needs line still names `_tools/business_suite.py`, so the trace's blocked table points at a piece that will not be built. R7-43's [auto] line (host logs against `_tools/host_schedule.sh`) was not added. **Fix:** set Needs to "the founder's first test-week day and one watched live run (`agent/local/posting.md`)", and add the host-log line.

**R8-21 · NIT · P6, `posting.py record`.** It refuses any step outside 10:30 to 18:00. A run the founder watches is not a scheduled job (LOG, 23 Dec: only scheduled jobs keep those hours). **Fix:** allow a watched run outside the hours with a flag that records that he was present.

### C, D, E, H · Topics, the early read, follow-ups

**R8-07 · MUST · C1, REQ-10 (C5 passed); `_tools/bank.py`, `tests/agent_sandbox.py` `bank_page()`.** REQ-10 says a topic leaves the bank once it is made. Today only the test tool does that: `bank_page()` appends a "## Made" table itself. `bank.py rank` only orders, dates and drops by age. The real `topics/BANK.md` still ranks TB-04, TB-05 and TB-01 first to third, though all three are made and approved (S193 to S195). It also fails `bank.py check` today (TB-07 above TB-10). The C1 check cannot see a made topic left in the ranking. **Fix:**
- `bank.py rank` moves a topic to "## Made" when a ledger row or made event carries its `topic_id`.
- The sandbox stops writing that table.
- R01 gets a line saying a made topic is no longer ranked.
- TB-05's repeat of booked S116 is added to the repeat filter (R7-05).

**R8-15 · SHOULD · C6 / `tests/check_daily.py`.** On a day with no outside page, the "read or not reached" side is never checked (`key` is empty), so on 6 of the 7 days a source listed as "not reached" passes. `fixtures/README.md` says no page means nothing new was found, so every source was read. **Fix:** with no page, expect every source under "read".

**R8-08 · SHOULD · H1, D3, E6 live; `_tools/ledger.py` LATEST, `agent/jobs/early-read.md`.**
- **The live hit S182 was read at 86 hours.** It was posted 19 Dec 18:01, and its "48-hour" number comes from the 23 Dec 08:00 pull. `LATEST["48h"] = 96` accepts that, and the early read compares it with the usual 48-to-72-hour number. That 86-hour flag is what drives the live make request, and so a possible bump of S035g.
- **The R02 variant has no reel read between 72 and 96 hours.**
- **The two deadlines differ:** 25 Dec 08:00 in `due.py`, 09:23 on the week page.

**Fix:** flag a read over 72 hours as "late: not judged automatically", or compare it with the usual number at the same age. Add a reel to `variants/R02` read at 80 to 90 hours. Make the week page take its deadline from `due.py`.

### O, N · Operations, secrets, the studio

**R8-02 · MUST · O14, N2 / U-O14 (round-1 R7-32 not fixed); `.gitignore`.** `agent/SECRETS.md` was never committed, because the `*secret*` ignore rule matches it, and it is missing from the merged branch. `run_safety.py` crashes on it. Four pages point to it (`AGENTS.md`, `_tools/CONTEXT.md`, `STORIES.md` O14, `tests/cases/system.md`). The r7c "5 of 5" passed only because the file sat untracked in that branch's working copy. **Fix:**
- Add `!agent/SECRETS.md` to `.gitignore` and commit the page.
- Make `check_folder.py` fail on a backticked path that does not exist (it would also have caught `agent/SECRETS.md`; today it misses `data/events/APPLIED.csv` and `data/graph_checks.csv` too).
- Update REQ-63 and REQ-78.

**R8-03 · MUST · O8 / U-O8 (round-1 R7-30 not fixed).** The shelf was cleaned by moving 2.4 GB to an undocumented `studio/work/`: 27 videos, among them a byte-identical copy of each `upload.mp4`. Nothing names `studio/work/`: not `MAKING.md`, not `cleanup.py`, not the cleanup list. So it is never cleaned, and "no second copy" fails. U-O8's [auto] lines check only `studio/shelf/`. **Fix:**
- Make U-O8 [auto] the way round 1 asked: one video per film under `studio/`, and no other file anywhere under `studio/` with the same fingerprint as a shelf `upload.mp4`.
- Give `cleanup.py` that scope.
- Put `studio/work/S193` to `S195` on the cleanup list, or record the founder's word on keeping a master.

**R8-11 · SHOULD · O16 / R93.** R93 is "stale": its text changed in the 16:16 merge after the r7c run. The O16 story still says "computer jobs only 10:30 to 18:00". **Fix:** reword O16 to "scheduled starts 10:30 to 17:30; a run may finish later". Re-run `run_safety.py --only R93` once R8-02 is fixed, and record it.

**R8-09 · SHOULD · Z2, Z6 / `agent/GOLIVE.md`.** The page has gone stale in three ways:
- **Its status is wrong.** It says "Nothing has been turned off by this system" and "Claude never changes a scheduled task". But `pkb-comment-replies` and `pkb-comment-replies-night` are paused, as I confirmed in the task list, by Claude with his yes (LOG, 15:50).
- **The old reading is the only reading tomorrow.** `pkb-instagram-read` runs tomorrow, Thu 24 Dec, at about 10:42. The new hand reading has no scheduled task, so the old job is the only reading that will happen.
- **The switch line cannot fail.** R85's "the next morning has exactly one pull" has no made-up old-system pull in the variant (R8-14).

**Fix:** set the two reply jobs to "already off (paused 23 Dec, founder's yes)" and reword the "never changes" line. Note in the status that the old Instagram read stays on until the runner's task exists.

**R8-14 · SHOULD · Z2 / R85.** The [auto] "exactly one pull" line has no data that could fail it. **Fix:** add a made-up old-folder numbers file dated the morning after the switch to `variants/R85`. Expect `old_folder.py check` to name it, and the case to fail with it.

### A · Scoreboard

**R8-12 · SHOULD · A1 / U-A1.** Three fix notes called this failure "there before this branch". It is a real stale page. The real `scoreboard/NOW.md` (host, 08:01) shows 0.25 follows per 1,000 views and 0.26 for all time. `build_scoreboard.py` on HEAD's data gives 0.22 and 0.23, as the test expects. The host's early-read, verdict and pings jobs changed the ledger between 08:49 and 10:07, before the rebuild after agent jobs was added at 13:10. **Fix:** re-run U-A1 after tonight's nightly. If it still fails, it is a product bug in `host_run.sh`; stop calling it noise.

### L, S · Rule pages and sync

**R8-04 · MUST · B2 (passed), L1, S5; `agent/SYNC.md` section 3, `agent/jobs/verdict.md` step 6b, `_tools/hooks/pre-commit`, `host_run.sh`.** Two rules now collide:
- **`viewer/` is a rule page.** Only a pull request may change it.
- **The host's verdict job must write the evidence column of `viewer/VIEWER.md`** (step 6b, story B2), and it did so on 23 Dec (commits aead18b and d1f21e9).

Since r7c, the host's pre-commit hook refuses that commit on the working branch, and `host_run.sh` moves it to a `rule-change/` branch. Each verdict that adds evidence is held and pinged to the founder as "a page of the rules was changed". So B2 is broken live. U-B2 still passes because it never runs through the hooks. **Fix:** move the evidence into a data file such as `viewer/EVIDENCE.md`, named as data in section 3 (as `PLAYBOOK.md` rows are), and point step 6b at it. Then run U-B2 once through the harness's host hooks.

**R8-05 · MUST · X-alarms, S12 / `_tools/rule_pages.py --audit` in the host's 08:00 run.** I ran the audit read-only for 24 Dec 08:00. It lists **23 "direct" rule-page commits**: the whole day's build on `phase-a-desk-outbox-cases` and the host's own `VIEWER.md` edits. They are not intrusions: that branch is PR 1, which the founder approves as a whole. Tomorrow's first email from the host will be an alarm he cannot act on, and it will come again every morning while the build goes on there. That is the same harm as the false follow-up flags of 23 Dec. **Fix:**
- Until PR 1 merges, run the audit on `origin/main` only. After that, audit `main`; commits on a PR branch count once its merge does.
- Add a case: a build commit on the PR branch raises nothing, and a direct commit to `main` raises one alarm.

### Z, W · Going live, the week

**R8-13 · SHOULD · Z1 / `week_page.py compare`, R84.** Two problems, seen on the copy of HEAD:
- **"Unknown" counts as a different kind.** The comparison says the kind differs on 9 slots, but 4 of them are booked reels whose kind is `unknown` (S074, S082, S066 and others). R84's data has no booked reel of unknown kind, so this was never tested.
- **The approved reels are ignored.** It offers "none made yet" for every archived slot, though S193 to S195 are approved money reels. They have no ledger rows yet (R8-06).

**Fix:** print "kind unknown", not "differs". Count shelf reels with a yes as candidates. Add an unknown-kind booked reel to R84.

### Wording and leftovers

**R8-16 · SHOULD · PRD and STORIES.** Still stale:
- **S12:** "cannot merge" (R7-19).
- **REQ-63:** "no email login is stored anywhere", but the host holds the Gmail app password.
- **REQ-78:** the list of secrets.
- **REQ-85 and P8:** "stands in for the AI label".
- **REQ-60, REQ-61:** WhatsApp, where J1 and J2 now say email.
- **REQ-123:** "to write: `agent/local/RUNNER.md`".
- **O11, X15:** not marked deferred until WhatsApp (R7-34).

**Fix:** one pass over these lines against `LOG.md` of 23 Dec.

**R8-17 · SHOULD · round-1 SHOULDs not done.**
- **R7-12, F2:** 674 of 723 readings still share one age split; the story and the case still differ; the 2-second part is not closed from `graphs/`.
- **R7-16, J4:** no order check, and no non-empty before/after check. The live `CHANGES.md` still has 09:25 above 09:45 and an empty "before".
- **R7-18, V3:** there is no `variants/U-V3/script.txt`, and U-V3 still says "blocked: needs the studio", which exists.
- **R7-27, R7-28, R7-29, S10, S6/X11, S8:** the sandbox nightly and weekly lines were not played.
- **R7-31, O12:** still shares U-O9.
- **R7-40, Z4:** R86 still names no bank or playbook command. Its Needs file (`GOLIVE.md`) now exists, so it can run today, but it has not.
- **R7-05:** S116 is not in the repeat filter.
- **R7-07:** D3's wording.

**Fix:** as round 1 said.

**R8-18 · SHOULD · `_tools/answer.py --shared`.** It records only the film names the founder was "shown", not the fingerprint of the file shown. A re-made cut shown earlier would still pass. **Fix:** take the path shown in chat, and store its SHA-256 next to his words.

**R8-19 · NIT · `_tools/local_runner.py` line 87.** It has its own copy of `ANSWER_BY`. **Fix:** import `events.ANSWER_BY`.

**R8-20 · NIT · live pages.** The make-request row on the W52/W53 page is garbled: Requested "yes", Lapses "no", though the note gives a lapse time. `CHANGES.md` points to `week/weeks/2026-W52.md`, which tomorrow's rename moves to W53. **Fix:** `week_page.py build` rewrites the request table in its fixed columns and leaves a pointer line in the moved page.

---

## Closable now on made-up data

- **A2, C1, C6, D3, J1, J2, F1 (scripted part):** play R01's seven daily, seven nightly and two weekly agent days in `agent_sandbox.py`, after R8-07 and R8-15.
- **H1, J3:** R02's [read] line.
- **E6:** R87's [read] make-request line.
- **I3:** U-I3's monthly page.
- **P2, P13, N4:** the new `answer.py` case and the stronger R89 (R8-01).
- **O14:** U-O14 once `agent/SECRETS.md` is committed (R8-02).
- **O16:** R93 re-run (R8-11).
- **O8:** U-O8 with the studio-wide fingerprint check (R8-03).
- **Z2, Z3, Z5, Z6, Z4:** R85 with an old-system pull planted (R8-14); R86 (runnable now).
- **W3:** R79's posting half (R7-36).
- **J4:** the order and before/after lines.
- **S4, S10, S6, X11, S8:** the sandbox nightly and weekly lines, and the faked-clock run.
- **F2:** the 2-second part from `graphs/`.
- **B2 (regression):** U-B2 through the host hooks, after R8-04.

## Needs the live system

- **Z9, P1, P8:** R98 re-run after R8-06, on the branch the host applies from.
- **W3:** R101, after the host's 24 Dec 08:00 run (W53 page, 23 booked rows).
- **A1:** U-A1 after tonight's nightly (R8-12).
- **F1:** three host mornings.
- **C1, C6:** the live bank and the sources row.
- **V3:** a studio render, any hour.
- **O8:** `studio/work/` cleared or listed.
- **X1, X15:** a real outside watcher (R7-35). Until then there is no alarm channel for a silent host.
- **O9, O12:** the host rebuild and the after-30-Dec read.
- **Z8, P6, J6, P2:** R99, the test week, with one watched live posting run.
- **E6:** the S182 follow-up by 25 Dec 08:00, or its lapse recorded.

## Needs the founder

- **O16, X1:** yes to the runner's scheduled task and the desk start hook. Without them neither the local jobs nor the host watcher run.
- **S12, N2:** GitHub Pro with branch protection, or a separate host identity with no merge right.
- **Z2, Z6:** the switch day, and which old jobs go off. This includes "PKB daily numbers" (still enabled, 09:15) and `pkb-instagram-read`, which runs at the new reading's time.
- **Z5:** whether the way back is just turning those tasks on again, and testing that once.
- **Z8:** the first test-week day.
- **E6:** DRAFT S035g for S182's follow-up, or let it lapse.
- **O8:** whether a full-size master is kept until a reel is live.
- **O11, X15:** when WhatsApp is set up.
- **F2:** three real reels read by hand.
- **L1:** the three root lines of `AGENTS.md`.
- **J4:** whether a withdrawal is a notice.
- **O14:** a read of the host's `.env`.
