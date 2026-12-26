# Going live: the old jobs and the switch

Last updated: 26 Dec 2026 · the old folder is deleted for good at his word ("completely deleted"); this page is kept as the record of the switch, and its lines that read the old folder no longer run (founder) · 25 Dec 2026 · S199 takes S035j's slot, 2 Jan 12:00, in place of S211 (stopped: a debt topic) · 25 Dec 2026 · a pair for every old booked slot to 3 Jan · 25 Dec 2026 · S196 takes S035d's slot, 25 Dec 12:00, and a Christmas reel S177's, 18:00 (founder) · 24 Dec 2026 · S193 takes S113's slot, 29 Dec 18:00 (founder) · 23 Dec 2026 · every old-folder job deleted at his word (23 Dec 22:45) · the switch: 24 Dec; four old jobs off on 23 Dec 22:35 at his yes · the repeat filter knows the old booked reels: `week_page.py` reads the S194 line below (review 10, R10-06) · S194 is S116's natural replacement; step 9, day 1's checks (review 9, R9-12) · the two comment-reply jobs paused by Claude with the founder's yes; the status as of tonight; step 7 checked by `switch_list.py morning` (review 8, R8-09, R8-14) · first version: the old system's real jobs, found read-only on the founder's computer (review 7, R7-38); the switch steps; the old booked reels' hand-over (R7-39)

The old system (`OtherLLMS\YouTube Channel`, read-only) makes and posts nothing new since 23 Dec 2026, but some of its jobs still run. This page lists every one, what it does, where it overlaps with this system, and Claude's recommendation. **Which jobs go off, and when, is the founder's decision** (stories Z2, Z6). Claude changes a scheduled task only with the founder's yes for that task, given in chat, and writes it in `decisions/LOG.md` (23 Dec 2026: the two comment-reply jobs, paused at his yes); otherwise the founder does each step himself.

## The old jobs

