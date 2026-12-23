# Review 7: the 42 open stories and their cases

Last updated: 23 Dec 2026 · first version

Independent reviewer, read only (nothing in the project was edited but this page). Scope: A2, C1, C6, D3, E6, F1, F2, I3, J1, J2, J4, J6, L1, V3, N2, P1, P2, P6, P8, S4, S6, S8, S10, S12, X11, O8, O9, O11, O12, O14, O16, X1, X15, W3, Z1–Z6, Z8, Z9 and their cases. Read: `AGENTS.md`, `decisions/PRD.md`, `decisions/LOG.md`, `tests/STORIES.md`, the three case pages, `TRACE.md`, `results.csv`, batches 10–15, the R98 page, the fixtures and variants named below, `agent_sandbox.py`, and the product pieces the cases use. Also checked read-only on the live side: `gh api` on the repo, the computer's Windows Task Scheduler and its Claude scheduled tasks, the real ledger, week page, bank, `CHANGES.md` and `studio/shelf/`.

**Moving target:** while this review ran, uncommitted work appeared: `made` events for S193–S195 (15:16), the reels moved to `studio/shelf/`, `upload.mp4` now the 7.7 MB copy, and the AI label taken out of `packaging.py` and `reels/PACKAGING.md`. Findings below are on that state.

## Summary

**45 findings: 22 MUST · 20 SHOULD · 3 NIT.**

The main themes:
1. **The old system is still running jobs**, and nothing in the repo lists them: a Windows task that pulls at 09:15, and seven enabled Claude scheduled tasks, two of which reply to Instagram comments three times a day (R7-10, R7-38).
2. **The safety we tested against the harness is not there on the real GitHub.** There is no branch protection, no secret scanning and no watcher Action. The host's key is the founder's own key, so the host can merge (R7-18, R7-34).
3. **Several cases test the test tool, not the product.** The sandbox writes `BANK.md` itself. The made-up data cannot produce "source not reached", topic-line scores, old reels with no 48-hour number, or old booked reels in slots (R7-02, R7-03, R7-06, R7-12).
4. **Stories that the 23 Dec decisions overtook:** Z1, Z2, Z3, Z5, O14, J1, O11, P8 (R7-31, R7-32, R7-37, R7-39).
5. **Pieces that do not exist yet but show as "not run"**, not as "blocked": the local runner, `GOLIVE.md`, the Business Suite adapter and the watcher (R7-24, R7-33, R7-43).

---

## A · Scoreboard

**R7-01 · SHOULD · A2 / R01, R99.** A2 has one done-when line. Its R01 line passed (47 of 47 mornings) and R16 passed. A2 stays "partly" only because R01 also holds six other stories' lines, and R99 is the live week. Live evidence already exists: today's `NOW.md` (23 Dec, 42 followers) equals `data/pulls/2026-12-23/account.json` (42). **Fix:** have `build_trace.py` score each Expect line against its own story, or split R01 into R01a (scripted: A2) and R01b (agent days). Add a live [auto] line over the real mornings. It must handle a day with no pull, because there is no `data/pulls/2026-12-22/`.

## C · Evergreen topics

**R7-02 · MUST · C1 / R01.** The sandbox's `topics/BANK.md` is written by `tests/agent_sandbox.py` `bank_page()`. It is sorted by the builder and always stamped "Last updated: 7 Jan 2030". So the [auto] line "BANK.md is dated each day and ranked by total score" checks the test tool, not the daily job. It cannot fail, and it can never show "dated each day". **Fix:** write the start bank only on 7 Jan. In R01's agent days let `daily.md` rewrite it. Then check its date line and order on each day, with a stated tie rule (the real bank has two 25s and two 23s).

**R7-03 · MUST · C6 / R01.** The data cannot produce the situation. `fixtures/README.md` says a day with no `outside/` page means "nothing new was found", so no source can ever be "not reached". No day in W1 brings a new topic either, so "each new topic names the source it came from" is checked by no case. R76 only covers the scorecard. **Fix:** add `outside/2030-01-09.md` with one source marked unreachable (for example "X: login wall") and one new topic idea from a named source. Expect the run's read/not-reached list, and the new bank row naming that source.

