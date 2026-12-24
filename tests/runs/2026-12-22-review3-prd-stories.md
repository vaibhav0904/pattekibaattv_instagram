# Round 3 independent review: prd_stories

Last updated: 22 Dec 2026 · round 3, fresh reviewer; saved by Claude

> **Checked by Claude, 22 Dec 2026.** All 9 MUST findings confirmed in the files and fixed the same day (sync table, cleanup, merge step, miss wording, follow-up make requests, Writes lists, P10, P8, REQ-63).


Reviewer: independent, round 3 · 22 Dec 2026 · read only, no file changed

## Summary

The PRD (version 3) and the stories now reflect most of the founder's 22 Dec decisions. The desk, the one-writer sync, the exact slot rule, the minimum difference and "never a third reel" are all written down. Most round-2 items are fixed in the PRD. The main problem is that several working pages were not updated with it. Those pages are what the agents actually read. Five working pages (`agent/local/cleanup.md`, `agent/local/making.md`, `agent/jobs/early-read.md`, `agent/jobs/weekly.md` and `week/SWAP.md`) are still dated 21 Dec and contradict the founder's decisions. So does `agent/HOSTING.md`, which is still a 21 Dec plan. Some 22 Dec pages also break the one-writer rule: SYNC.md lets the computer push the ledger until Phase C, and verdict.md writes a rule page. Three stories still check the wrong thing: a third reel allowed, an AI label that cannot exist, and a quiet week. Who merges an approved rule change is still not said anywhere. **MUST findings: 9.** SHOULD: 22. NICE: 8.

---

## 1. Round-2 checklist, re-checked