| Job | Where it runs | When | What it does | Serves | Overlap with a new job | Recommendation |
|---|---|---|---|---|---|---|
| PKB daily numbers | Task Scheduler (Windows), `tools\api\daily_job.cmd` in the old folder | 09:15 daily | pulls the page's numbers into the old folder | Instagram | the host's 08:00 pull (`_tools/pull_instagram.py`): the page is pulled twice a day | off at the switch: then the morning has exactly one pull, the host's (Z2) |
| pkb-comment-replies | Claude scheduled task | 11:00 and 16:00 daily | replies to comments | Instagram, YouTube, Facebook | none: this system never replies (PRD N1; the tripwire X13 watches only this system's jobs) | already off: paused on 23 Dec 2026 at about 15:50 by Claude, at the founder's yes in chat (not deleted, so it can be turned on again; `decisions/LOG.md`); it served all three, so YouTube and Facebook replies stopped too, the founder's call |
| pkb-comment-replies-night | Claude scheduled task | 21:30 daily | replies to comments | Instagram, YouTube, Facebook | none, as above | already off: paused on 23 Dec 2026 with pkb-comment-replies, as above |
| pkb-instagram-read | Claude scheduled task | Mon and Thu 10:30 | reads the reels' insights in his browser | Instagram | the new hand reading (`agent/local/hand-reading.md`), Mon and Thu 10:30, in the same browser | off once the new Monday and Thursday reading has run once on its own; until then the two clash at 10:30 |
| pkb-monday-experiments | Claude scheduled task | Mon 11:45 | plans 14 reels for the week | Instagram, YouTube | the Monday review (`agent/jobs/weekly.md`) and the week page | off at the switch: the old system makes nothing, so its plan is never made; the founder decides for YouTube |
| pkb-instagram-monday-topics | Claude scheduled task | Mon 12:30 | picks the week's topics | Instagram, YouTube | the daily job's topic bank (`topics/BANK.md`) | off at the switch, as above; the founder decides for YouTube |
| pkb-studio-read | Claude scheduled task | Mon and Thu 10:00 | reads YouTube Studio | YouTube | none | kept on: YouTube only, nothing here replaces it; the founder decides |
| pkb-monthly-folder-sweep | Claude scheduled task | the 1st, 11:00 | tidies the old folder | the old folder | none (this system's cleanup never touches the old folder; `_tools/old_folder.py` reports its changes) | kept on while the old folder is kept; the founder decides |
| pkb-youtube-monday-topics | Claude scheduled task | Mondays | YouTube topics | YouTube | none | already off (paused) |

## The rules of the list

`python -I _tools/switch_list.py check` checks them (case R85):

1. Every cell is filled.
2. A job that replies to comments is recommended off: this system never replies (PRD N1).
3. A job that also serves another platform than Instagram, and is not already off, says the founder decides (Z6).
4. Each recommendation starts with "off now", "off at the switch", "off once", "kept on" or "already off".

`python -I _tools/switch_list.py plan` prints what goes off now, at the switch, and what stays on.

## The old booked reels

The old system left 23 reels booked in Meta Business Suite from 23 Dec 2026 to 3 Jan 2027 (`data/old_booked.csv`, rated keep 14, archive 9). Before the switch:

- **Each has a ledger row** (story Z3; decision 23 Dec 2026): the host's 08:00 run does `python -I _tools/ledger.py import-booked`, which adds a row per booked reel with status `scheduled`, its booked time, tags_source `judgement`, and the tags the old folder's files give (`reels/scripts/<film>/old_tags.json`, written on the computer, reading the old folder only); every other tag is `unknown`.
- **Each shows on its week page** as the occupant of its slot (`_tools/week_page.py build`, at 08:00).
- **The comparison** (story Z1, redefined 23 Dec 2026): `python -I _tools/week_page.py compare --out week/BOOKED.md` lists each booked reel, its rating, and what this system would put in that slot.
- **S194 is S116's natural replacement (review 9, R9-12; R7-05).** S116 "CTC vs in-hand pay" (booked 28 Dec 2026 18:00, rated keep) and the approved shelf reel S194 "CTC 12 lakh, haath mein itna kam?" (TB-05) are the same topic, so both must not post. `_tools/week_page.py` reads this line ("<new> is <old>'s natural replacement"; or the same `topic_id` in an old reel's `old_tags.json`): `compare` never offers S194 for another slot, and `check` fails a week page that puts it in one (review 10, R10-06). When the swap plan offers a shelf reel for a booked slot, S194 goes to S116's slot or to none; S116 stays booked until the founder says yes to the swap (`DRAFT S116`), and while S116 is booked S194 is placed in no other slot (it would repeat S116's topic: `topics/RULES.md` filter 4).
- **S193 is S113's natural replacement (founder, in chat, 24 Dec 2026).** S113 "CIBIL: Rs 100 a day if the bank is late" (booked 29 Dec 2026 18:00, rated archive: it fails the debt rule) and the approved shelf reel S193 "Proof nahi diye, TDS kat gaya" are both money reels. They are not the same topic; the pairing only tells `_tools/week_page.py` which slot S193 takes, and it goes in only after `DRAFT S113`.
- **S196 is S035d's natural replacement (founder, in chat, 25 Dec 2026: "I feel we should make it live today itself"; "Let's start filling the earliest slot").** S035d "Momo cart: break-even" (booked 25 Dec 2026 12:00, rated keep) gives its slot to the approved shelf reel S196 "PF passbook se 2,083 gayab?".
- **S200 is S177's natural replacement (founder, in chat, 25 Dec 2026: "The other one should have a Christmas theme as today is Christmas").** S177 "Minimum balance goes minus?" (booked 25 Dec 2026 18:00, rated keep) gives its slot to S200, the Christmas reel, if S200 is made and approved in time; if not, S177 posts as booked.
- **The rest of the old booked reels, 26 Dec to 3 Jan (founder, in chat, 25 Dec 2026: "we should try to fix them by changing the looks and making sure that the score that we want any reel to score, it should score that").** Each number below is kept for the reel that takes that slot: the booked reel remade in `ek-safar`, or another new reel when its topic cannot honestly reach 27. No new reel ready and shown to him: the booked one posts. His standing go-ahead for these slots is `agent/STANDING.csv`.
  - **S197 is S188's natural replacement** (26 Dec 2026 12:00)
  - **S201 is S077's natural replacement** (26 Dec 2026 18:00)
  - **S202 is S176's natural replacement** (27 Dec 2026 12:00)
  - **S203 is S035e's natural replacement** (27 Dec 2026 18:00)
  - **S204 is S074's natural replacement** (29 Dec 2026 12:00)
  - **S205 is S035h's natural replacement** (30 Dec 2026 12:00)
  - **S206 is S080's natural replacement** (30 Dec 2026 18:00)
  - **S207 is S082's natural replacement** (31 Dec 2026 12:00)
  - **S208 is S066's natural replacement** (31 Dec 2026 18:00)
  - **S209 is S035i's natural replacement** (1 Jan 2027 12:00)
  - **S210 is S120's natural replacement** (1 Jan 2027 18:00)
  - **S199 is S035j's natural replacement** (2 Jan 2027 12:00; the reel first planned here, S211 on loan recovery agents, was stopped on 25 Dec 2026 as a debt topic: `topics/RULES.md`, no debt topics)
  - **S212 is S035k's natural replacement** (2 Jan 2027 18:00)
  - **S213 is S035l's natural replacement** (3 Jan 2027 12:00)
  - **S214 is S078's natural replacement** (3 Jan 2027 18:00)
  - **S198 is S077's natural replacement** (26 Dec 2026 18:00, if S201 is not good enough)
- These pairs are not always the same topics; the pairing only tells `_tools/week_page.py` which slot the new reel takes, and it goes in only after his `DRAFT` for the booked one.
- **A replacement goes in only after his yes, per slot:** the reel is made and approved (`YES <film>`), the host puts it in the slot on the week page, the founder types `DRAFT <booked film>` at the desk, and posting moves the booked reel to Drafts and schedules the new one in the same run (`agent/local/posting.md`). A booked reel is never deleted.

## The switch, step by step

**Before the switch day** (Claude checks; all must pass):
1. `python -I _tools/switch_list.py check` passes, and the founder has said, at the desk or in chat, which jobs go off.
2. `python -I _tools/ledger.py check` passes, and every film in `data/old_booked.csv` has a row.
3. `python -I _tools/week_page.py check` passes (ISO names; every booked slot shown).
4. `python -I _tools/check_folder.py` and the bank check (`_tools/check_making.py bank`) pass (story Z4).

**On the switch day** (the founder, on his computer):
5. In the Claude app, Scheduled: turn off each Claude task marked off. In Windows, Task Scheduler: right-click "PKB daily numbers", Disable.
6. Tell Claude in chat which ones he turned off; Claude writes it in `decisions/LOG.md` with the day.

**The next morning** (Claude checks):
7. Exactly one pull: `data/pulls/<day>/` committed by the host by 08:15, and no new numbers file in the old folder that day (read only, `_tools/old_folder.py check`, then `python -I _tools/switch_list.py morning --day <day>`, which fails naming any).
8. No comment reply from the old jobs that day.
9. Day 1 is complete (story Z4, case R86): `python -I _tools/ledger.py check`, `python -I _tools/check_folder.py` (with the playbook's rows), `python -I _tools/bank.py check --today <day>`, `python -I _tools/check_making.py bank`, `python -I _tools/week_page.py check --today <day>` and `python -I _tools/cleanup.py shelf` all pass.

**The way back:** turn the same tasks on again, in the same two places (story Z5).

## Status

As of 23 Dec 2026, evening:

- **Paused:** `pkb-comment-replies` and `pkb-comment-replies-night`, on 23 Dec 2026 at about 15:50, by Claude at the founder's yes (`decisions/LOG.md`). Nothing else has been turned off.
- **Still on:** "PKB daily numbers" (Windows Task Scheduler) runs again on 24 Dec 2026 at 09:15, so tomorrow the page is pulled twice (the host's 08:00 pull and this one). Its last result was −1073741510 (the run was stopped). Off at the switch, the founder deciding.
- **The only reading tomorrow:** `pkb-instagram-read` (Mon and Thu 10:30; next Thu 24 Dec) is today the only insights reading that will happen. The new hand reading (`agent/local/hand-reading.md`) has no scheduled task yet: the local runner's task (`agent/local/RUNNER.md`) waits for the founder's yes. So the old reading stays on until the runner's task exists and the new reading has run once on its own; turning it off before then leaves no reading at all.
- **Deleted (23 Dec 2026, about 22:45, at his word):** every old-folder job, the Claude tasks and the Windows task (decisions/LOG.md). Before that, **switched (about 22:35):** pkb-instagram-read, pkb-monday-experiments, pkb-instagram-monday-topics paused; "PKB daily numbers" Disabled in Task Scheduler. The switch day is Thu 24 Dec 2026, day 1 of the test week.