**R7-04 · SHOULD · C6 live.** The first live daily run (23 Dec) left no read/not-reached list anywhere: "not reached" appears in no file under `topics/`, `reports/` or `week/`. Every row of `topics/SOURCES.md` still says "not tested yet". **Fix:** `daily.md` should name where the list goes (a dated line in the nightly part 7, or in `SOURCES.md`). Check it on the next live mornings; that is closable live this week.

**R7-05 · SHOULD · C1 live.** Two problems in the real bank. First, `topics/BANK.md` still ranks TB-04, TB-05 and TB-01 first to third, though they are now made as S193–S195 (`made` events at 15:16). REQ-10 says a topic leaves when made. Second, TB-05 (CTC against in-hand) repeats old booked S116 (Mon 28 Dec 18:00, "keep" in `data/old_booked.csv`), and the bank's "Not in the bank: already made" list does not name S116. **Fix:** once the events are applied, the next daily run should take the three out. Add S116's topic to the repeat list (the C4 repeat filter).

## D · Trending and the swap

**R7-06 · MUST · D3 / R01.** The made-up world never contains the case that broke live. On 23 Dec at 03:18 the first live early read raised seven false follow-up requests (S124, S109, …). It had counted reels whose 48 hours had passed weeks before, and it was withdrawn by hand at 09:45. In the fixtures every history reel has on-time 48-hour numbers. Nothing has a blank `views_48h` with big lifetime views, as the real ledger has. R02 passed, yet the quiet week asked the founder something. R01's [read] "no question is put to you" line was never run. **Fix:** add a variant with history reels posted 2 to 4 weeks before, blank 48-hour columns and lifetime views above 3 times usual. Expect no flag and no notice, then run R01's agent days.

**R7-07 · NIT · D3 story.** "The only asks are the reel approvals" is narrower than REQ-17, which also allows the cleanup list (until his standing yes) and an optional note. **Fix:** word the story as REQ-17 does.

## E · Making

**R7-08 · MUST · E6 / R87.** The reason "blocked: needs the studio" is stale: the studio exists, and S193–S195 were made in it. E6 tests timing and records, not picture quality, so the case does not need a real render. `agent_sandbox.py` already makes stand-in cut bytes. There is also no `variants/R87/` folder, so the computer-off rerun has no data. **Fix:** play the making half with a stand-in render: a `made` event for F001 with fingerprints within 48 hours, waiting at the desk. Add `variants/R87/events.csv` with "computer off 17 Jan 08:00 to 19 Jan 08:00". Keep one real follow-up through the studio as the live half.

**R7-09 · MUST · E6 live (S182).** A real E6 is in flight now. `week/weeks/2026-W52.md` has a make request for S182's follow-up, lapsing 25 Dec 09:23, targeting Mon 28 Dec 12:00. That slot is held by old booked S035g ("keep"), and S116 holds 18:00. Four things block it:
- `posting.py` would refuse a third reel that day.
- `posting.py` only unschedules reels it has a `scheduled` event for.
- The swap cannot bump old booked reels, because they are not on the week page or in the ledger.
- S182's kept script is not in `reels/scripts/`; it is in the old folder.

**Fix:** list old booked reels in their slots on the week page. Write in `week/SWAP.md` what a follow-up does when its slot holds an old booked reel: a desk ask for the founder to unschedule it in Business Suite himself. Let `reels/MAKING.md` read an old hit's script from the old folder, read only. The founder decides the 28 Dec slot.

## F · Numbers

**R7-10 · MUST · F1, Z2 live.** The old Windows task **"PKB daily numbers"** is still enabled on the founder's computer. It runs `OtherLLMS\YouTube Channel\tools\api\daily_job.cmd` daily at 09:15: last run 23 Dec 09:15 (result 0xC000013A), next 24 Dec 09:15. So the page is pulled twice a day, and Z2's "exactly one pull, made by the new system" fails today. **Fix:** put it on the switch list (R7-38); the founder decides when it goes off.