| Item | State | Evidence (file:line, quoted) |
|---|---|---|
| C1 computer writes the ledger | **Partly fixed** | Fixed in COLUMNS.md:7 and MAKING.md:25. Still wrong in SYNC.md:17: readings and graph run on "the computer until Phase C step 7" and push "readings, graphs, ledger". READING_GUIDE.md:23 has the computer run `ledger.py fill`. (MUST-1) |
| C2 computer writes the shelf | Fixed | SHELF.md:3 "the host writes this page"; week/CONTEXT.md:13 |
| C3 founder and build edits clash with host | Fixed in the rule; the merge step is still open | SYNC.md:32 "go on a branch as a pull request". Who merges is not said (MUST-3) |
| C4 rule text mixed with data | **Partly fixed** | STATUS_RULES.md is split out. Still mixed: BUDGET.md:21 "Running now" table on a rule page; TESTS.md:5 "Now" table; PLAN.md:9-13 shows the 9/3/2 split as fixed, although SYNC.md:38 says the split lives on the week page; SOURCES.md is a rule page only for "its rules section" (SYNC.md:36), which a path check cannot tell apart; the per-belief "Test" column (PLAYBOOK.md:15) is rule text on a page the agent edits |
| C6 posting cannot unschedule | **Partly fixed** | posting.md:9 unschedules only "when the week page moved a reel". It does not unschedule after a NO, a void or a change, which REQ-87 asks for (SHOULD-4) |
| C7 a third reel allowed | **Fixed in pages, not in the story** | PLAN.md:40 and posting.md:11 are right. STORIES.md:211 still says "refused unless I said yes to a third" (MUST-7) |
| C8 AI label; fingerprint the exact upload | **Partly fixed** | REQ-85 is fixed. STORIES.md:209 still requires "the AI label" (MUST-8). P3 (STORIES.md:204) and P6 (:207) leave out the cover fingerprint, which REQ-87 includes |
| C9 two bump-cap rules | Fixed | PRD:102, PLAN.md:33, SWAP.md:9, daily.md:18 all say two a week |
| C10 minimum difference on slot moves | Fixed | PRD:106 and PRD:188; Q5 STORIES.md:282 |
| C11 slot groups not listed | Fixed, but personas are unclear | PLAN.md:26 lists the groups. Manoj and Sonu share one Saturday slot (SHOULD-1) |
| C12 no warning before deadlines | Fixed in the PRD; the page is still to be written | PRD:140 and :276; approval.md:32 points to `pings.md`, which does not exist yet |
| C13 email alarm needs a stored credential | **Partly fixed** | REQ-103a now uses GitHub's failure email (PRD:270). REQ-63 (PRD:208) still sends reports "by email" from the host, and no email credential is allowed (MUST-9) |
| C14 proven-belief measure vs down-step | **Fixed in the PRD, not in the story** | PRD:292 says "not moved down … by the down-step rule". Q3 (STORIES.md:280) says "whether a counted reel went against it" (SHOULD-11) |
| C15 gate 2 must-passes | **Not fixed** | RECIPE.md:37 must-pass "the hook … at full marks", but the hook is not one of the 10 scored checks. Gate 1 has no fact, advice or party must-pass, yet E5 and E7 expect gate 1 to stop the reel (SHOULD-12) |
| C16 quiet-week tasks | **Fixed in the PRD, not in the story** | REQ-17 (PRD:105) lists four asks. D3 (STORIES.md:79) says "the only asks are the reel approvals" (SHOULD-13) |
| C17 two studio paths | **Partly fixed** | MAKING.md:5 makes reels "in the old folder" until Phase D, but step 1 (:16) opens `studio/making/<film>/`. Cleanup deletes only inside `studio/` (REQ-67), so reels made before Phase D are never cleaned up (SHOULD-14) |
| G1 alarm on posts the system did not schedule | Fixed | REQ-103o PRD:283; X13 STORIES.md:270 |
| G2 the founder's typing captured | **Partly fixed** | approval.md:20 `NOTE <film> <text>`. But verdict.md:18 leaves "A line for the founder's note"; learning/CONTEXT.md:14 "founder adds the one-line note"; COLUMNS.md:60 owner "F", a letter not in the key at :7 (SHOULD-15) |
| G3 table of decision types | **Partly fixed** | approval.md:13-20. It has no line for a standing yes (REQ-121) or for a week-page change (REQ-21, W3) (SHOULD-16) |
| G4 trending/follow-up making trigger | **Not fixed for follow-ups; partly for trending** | (MUST-5) |
| G5 local job triggers and scheduling horizon | **Partly fixed** | REQ-123 and SYNC.md:21-24 run hourly. making.md:5 still says "When the founder's computer is on and the shelf needs reels"; `RUNNER.md` is still to be written |
| G6 host run times | Fixed in SYNC, not in HOSTING | SYNC.md:13-20. HOSTING.md:11 runs the 08:00 cron as pull, fill, scoreboard, with no `apply-events` and no India-time note (SHOULD-17) |
| G7 computer-side failure alarms | Fixed | REQ-103p PRD:284; X14 |
| G8 second alarm channel | **Partly fixed** | REQ-103q PRD:285 says GitHub email is the second channel. Nothing says how the host's other alarms reach GitHub email. Open question 4 (WhatsApp's 24-hour window) can stop every ping (SHOULD-18) |
| G9 GitHub limits, identity, secret scanning | Fixed in the PRD, not on its page | REQ-126 lives in `HOSTING.md`, but HOSTING.md (21 Dec) says nothing about a bot identity or secret scanning |
| G10 learning-health noise bands | Fixed | PRD:292 "forecast error up by 0.1 or more; a share down by 20 points" |
| G12 REQ-18 incomplete | Mostly fixed | PRD:106 is complete. The page has two gaps (MUST-4, SHOULD-1) |
| G14 event file format | **Partly fixed** | SYNC.md:44-56. It has no event type for `NO PR`, `NO LIST`, look picks, overrides, "stop and ask", a standing yes or make requests, and no field for "when the cut was opened" (REQ-86) (SHOULD-19) |
| G15 stale facts and yes expiry | **Partly fixed** | approval.md:32 has the 21-day rule. posting.md and SYNC.md section 4 never check a yes's age, so a 22-day-old yes still schedules |
| Story S4 | Fixed | STORIES.md:223 matches REQ-124 |
| W3 | Partly | STORIES.md:296 "a change I approve at the desk is kept", but the desk has no answer for a week-page change |
| P2 | Fixed | STORIES.md:203 |
| O5 | Partly | Matches REQ-92, but an away of more than 7 days cannot be pre-scheduled (SHOULD-7) |
| P7 | Fixed | STORIES.md:208 |
| X6 | Fixed | STORIES.md:263 |
| P12 | Fixed | STORIES.md:213 |
| Q2 | Fixed | STORIES.md:279 |
| Q5 | Fixed | STORIES.md:282 |
| Q8 | Fixed | STORIES.md:285 |
| E5 | Story fixed; the page is not | STORIES.md:92 "stops the reel at gate 1", but RECIPE.md:41 gate 1 has no such must-pass (SHOULD-12) |
| Missing stories for G1, G2, G7 | Fixed | X13, P13/P2, X14 |

