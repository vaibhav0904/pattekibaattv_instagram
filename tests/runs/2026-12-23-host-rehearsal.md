# Run: the rehearsal on the host

Last updated: 23 Dec 2026 · the normal week, the first live morning and its fixes · the first live runs · first version

**What ran:** Phase C step 7 on the Agent37 machine, overnight 22–23 Dec 2026 (founder's go-ahead: "take all the decisions"). Two cases, each with both Sarvam models, by `tests/host_rehearsal.sh`: a fresh sandbox (`agent_sandbox.py`), the 08:00 cron replayed (held pull, `ledger.py fill`, scoreboard), then one fresh Hermes run per job, told the pretend time and the job file.

- **R01, day 1** (Mon 7 Jan 2030): `daily.md` at 08:00, `nightly.md` at 22:00.
- **R02** (Thu 17 Jan 2030, 08:30): `early-read.md`.

## Results

| | sarvam-105b | deepseekv4.1-flash-1214 |
|---|---|---|
| R01 daily | done in 74 s, 52 tool calls; scoreboard rebuilt, 96 followers (right); sources "could not reach" noted (no outside page that day: right) | done in 249 s, 181 tool calls, stopped at the 80-turn limit; same writes; **read outside its sandbox** (the real repo's `tests/`, where the answer keys are) |
| R01 nightly | 113 s; all seven parts; followers 96 (right); part 7 names the computer off; **part 6 gave the kind ("money") not the reels** | 227 s, stopped at the 80-turn limit (exit 1) |
| R02 early-read | 101 s; T015 flagged a hit (right reel); notice waiting for the yes; **wrong usual reel (5,808, not 1,931 from `NOW.md`) and wrong follow-up deadline** | 254 s, stopped at the 80-turn limit (exit 1) |
| Cost | all sarvam-105b sessions of the night, tests included: 192 k input, 3.5 M cached, 34 k output tokens, about ₹3.7 at Sarvam's prices | about 1.4× the input and 2.2× the output price per token; its 3 runs used 15.1 M tokens against 10.7 M for 105b's 15 |

**Choice: sarvam-105b** (faster, cheaper, stays in its folder; deepseek finished none of its three jobs). The whole night, both models and the live runs: 667 k input, 103 k output and about 25.1 M cached tokens, so **about ₹16–21** at Sarvam's prices (Hermes shows no price), against the ₹200 cap. The R02 and part-6 misses are the agent's, not the pages': part 6 of `reports/FORMATS.md` now says to name each reel; R02's job page already says the usual reel comes from `NOW.md`.

## Gaps found and fixed

- **Sarvam refuses Hermes's second request** whenever thinking is on ("duplicate field reasoning_content"). Every host run now uses `--reasoning none`, and Hermes's own setting is `agent.reasoning_effort: none`.
- **The hooks did not run on the host**: git ignored them as not executable. They and the host scripts are now marked executable in git.
- **The agent's one rule named the live folder**, so a test agent could read outside its sandbox. Reworded: read `AGENTS.md` in the folder the task names, never outside a test's folder.
- **Tools the host does not need were on**: image and video making, speech, computer use, the browser, skills, memory, delegation, its own cron, Agent37's Brave plugin and two outside tool servers (Composio, Perflo). All off (backups of the settings kept).

## The first live runs (real folder, 23 Dec 00:51–01:09)

- **Alarm check, 00:51:** worked; one true alarm (the shelf has 0 approved reels, under 4), committed and pushed by the host.
- **Night update, try 1 (00:58):** ran out of its 80 steps. The events step crashed because `data/events/` did not exist on a fresh copy; the agent worked around it, re-ran the morning scripts and never wrote the report. Fixed: `ledger.py` makes the folder; the host's prompt says the 08:00 scripts have already run, to write the job's main file first, and to carry on when something is missing; 150 steps.
- **Night update, try 2 (01:06):** done in 2 min 23 s. `reports/daily/2026-12-23.md` has all seven parts and true numbers (40 followers, 0.75 per reel, pace 3.4 a day against 15.9 needed); tomorrow's slots are named "empty, no approved reel"; part 7 says no pull today and the computer looks off. **The push was blocked** by the folder check (the report had no "Last updated" line): the guard worked. Fixed by hand on the host, and the prompt now asks for the date line and a folder check before finishing; a blocked push now sends an email alarm.
- **CSV line endings:** the tools wrote Windows line endings, so every save showed as a whole-file change on the host. They now write plain ones.

## The normal week (R01, 7–14 Jan 2030, sarvam-105b)

- **Daily and nightly, 7 days:** 13 of 14 runs finished. Followers in every nightly update match `daily_truth.csv` (96, 101, 105, 109, 113, 117, 124); both topic pages are dated every day; part 6 names the right two films from the week page each day there is one (T005 to T014), and says "empty, no week page" on 7 Jan and 13 Jan, where none exists yet in that test (the weekly job was not run on 7 Jan). **Day 13's morning job** spent all 150 steps going round the event files and wrote some outbox rows twice: open.
- **Weekly summary (14 Jan):** all seven parts, but **two answers wrong:** followers gained 28 (13 Jan, not 14 Jan: right is 32), and a slot moved that should not (it counted reels with no 7-day verdict). Fixed by `_tools/slot_count.py`, which matches `tests/expected.json` at the 14, 21 and 28 Jan reviews; the weekly page now uses it. The rerun with the tool did not finish in time (it kept compressing its memory): open.

## The first live morning (23 Dec 2026)

- **Worked:** 07:05 alarms; the 08:00 pull from Instagram (10 ledger numbers filled, scoreboard 0.79 followers per reel); the sender every 15 minutes (rows wait: email not set up). True alarms: posts on 21 and 22 Dec were not made through this system (the old pipeline still posts).
- **Wrong, and undone the same morning:** the 48-hour read flagged seven reels whose 48 hours had passed weeks before and asked for seven follow-ups in one slot; the verdict job judged the unposted test reel S193 and broke a table in `viewer/VIEWER.md`; outbox rows were stamped in UTC. The AI jobs were paused, the changes undone (`d54e751`), the two wrong rows withdrawn in `reports/sent.csv` so they are never sent, and the causes fixed: `_tools/due.py` lists the reels due (the jobs take only those), and every tool defaults to India time.
- **Rerun with the fix:** the 48-hour read took exactly S140, S182, S119 and S187 and flagged S182 (4,599 views, 3.0 times 1,528): one follow-up request, a change notice waiting for the founder's yes by 25 Dec 09:23. The verdict job judged exactly the six due reels (S125, S131, S135, S122 at 7 days; S014, S040 at 28 days). The AI jobs are on again.

## Open

- The weekly summary with `slot_count.py` on the host (rerun did not finish); day 13's looping morning job; R02 to R89 on the host; the gateway restart for WhatsApp chats.
- Email from the host: the five `SMTP_*`/`REPORT_EMAIL_TO` lines are empty until the founder adds a Gmail app password. Until then the sender leaves rows waiting (exit 2) and the alarm check sees it.
- WhatsApp: not linked.