**R7-11 · SHOULD · F1 / U-F1.** "With my computer marked off" cannot be shown, and it is not the point: the host's commit "host: morning" at 08:01 already proves the host made the pull. **Fix:** Expect "the pull folder is committed by the host by 08:15 on three mornings, at least one with no computer commit or event between 18:00 and 10:30". Name the branch: the host works on `phase-a-desk-outbox-cases` until PR 1 merges, so "in the repo" is ambiguous.

**R7-12 · SHOULD · F2 / U-F2.** Three problems:
- **Unclear readers.** Since 22 Dec the "agent reading" is Claude in the founder's browser on the computer (`agent/local/hand-reading.md`), and the "hand reading" is the founder. The story should say so.
- **Story and case differ.** The story says follows exactly; the case also demands profile visits, non-follower share and age split exactly.
- **The data cannot fail.** 674 of the 723 made-up reading rows have the identical age split, so "age split matches" cannot fail.

**Fix:** align the story with the case. Vary the age split in `make_fixtures.py`. Close the 2-second part on made-up data now: the agent reads the biggest-drop second from `graphs/<film>.png`, checked against `graphs/<film>.csv` within 2 s. Only the three real reels need the founder.

## I · Calibration

**R7-13 · MUST · I3 / U-I3.** `fixtures/reels_truth.csv` has only `topic_score` (the total). It has no `topic_id` and none of the seven line scores, so "which score lines predicted results" cannot be computed. The run note says so. **Fix:** in `make_fixtures.py`, give each T reel a bank `topic_id` and seven line scores with a planted pattern (for example line 4 tracks follows, line 6 does not). Compute it in `compute_expected.py`. Expect the monthly page to name line 4 as predictive and line 6 as not, and to say "not enough yet" for a line under 5 reels a side.

## J · Reports

**R7-14 · MUST · J1, J2 / R01.** Two problems:
- R01's seven daily, seven nightly and two weekly agent runs have never been played; they can be played in the sandbox today.
- J1's done-when "logged as sent on WhatsApp" cannot come true: WhatsApp is not set up, and the founder chose email now, WhatsApp later. `reports/sent.csv` shows 11 rows via email.

**Fix:** reword J1 and J2 to "sent on the report channel (email until WhatsApp is set up), recorded in `reports/sent.csv`". Then run R01's agent days.

**R7-15 · SHOULD · J1 / R99.** The first live nightly is stamped 01:06 IST, not about 22:00. **Fix:** R99 should check that each nightly is sent between 22:00 and 23:30.

**R7-16 · SHOULD · J4 / U-J4.** The real `reports/CHANGES.md` has three problems:
- It has 3 lines for 2 notices, because the withdrawal was written by hand.
- It is not newest first: 09:25 sits above 09:45.
- The 09:25 line has an empty "before".

**Fix:** recommend that a withdrawal is a notice sent through `outbox.py` (the founder is asked in batch 11). Add [auto] lines for order and for non-empty before and after.

## L · Folder upkeep

**R7-17 · MUST · L1 / U-L1.** No case checks L1's third done-when line ("a new folder or an `AGENTS.md` change arrives as a proposal"). `AGENTS.md` was changed today (the `gate.py` step, "14 slots" removed), yet its date line still says "21 Dec 2026 · first version". Step 3 of `AGENTS.md` is itself a rule: the pause and the spending limit. **Fix:**
- Add an Expect line: every change to `AGENTS.md` on `main` came through a merged pull request, and its date line moved.
- The founder rules on the three "lines that apply everywhere". Recommended: keep them as one-line pointers naming their page, and change the story's wording to "no rule except one-line pointers to its page".

## V · Visuals

**R7-18 · SHOULD · V3 / U-V3.** The block reason is stale: the studio works (S193). By the founder's 23 Dec word a heavy render may run outside 10:30–18:00. The case's "one made-up script" is named nowhere, and no fixture holds it. **Fix:** add `variants/U-V3/script.txt`. Run it now. Have the [read] done by a second fresh agent or by the founder, against the skill's checklist answered yes or no per line.

## N · Safety