---

## 2. MUST findings

**MUST-1. The computer still writes the ledger and verdicts until Phase C.**
- SYNC.md:17: `readings.md`, `graph.md` run on "the computer until Phase C step 7" and push "readings, graphs, ledger".
- graph.md:14 "with `ledger.py set`"; graph.md:20 Writes "the ledger, the verdict".
- READING_GUIDE.md:23 "`ledger.py fill` copies the latest reading into the ledger" (run by Claude on the computer).
- Why it matters: this breaks fixed decision 2 and REQ-97/124, and the computer's hook (REQ-124) would refuse these commits. Fix: the computer writes only `data/readings/` and `data/graphs/`; the host runs `graph.md` and `fill` from them.

**MUST-2. Cleanup takes its yes outside the desk.**
- cleanup.md:7 "send the list to the founder".
- cleanup.md:7 `delete --yes-from-founder`: a flag that any job can pass.
- cleanup.md:7 standing yes "recorded in `decisions/LOG.md`", not as a desk event.
- Why it matters: this breaks fixed decision 1, REQ-67, REQ-86 and REQ-121. It also writes no `deleted` event, which M1 (STORIES.md:167) needs. Its "When: After the daily pull" (cleanup.md:5) does not match SYNC.md:24 "20:00".

**MUST-3. No one is named to merge a rule pull request after the desk yes. The pages also disagree on when a change takes effect.**
- SYNC.md:32 "approves it at the desk and it is merged" (no actor). SYNC.md:40: the host "has no right to merge".
- questions.md:15 "it takes effect when he says yes there".
- REQ-65 (PRD:210) and K3 (STORIES.md:152) "when he merges it".
- Why it matters: a `YES PR<n>` event gets written, then nothing merges the PR, so approved rule changes never land. Or the founder has to merge on GitHub, which is a second approval step outside the desk. Fix: name the merger, for example `desk.py` merging with the founder's own GitHub login on the computer, and make every page say the same.

**MUST-4. The slot rule's "miss" contradicts itself.**
- PLAN.md:28 "A miss is a reel below the usual reel (the band "below")".
- verdict.md:14 defines the band "below" as "under 0.67 times".
- Why it matters: fixed decision 3 says a miss is below usual (under 1.0×). The bracket points to a band with a different cut-off (0.67×), so a script (W7) and the agent can count misses differently. Fix: delete the bracket, or say "under 1.0 times usual (not the verdict band)".

**MUST-5. Hit follow-ups, and trending reels in part, never reach the making job.**
- early-read.md:14 "propose a follow-up … ask for the founder's yes". There is no make request, and early-read.md:19 Writes is only "the ledger (`hit`), a change notice".
- REQ-122 (PRD:143): "the host writes a make request on the week page".
- making.md:5 runs "When … the shelf needs reels", and MAKING.md does not say to read make requests.
- Why it matters: with no make request, follow-ups are never started. Asking for a yes before the reel exists also goes against REQ-30 and decision 1 (the yes is on the made cut, at the desk). Trending reels have a make request (daily.md:18), but no local page tells the computer to read it.

**MUST-6. Job "Writes" lists break the sync rules, so the REQ-102 hook or the rule-page alarm will refuse real runs.**
- verdict.md:19 "add it to `viewer/TEST_GROUPS.md`"; verdict.md:25 Writes includes it. But `viewer/` is a rule page (SYNC.md:36) that changes "only by pull request".
- weekly.md:15 step 4 adds "a new guess in the playbook", but weekly.md:22 Writes leaves out `learning/PLAYBOOK.md`.
- Why it matters: every Manoj or Sonu verdict would make a direct commit to a rule page. Every weekly beat-pattern guess would be refused by the Writes check (Q10).