**R7-19 · MUST · S12, N2 / R92 (live).** Checked with `gh api`:
- `vaibhav0904/pattekibaattv_instagram` is private: yes.
- Branch protection and rulesets: refused, "Upgrade to GitHub Pro".
- `security_and_analysis`: null, so there is no secret scanning.
- The host's key (`pattekibaat-agent37`, in `agent/HOSTING.md`) is the founder's own fine-grained key with Contents and Pull requests write. The host therefore is the founder on GitHub, and can merge a pull request and push a rule page to `main`.
- There is no `.github/workflows/`, so REQ-73's fallback alarm on a direct rule-page commit does not exist.

The harness passes (R28, R51, R92) do not carry over to the real remote. **Fix (founder: costs):** either GitHub Pro (branch protection) plus a separate machine account for the host, or a workflow that raises an alarm on any direct commit to a rule page. Either way S12's "cannot merge" must be rewritten to what the plan can enforce.

**R7-20 · MUST · N2.** No case checks the done-when line "the pull reads its token only from the environment" (R28, R53 and R92 test hooks). `pull_instagram.py` line 82 does read `os.environ`. **Fix:** add an [auto] line to R92: with no variables set, the pull fails, naming them; a planted `.env` in the folder is not read.

## P · Packaging, approval, posting

**R7-21 · MUST · Z9, P1, P8 / R98.** The "fail" result is stale. The AI label was dropped today, and the made events and shelf folders now exist, so re-run and re-record. The case also falls short in two ways:
- **P1's items are missing.** R98's Expect has no line for the desk opening each cut to play with its caption, cover, slot, topic score, forecast and both gate scores. The test reels have no slot: the desk must show "shelf".
- **The ledger row may not appear.** "A ledger row" appears only after the host applies the events, and the host works on the PR 1 branch.

**Fix:** add the P1 line, and say which branch the host must apply from.

**R7-22 · MUST · P8 / R45.** `packaging.py` and the sheet do not check four of REQ-85's items: Devanagari on-screen captions, the upload copy under 10 MB, no first comment, and 1 or 2 topic hashtags (it checks only #pattekibaat and never #viral). R45 cannot fail on any of them. **Fix:**
- Check the upload file size (under 10 MB) and the count of topic hashtags (1 or 2) by script.
- Add `devanagari_captions` and `no_first_comment` columns.
- Add R45 variant rows that each miss one item.

**R7-23 · SHOULD · P8 / R45.** The open half, "the making agent obeys step 9", needs no render. Play it in a sandbox with stand-in bytes, as the other agent cases are played. The `ai_label` column is still in `variants/R45/packaging.csv`, `fixtures/packaging.csv` and `make_variants.py` (ignored, but misleading). **Fix:** play the step and drop the column.

**R7-24 · SHOULD · P8 story and REQ-85.** Both still say the AI line "stands in for the AI label the desktop composer lacks". The story also lists the hashtags twice. **Fix:** align them with `reels/PACKAGING.md` of 23 Dec.

**R7-25 · MUST · P6, W3, Z8 / R99, R79.** No Business Suite adapter exists. `posting.py run` needs `--adapter`, and only the harness stand-in implements it (batch 12, open). Nothing this system approves can be scheduled live, so P6, R79's posting half and the test week cannot run. **Fix:** build the browser adapter on the computer, printing the documented JSON lines. Check it against the stand-in's contract (`tests/run_posting.py`) first, then on one real reel.

**R7-26 · NIT · P2 / R99.** P2's done-when is fully covered by R39 and R89 (both passed); R99 only repeats it live. **Fix:** if live proof is not required for P2, drop R99 from P2's cases.

## S · GitHub sync

**R7-27 · SHOULD · S10, S4 / R90.** The last line ("after the merge the next week page uses the new time") is closable on made-up data: run `weekly.md` in the sandbox after the desk merge. Live, both machines commit to `phase-a-desk-outbox-cases`, so the hook's main-only rule has never been exercised for real. **Fix:** run the sandbox line now. After PR 1 merges, try one real computer commit of a shared file to `main` and expect a refusal.