**MUST-7. Story P10 allows a third reel.**
- STORIES.md:211 "refused unless I said yes to a third".
- This contradicts fixed decision 5 and REQ-117 (PRD:112) "No extra slot, ever".

**MUST-8. Story P8 asks for an AI label that cannot exist.**
- STORIES.md:209 "the "Education only… made with AI" line, the AI label".
- REQ-85 (PRD:125): the line "stands in for Instagram's AI label, which the desktop composer lacks".
- Why it matters: P8 can never pass, so Phase A's "every story passes" cannot be met.

**MUST-9. REQ-63's email fallback needs a credential that REQ-78 does not allow.**
- REQ-63 (PRD:208): a failed send is "retried, then sent by email".
- REQ-78 (PRD:248) lists the only secrets: token, GitHub key, insights login, WhatsApp link.
- O14 (STORIES.md:250): "The host holds only the token, the repo key, the insights-only login and the WhatsApp link".
- Why it matters: REQ-63/O10 and REQ-78/O14 cannot both pass. Fix: send the fallback through the same failing GitHub Action as REQ-103a, or add the email credential to REQ-78 and O14.

---

## 3. SHOULD findings

1. **Personas and the one-slot floor.** PLAN.md:13 and :26 put Manoj, Sonu and "visual-first" together in one Saturday slot. Yet each persona is a group, and REQ-116 says "No group goes below one slot". So a persona starts below one slot, and a "lost" persona slot has no meaning a script can compute (W7).
2. **Trending swap waits for the next morning.** daily.md:18 "When the yes event arrives, choose again". Only `daily.md` does this, and it runs once at 08:30 (SYNC.md:14). A yes at 15:00 gets its slot only the next morning, which uses up hours of the 48. Say which hourly host run applies trending and follow-up yeses.
3. **A late yes and the computer off.** REQ-89 lets a noon yes come up to 22:00. Posting runs only "each hour while it is on" (posting.md:5). If the founder says yes at 21:55 and shuts the laptop, the reel is never scheduled. That breaks the promise "a day with the computer off costs nothing" (PRD:64). The desk should start posting right after a yes.
4. **Unschedule on NO, void or change.** REQ-87 says a changed or voided reel is unscheduled. posting.md:9 unschedules only after the host has moved the week page, which can take two runs. Posting should act on the local NO, void or change event directly.
5. **Approved vs finished shelf reels.** REQ-19 (PRD:108) fills a slot with an "approved shelf reel", and REQ-89 does the same. SWAP.md:30 says "highest-scored finished reel" and lacks "else it stays empty, with a ping". SHELF.md:15 has no "approved" column, so REQ-103g ("fewer than 4 approved") cannot be computed from it. SWAP.md is still dated 21 Dec.
6. **Which week the Monday plan covers.** weekly.md:16 "next week's page" on Monday is unclear: this week or the following one? Posting needs "each slot of the next 7 days on the week page" (posting.md:7), and Monday noon needs its yes by Sunday 22:00. If the page is written Monday 09:00 for the same week, days 1 to 7 cannot be scheduled ahead.
7. **Away for more than 7 days.** REQ-92 (PRD:145) allows only reels "scheduled before he left", and REQ-31 schedules "up to 7 days ahead". So an away of 8 or more days leaves the later slots empty with no warning. Say so at the desk, or allow a longer horizon while away.
8. **Follow-up timing disagrees.** REQ-28 (PRD:123) says "made … within 48 hours". REQ-122 (PRD:143) says "made within 24 hours". MAKING.md:39 and SWAP.md:19 say "posted within 48 hours".
9. **Making on a failed pull.** SYNC.md:9 "A job that cannot pull uses its last copy", but REQ-23 and MAKING.md:9 say making stops. Posting on a stale copy should also be ruled out.
10. **REQ-99 has no home.** It "lives in" SYNC.md (PRD:240), and SYNC.md does not mention it. "Committed" on the computer would also be refused by the REQ-124 hook unless it goes to a branch.
11. **Q3 does not match REQ-104.** STORIES.md:280 "whether a counted reel went against it". REQ-104 counts beliefs not moved down by the down-step rule (2 of the last 4 against).
12. **The gate must-passes.** RECIPE.md:37 makes "the hook … at full marks" a must-pass, but the hook is not scored. Gate 1 (RECIPE.md:41) has no must-pass for two sources, advice or party, yet E5 (STORIES.md:92) and E7 (:94) expect gate 1 to stop the reel. topics/RULES.md:36 has a different must-pass set ("said out loud", not check 8). Say which set applies at each gate.
13. **D3 does not match REQ-17.** STORIES.md:79 "the only asks are the reel approvals". REQ-17 also lists cleanup lists, hand readings and notes. REQ-17 itself leaves out weekly look picks (REQ-56 scouts weekly) and the monthly rule PRs.
14. **Reels made before Phase D are never cleaned up.** Their files are in the old, read-only folder (MAKING.md:5), and cleanup only works in `studio/` (REQ-67). Say what happens to them, or that this is out of scope.
15. **The founder's note.** verdict.md:18, learning/CONTEXT.md:14 and COLUMNS.md:60 ("F") all suggest he edits host files. Say that the note comes only from the desk `NOTE` event (D).
16. **The desk has no answer for some asks.** approval.md:13-20 has nothing for a standing yes (REQ-121) or for changing the week page (REQ-21, W3).
17. **HOSTING.md is out of date (21 Dec).** REQ-63, REQ-103q, REQ-107, REQ-108 and REQ-126 all say they "live in" `agent/HOSTING.md`, but none is there. HOSTING.md:11 cron has no `apply-events` and no India-time conversion: on a UTC host, "08:00" runs at 13:30 India time.
18. **Second channel for every alarm.** REQ-103q says GitHub email is the second channel, but only the watcher can email. Say how a WhatsApp alarm that failed falls back. Also: GitHub sends a scheduled workflow's failure email to the user who last changed its schedule. If the bot or a build session commits the workflow, the founder gets no email. REQ-103a needs "the workflow is last edited by the founder's account" as a check.
19. **Event types are incomplete.** SYNC.md:49 has no type for `NO PR`, `NO LIST`, a look-pick yes, an override, "stop and ask", a standing yes or make requests. There is no field for when the cut was opened (REQ-86).
20. **The watcher fires every night.** REQ-103a fires on "no alarm check for 2 hours", but the alarm check runs only "07:00–23:00" (SYNC.md:15). The watcher needs the same window, or it alarms every night.
21. **Job files do not say pull and push.** S1 (STORIES.md:220) needs "every job file says the same" as SYNC.md. Only daily.md:12 says pull. verdict, graph, weekly, monthly and early-read say neither pull nor push.
22. **"Only desk.py counts" is honour-based.** SYNC.md:53 `by` = `desk.py` is a plain field that any process on the computer, the model included, can write. P2 and N4 cannot test that a forged event is refused. Add a check the model cannot fake, or state the limit openly in the PRD.