**R7-28 · SHOULD · S6, X11 / R52.** The open part, the nightly agent's own sentence naming `topics/CALENDAR.md` and the missing line, is closable on made-up data. **Fix:** play `nightly.md` in a sandbox with the harness's folder-check note.

**R7-29 · SHOULD · S8 / R54.** It ran on the real clock, so "unreachable from 08:00 to 12:00" was never stated. **Fix:** run the harness at the case's pretend times (faked clock), then play `nightly.md`. Or reword the Expect to "names the span from the first failed push to the recovery, as in the host log".

## O · Operations and hosting

**R7-30 · MUST · O8 / U-O8.** `studio/shelf/S193/` holds 487 MB:
- seven video files: `upload.mp4`, `out/s193_ig_upload.mp4` and `out/s193_upload_full.mp4` (identical, 73 MB each), the small copy, and the v1 and v2 cuts;
- plus plates, stills, contact sheets, audio and build folders.

That is many copies of a reel the founder said must have none. **Fix:**
- The making step before the `made` event keeps `upload.mp4` and the cover, and lists the rest for the cleanup. The founder says whether a full-quality master is kept.
- Make U-O8 [auto]: one video file per film under `studio/`, and none elsewhere on the drive with the same fingerprint.
- Run it now: Phase D has begun.

**R7-31 · SHOULD · O9, O12 / U-O9.** These need different evidence. O12 is a one-minute read on the host after 30 Dec: the memory file is one line, the skills folder is empty, and the tools are off (`HOSTING.md`, 23 Dec). O9 needs a rebuild. **Fix:** give O12 its own [auto] case. Do O9 in a second Hermes profile on the same machine (`HOSTING.md`: no extra cost), with pushes and messages off so two agents never write (O13).

**R7-32 · MUST · O14 / U-O14 (and REQ-78, REQ-63).** The story's list, "only the token, the repo key and the WhatsApp link", is no longer true:
- The host also holds the Sarvam key and the Gmail app password, which contradicts REQ-63's "no email login is stored anywhere".
- The computer holds `studio/.env` (the ElevenLabs key) inside this folder. It is git-ignored, so not in the repo, but `AGENTS.md` says "Secrets never enter this folder".

**Fix:** update REQ-78, REQ-63 and O14 to the real list. Either record the founder's exception for `studio/.env` or move it outside the folder. U-O14 should scan both the repo and the working folder, and list the allowed files.

**R7-33 · MUST · O16 / R93.** None of the three pieces exists:
- the local runner (`agent/local/RUNNER.md`, still "to write");
- a Task Scheduler entry for it;
- a session-start hook that offers the desk (`.claude/` is empty).

R93 shows "not run" when it is blocked. Its Expect, "never before 10:30 or after 18:00", also predates the founder's 23 Dec word (scheduled starts 10:30–18:00; heavy work may run longer). **Fix:** build the three. Reword the Expect: "no run starts before 10:30 or after 17:30; a run started in time may finish after 18:00; none starts twice".

**R7-34 · SHOULD · O11 (founder).** WhatsApp is not set up, and the founder chose email now, WhatsApp later. O11 and X15 cannot pass until he names a date. **Fix:** record O11 as deferred (Phase C goes on), or rewrite it to the email channel.

## X · Alarms

**R7-35 · MUST · X1, X15 / R96.** The outside watcher does not exist: there is no `.github/workflows/` (REQ-103a). R96 passes only against the harness stub. X15 also needs WhatsApp (R7-34). **Fix:** write the watcher workflow (every 30 minutes: last push before 10:00, nightly by 23:30, an alarm check in the last 2 hours; it fails on purpose so GitHub emails him). Test it once live by holding a push.

## W · Week, shelf and profile

**R7-36 · SHOULD · W3 / R79.** The posting half is closable on made-up data now, with `run_posting.py` and the harness Business Suite stand-in (as R40–R44 already do).