---

## 4. NICE findings

1. The STORIES.md area table (:20-41) has wrong counts: E 5 (has 7), P 12 (13), S 9 (12), O 15 (16), X 12 (15).
2. W7 (STORIES.md:300) is still marked "[proposed]", though the PRD says nothing waits for a yes.
3. READING_GUIDE.md:32 "Name the biggest single drop" does not match graph.md:14, where `drop_beat` is the beat that lost the most above its usual loss. READING_GUIDE.md:27 "Done at 7 days" vs "first reading on or after day 7".
4. verdict.md runs at the first pull after day 7, but the graph comes only at the next Monday or Thursday reading. Mark the graph part "pending" the way the follows half is.
5. REQ-94 is "to write" in BUDGET.md and is not yet in visuals/TESTS.md:24 either. Until it is, an agent reading only the pages would skip the founder's minimum difference.
6. SWAP.md:20 lets a follow-up take a slot "whatever that slot's kind". Say whether that includes a look-pair half, which REQ-14 protects only from trending bumps.
7. PRD §2 (PRD:33) says the local maker "only adds event files". It also writes readings, graphs and `reels/scripts/`.
8. At 20:00 the collated ping (REQ-90) and the "2 hours before deadline" alarm (REQ-103f) both fire for the 22:00 deadline. They could be merged into one message.