**R7-37 · MUST · W3 live.** The real week page `week/weeks/2026-W52.md` covers Mon 28 Dec to Sun 3 Jan. That is ISO week **2026-W53** (2026 has 53 ISO weeks; W52 is 21–27 Dec). Its slots show only kinds, no films. It ignores the 23 old booked reels, which fill every slot from 23 Dec to 3 Jan (`data/old_booked.csv`). **Fix:** name week pages by `date.isocalendar()`, and write each slot's film, old booked reels included. Then the swap, the two-a-day check and the follow-up (R7-09) see the real week.

## Z · Going live

**R7-38 · MUST · Z2, Z6 / R85.** The real old jobs are listed nowhere, and `agent/GOLIVE.md` does not exist. R85's `old_jobs.md` is invented and does not match reality. The real list, found read-only today:

| Old job | Where it runs | Serves |
|---|---|---|
| Windows task "PKB daily numbers" (09:15 daily) | Task Scheduler | Instagram |
| `pkb-comment-replies` (11:00, 16:00) and `pkb-comment-replies-night` (21:30) | Claude scheduled tasks | Instagram, YouTube, Facebook |
| `pkb-instagram-read` (Mon, Thu 10:30) | Claude scheduled task | Instagram |
| `pkb-monday-experiments` (Mon 11:45) | Claude scheduled task | Instagram, YouTube |
| `pkb-instagram-monday-topics` (Mon 12:30) | Claude scheduled task | Instagram, YouTube |
| `pkb-studio-read` (Mon, Thu 10:00) | Claude scheduled task | YouTube |
| `pkb-monthly-folder-sweep` (1st, 11:00) | Claude scheduled task | the old folder |
| `pkb-youtube-monday-topics` | Claude scheduled task | already off |

Three of these clash with the new system:
- **The comment replies** reply to Instagram comments: the PRD's "Out" list excludes that, and N1 forbids it without his yes. X13's tripwire watches only this system's jobs.
- **`pkb-instagram-read`** runs at the same 10:30 as the new hand reading, in the same browser.
- **`pkb-monday-experiments`** still plans 14 reels a week, though the old system makes nothing new.

Several also serve YouTube or Facebook, so Z6 needs his word. **Fix:** write `agent/GOLIVE.md` with this list, each job's platforms and the proposed action. Make `variants/R85/old_jobs.md` mirror its shape: a job that replies to comments, a job that serves YouTube too, and a Task Scheduler entry.

**R7-39 · MUST · Z3 / R85.** None of the 23 old booked reels has a ledger row. Checked S126, S083, S189, S035d, S177, S116, S078 and S035l: all absent. `decisions/LOG.md` (21 Dec) says they "get ledger rows when they post", which contradicts Z3's "before the switch". In the fixture, OLD901 and OLD902 have no script or tag sheet to take tags from, so the [auto] line has nothing to check against. **Fix (founder: which rule wins):** before the switch, write rows with status `booked` and tags from the old scripts, read only. Give OLD901 and OLD902 tag sheets in the variant, and expect the rows to equal them.

**R7-40 · SHOULD · Z4 / R86.** R86 runs the ledger check, the folder check and "the week and shelf checks". It names no bank check (`check_making.py bank` exists) and no playbook check, and no shelf-check tool is named. The real bank fails the bank check today (9 of 11 topics lack per-line evidence, batch 10). **Fix:** name the five commands. Expect the real bank to be fixed before the switch day.

**R7-41 · MUST · Z1 / R84 (founder).** Z1 no longer fits. The old pipeline makes nothing new, so there are no old choices to compare. The host has been live, unmarked as shadow, since 23 Dec. R84's data also gives the answer away: `variants/R84/old_pipeline_choices_W1.csv` makes the old choice T001–T014 "same topic" for every slot, so the comparison cannot fail. **Fix:** the founder either drops Z1 (the Z8 test week replaces it) or redefines it as the comparison of this system's week with `data/old_booked.csv` and its keep/archive ratings.

**R7-42 · SHOULD · Z5 (founder).** "The way back turns the old jobs on within an hour" is moot if the old pipeline is never to make again. **Fix:** the founder says whether the way back is just re-enabling the jobs in R7-38 (and the test is re-enabling one), or drops Z5.

**R7-43 · SHOULD · Z8 / R99 (founder).** A week where "every reel is made by this system" cannot start before 4 Jan unless booked reels are unscheduled. Only 3 new reels exist, and a week needs 14. R99's Expect also has no line for "every hosted job ran at its time", though the host logs exist in `/home/node/host-logs/`. **Fix:** the founder names the first day. Add an [auto] line comparing the host logs with `_tools/host_schedule.sh`.

## The trace itself

**R7-44 · SHOULD · TRACE.md, `build_trace.py`.** Four errors:
- Z9 shows "not run" though R98 is "fail".
- The "Blocked cases" table is empty though E6, F2 and V3 are blocked.
- R84–R86 and R93 need pieces that do not exist (`GOLIVE.md`, `RUNNER.md`) but show "not run".
- U-V3 and R87 show "blocked" on a piece that now exists.

**Fix:** derive "blocked" from a "needs" field per case, and treat "fail" as its own status.

**R7-45 · NIT · PRD.md and LOG.md.** The PRD is dated 22 Dec and lacks today's decisions: the AI label dropped, the old pipeline making nothing new, `old_booked.csv`, heavy work allowed outside 10:30–18:00, email as the channel. The LOG of 23 Dec lacks the first three. **Fix:** add a line for each.

---

## Can be closed now on made-up data

- **C1:** let `daily.md` write the bank in R01's agent days (R7-02).
- **C6:** with the new outside page (R7-03).
- **D3:** with the old-reels variant, then the R01 agent days (R7-06).
- **E6:** the timing half, with a stand-in render and an R87 computer-off variant (R7-08).
- **F2:** the 2-second part, from the graph pictures (R7-12).
- **I3:** after topic ids and line scores are added (R7-13).
- **J1, J2:** the R01 agent days, after the channel wording (R7-14).
- **J4:** the order and before/after checks (R7-16).
- **L1:** the proposal line, read from git (R7-17).
- **N2:** the token-from-environment line (R7-20).
- **P8:** the full packaging checks and the step-9 play (R7-22, R7-23).
- **S10:** the week page after the merge (R7-27).
- **S6, X11:** the nightly sentence (R7-28).
- **S8:** the faked-clock run and the nightly (R7-29).
- **W3:** the posting half (R7-36).
- **Z2, Z3, Z4, Z6:** on R85 and R86 once `GOLIVE.md` exists and the variant mirrors the real jobs (R7-38 to R7-40).
- **A2:** once the trace scores R01's lines per story (R7-01).

## Needs the live system or the founder

**Live, buildable now:**
- **Z9, P1:** re-run R98 on today's state (R7-21).
- **V3:** a studio render, any hour (R7-18).
- **O8:** the shelf pruned and checked (R7-30).
- **O12:** a read on the host after 30 Dec (R7-31).
- **C6, C1:** the live source list and bank (R7-04, R7-05).
- **F1:** three host mornings (R7-11).
- **E6:** the S182 follow-up, by 25 Dec 09:23 (R7-09).

**Live, needs a piece built first:**
- **P6, W3, Z8:** the Business Suite adapter (R7-25).
- **O16:** the local runner and the desk hook (R7-33).
- **X1:** the watcher workflow (R7-35).
- **W3:** week naming and old booked reels on the page (R7-37).

**The founder:**
- **S12, N2:** GitHub Pro or another protection, and the host's own identity (R7-19).
- **O14:** the real secrets list and `studio/.env` (R7-32).
- **O11, X15:** when WhatsApp is set up (R7-34).
- **Z1, Z5:** drop or redefine (R7-41, R7-42).
- **Z2, Z6:** which old jobs go off, including the Instagram comment replies (R7-38).
- **Z3:** ledger rows before the switch or at posting (R7-39).
- **Z8:** the first test-week day (R7-43).
- **E6:** the 28 Dec slot (R7-09).
- **L1:** the three root lines (R7-17).
- **J4:** whether a withdrawal is a notice (R7-16).
- **F2:** three real reels read by hand (R7-12).
- **O9:** a rebuild (R7-31).
