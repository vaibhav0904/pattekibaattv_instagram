# Second independent review: PRD v2 and stories v2

Last updated: 22 Dec 2026 · written by a fresh reviewer that did not build the system; saved unchanged below the box

> **Checked by Claude before saving:** (1) `reels/MAKING.md` steps 10–12 and `agent/local/posting.md` still have the computer writing the ledger and shelf, and the PRD does not mark them "to fix": true. (2) REQ-117 ("never a third reel without the founder's yes") reverses his 16 Dec 2026 rule in the old pipeline ("Never more than 2 reels a day … No extra slot, ever"): true. (3) A noon reel's deadline (08:00, 4 hours before) comes before the 09:30 ping: true. Nothing in this review has been acted on yet.


Reviewed 22 Dec 2026 by a reviewer who did not build the system. Read only. The only files written were this one and `tests/TRACE.md`, which `build_trace.py` rewrote (output: "131 requirements, 151 stories, 121 cases; not run: 119, partly: 13, passed: 7, stale: 12"). No `.env` or credential file was opened.

**What I read:** `AGENTS.md`, `decisions/PRD.md`, `decisions/LOG.md`, `tests/STORIES.md`, `tests/TRACE.md`, `tests/CONTEXT.md`, `tests/cases/system.md` (all of it), parts of `tests/cases/rehearsal.md` and `unit.md`, `tests/runs/2026-12-22-story-review.md` (sections 2 and 3), every file in `agent/` (CONTEXT, HOSTING, jobs/*, local/*), `week/*.md`, `data/COLUMNS.md`, `data/CONTEXT.md`, `reels/MAKING.md`, `learning/PLAYBOOK.md`, `learning/BUDGET.md`, `topics/RULES.md` (scoring lines), `topics/TRENDING.md`, `reports/FORMATS.md`, `_tools/CONTEXT.md`, `_tools/hooks/pre-commit` and `pre-push`. From the old pipeline: `instagram/analytics/jobs/JOBS.md`, `instagram/packaging/PACKAGING.md`, parts of `instagram/schedule/SCHEDULE.md`.

**The short verdict.** v2 closes most of the big holes in the first review on paper: there is now an approval desk, a one-writer sync design, alarms and a learning-health page. But the one-writer design is contradicted by five pages that already exist and are not marked "to fix". The approval timings don't work together: the morning ping comes after the noon reel's deadline. Business Suite is not allowed to unschedule a reel, yet three requirements need it to. The learning-health and minimum-difference rules are too weak for the real numbers: about 1,600 views and 0 to 9 follows a reel. At that level they will raise false alarms and declare false winners. No requirement covers a reel that appears on Instagram without a yes, and the computer side has no alarm path at all.

---

## 1. Contradictions (must fix)

Each one is two texts that cannot both be true.

| # | Contradiction | Text A | Text B | Suggested fix |
|---|---|---|---|---|
| C1 | **The one-writer rule against the pages that exist now.** The PRD points to these pages for REQ-23, 27, 29 and 31 without "to fix" | REQ-97: "The hosted agent is the only writer of the ledger and of every shared page (shelf, week page, bank, playbook). The computer never edits them" | `reels/MAKING.md` steps 10–12: "`python -I _tools/ledger.py add …`", "Put it on the shelf … `week/SHELF.md`", "Push the four text files and the ledger row". `agent/local/posting.md`: "Then set `status` = scheduled and `release_at` in the ledger". `data/COLUMNS.md`: "M = the making job … R = the reading (agent or Claude locally) … C = the cleanup", with M and C owning `status`, `release_at`, `slot` and `files_deleted_on`. `data/CONTEXT.md`: ledger owner "Shared by column". `week/CONTEXT.md`: `SHELF.md` owner "Making job". `agent/jobs/daily.md` step 6: "the making job adds the trending reel's ledger row" | Mark all six as "to fix" in the PRD. Rewrite `COLUMNS.md` so every column's writer is the host, and each one names the event type it comes from |
| C2 | **What the computer may push** | REQ-97: each local action "adds one new event file … in `data/events/`" (a reading is one of those events). S4 and U-S1: "only add new files under `data/events/` or `data/readings/`" | `MAKING.md` writes `reels/scripts/<film>/` (script, shots, research, beats), which the host needs for REQ-27 and REQ-39. `readings.md` and the hand reading write `data/graphs/`. A re-cut changes `script.txt` and `beats.csv`, so those files are edited, not only added | Define the computer's write area precisely: `data/events/` (new files only), `data/readings/` and `data/graphs/` (new files only), and `reels/scripts/<film>/` (the computer is their only writer; the host never writes there). Make REQ-97, S4 and U-S1 say the same |
| C3 | **The founder's own changes against one writer** | REQ-21 and W3: "the founder may change [the week page], and later runs keep his change". `COLUMNS.md`: `founder_note` is written by F | REQ-97: "A local commit that edits a shared file is refused by the hook." The founder works on the computer | Say how the founder changes a shared page: a "founder change" event, or a pull request from the computer on a branch. The hook allows a branch; it refuses only direct commits to `main` |
| C4 | **Rule text and data in the same file** | REQ-73: rule pages "change only by pull request … branch protection refuses a direct push to them" | `learning/PLAYBOOK.md`: "owner: the agent (status rules: the founder)". The status rules and the belief rows the agent edits daily are one file. `week/PLAN.md` holds both the slot rules and the current 9/3/2 split, which REQ-18 and `weekly.md` step 2 change every Monday | Split them: status rules go to their own rule page, and the current split goes on the week page or a data file. Otherwise either the agent's daily edits are refused, or the rules change without a pull request. A rule pull request open against a file the agent edits every day will also conflict at merge time |
| C5 | **Chat decisions** | REQ-65: a decision on WhatsApp "is turned into a pull request … it takes effect when he merges it" | `agent/CONTEXT.md`, which is **not** marked "to fix": the agent changes by itself "A change the founder decided in chat, on the page it changes". `questions.md` step 4: "his decision is the yes: make the change on its page the same day" | Mark `agent/CONTEXT.md` "to fix" as well |
| C6 | **Business Suite may only schedule, yet must unschedule** | REQ-91: "does only two things: schedule approved reels and read insights. Anything else is refused" | REQ-14: a bump sends an already-planned reel back to the shelf, which unschedules it if it was scheduled ahead. REQ-31: "a mismatch is undone". REQ-87: a caption change after the yes voids it. Case R43: "the wrong schedule removed and set again" | Allow three actions: schedule, unschedule or reschedule **a reel this system scheduled**, and read insights. Everything else is refused |
| C7 | **A third reel a day** | REQ-117 and `week/PLAN.md`: "A third daily reel is a phase 1 test … It needs the founder's yes" | The founder's own rule, recorded in the old `instagram/schedule/SCHEDULE.md`: "Never more than 2 reels a day … No extra slot, ever … the 13 Dec 'experimentation plus one more' allowance … is withdrawn" (16 Dec 2026). `decisions/LOG.md` does not record it as superseded | Ask the founder. Either REQ-117 becomes "never a third" or the log records that his 16 Dec rule was changed |
| C8 | **The AI label, the upload file and the cover** | REQ-85: "Instagram's AI label". REQ-87: "a fingerprint of the video file" | Old `packaging/PACKAGING.md`: the caption line "stands in for Instagram's 'AI info' label, which the desktop composer does not offer". "The small upload file (under 10 MB) is used for Meta's browser upload". "A scheduled reel's cover cannot be changed from desktop" | Drop the label requirement, or name how it is set. Fingerprint **the exact file uploaded**, not the master cut. A cover change after scheduling means unscheduling (see C6) |
| C9 | **The bump cap** | REQ-14 and D4: "at most two bumps a week" | `week/PLAN.md`: "The cap on trending bumps (two a week) moves by the same rule" | Pick one rule and delete the other |
| C10 | **Slot moves: REQ-18 or REQ-94?** | REQ-18: a move happens on wins and misses (3 of 4, or 4 in a row) | REQ-94: "a slot move is decided only when the difference is at least 30% and each side has at least 5 follows". A slot move has no "sides" | Say whether REQ-94 applies to slot moves and how. Recommended: REQ-18 alone, with the 500-view fix in G11 |
| C11 | **Which "groups" hold slots** | REQ-06: Manoj and Sonu "gain or lose slots by the slot rule". REQ-116: "No group goes below one slot". R83 expects "one slot from ambition to Sonu" | `week/PLAN.md`: 9 money, 3 ambition, and 2 "Tests: a look pair's challenger half, a Manoj or Sonu reel, or a visual-first reel". Two test slots cannot give Manoj, Sonu, the look challenger and visual-first one slot each | List the groups that hold slots, and how the test slots are shared among them |
| C12 | **Deadline against ping times** | REQ-89: "no yes by 4 hours before its slot" means not posted. Slots are 12:00 and 18:00 (`PLAN.md`), so the deadlines are 08:00 and 14:00 | REQ-90: collated pings at 09:30 and 20:00. The 09:30 ping always comes after the noon reel's deadline. REQ-103f fires **at** the deadline ("4 hours before"), when nothing can be done; R41 confirms "at 08:00 … an alarm" | Add a warning before each deadline (for example at the 20:00 ping the night before, and at T-8 h), and move or add pings so each deadline has one before it |
| C13 | **The email fallback needs a secret the host may not hold** | REQ-63: a failed send "is retried, then sent by email" | REQ-78 and O14: the host holds **only** "the token, the repo key, the insights-only login and the WhatsApp link" | Add the email-sending credential to REQ-78, or send the fallback through the GitHub watcher's email |
| C14 | **A health measure stricter than the rule it checks** | REQ-104: proven beliefs "kept holding (no counted reel against them in the month)" | `PLAYBOOK.md`: proven allows "at most 1 against among its last 6" | Measure "a proven belief that met a down-step condition", not "any reel against" |
| C15 | **Gate 2** | REQ-25: "18 of 24 **and** every must-pass" | `MAKING.md` step 9: "Under 18: no slot" (no must-pass) | Fix `MAKING.md` |
| C16 | **"Quiet weeks need nothing from the founder"** | REQ-17: nothing "except the reel approvals" | Until Phase C, the hand reading runs "in the founder's own logged-in browser" every Mon and Thu at 10:00 (`hand-reading.md`). The cleanup list needs his yes (REQ-67). The role table says he "writes a note per reel" | List everything a quiet week asks of him |
| C17 | **Studio paths** | `MAKING.md`: heavy files in `studio/making/<film>/`, and the cleanup "deletes the reel's `studio/making/<film>/`" | `SHELF.md`: "The video files are in `studio/shelf/<film>/`". REQ-96 backs up "the shelf" | Use one path, or say when files move from making to shelf, and what the cleanup and the backup cover |

---

## 2. Gaps in the PRD

Things real operation needs that no requirement covers.

### Must fix

- **G1. A reel on Instagram that the system did not approve.** Nothing compares the account's actual posts (in the daily pull) with the ledger and the yes events. The old folder's S174 to S185 will post in late December ("they get ledger rows when they post", `LOG.md`), but no requirement says who creates those rows or how they are tagged. A reel posted by hand from the phone, by the old pipeline or by mistake goes unnoticed. That is the strongest check on REQ-81 there could be. Add: every media ID in the pull with no "scheduled" event gets an alarm and a ledger row marked "outside the system".
- **G2. A yes that the model writes itself.** REQ-86 says only words the founder types count. But at the desk, Claude Code (the model) writes the event file, and nothing stops a model from writing a yes event (an error, or text it was tricked by). Require that a small script (for example `_tools/desk.py`) reads the founder's typed line straight from the keyboard and computes the fingerprints. Posting then accepts only events that script wrote. Also record that the cut was opened, and how long before the yes, so "watch the cut" is visible on the record.
- **G3. Which decision is valid on which channel.** Only the reel yes is settled (desk only) and rule changes are half-settled (pull request; open question 2). No requirement says where these are given:
  - the go-ahead to make a trending reel or a hit follow-up;
  - the cleanup list (REQ-67 says "at his computer", but `cleanup.md` says "send the list to the founder");
  - a "stop and ask" (REQ-102) and an override (REQ-53);
  - "I am away" (REQ-92) and a standing yes;
  - a group going below one slot (REQ-116) and a third reel (REQ-117);
  - a look pick (REQ-56, "at his computer").

  One table is needed, with the type, the channel and how it is recorded.
- **G4. Making a trending reel or follow-up.** `daily.md` step 6 still asks for a yes, on chat, before making. Under v2 nothing says:
  - whether making a trending reel needs a go-ahead;
  - how the computer learns it must make one (it has no trigger, see G5);
  - how the 48 hours are split between making, the desk and scheduling.

  The same holds for hit follow-ups (REQ-28). The 48-hour window depends entirely on the computer being on and the founder being at it, and no requirement says what happens when he is not and has not declared away mode.
- **G5. Nothing starts the local jobs, and nothing says how far ahead reels are scheduled.** Local jobs run "when the computer is on" (`making.md`, `posting.md`), which is not a trigger. "The shelf … is the buffer: a day with the computer off costs nothing" (PRD section 4) is true only if approved reels are already scheduled in Business Suite days ahead. But:
  - REQ-89 and REQ-19 fill a missed slot "from approved reels", which needs the computer at 08:00 or 14:00;
  - away mode (REQ-92, R60) expects shelf reels to be scheduled while the founder is away.

  Set a scheduling horizon (for example: every approved reel planned for the next N days is scheduled at once). Say what starts posting, the desk reminder, the cleanup and the hand reading on the computer.
- **G6. When the host checks for alarms.** "WhatsApp at once" needs a job running at that moment. The host runs at 08:00 (pull and daily), Mon and Thu 10:00, about 22:00 (nightly), plus 09:30 and 20:00 (pings, to write). Nothing runs at 14:00 for the evening deadline (REQ-103f), and no regular check covers a sync failure in the afternoon. Add a table of host run times, or an hourly alarm check.
- **G7. Failures on the computer side make no sound.** The founder said "if something fails, we should raise an alarm", but every alarm in 5.17 is raised by the host or the watcher. These all go unreported:
  - a yes event the computer could not push;
  - a posting failure, or a read-back mismatch (REQ-31 says "reported", but to whom and how?);
  - local hooks that are off;
  - the computer off for five days;
  - the desk not opened while reels wait.

  Add host-side checks: no event from the computer in 48 h; a reel due in 24 h with no "scheduled" event; a yes with no "scheduled" event after N hours. Add a local "failed" event type the host reports.
- **G8. The alarm channel itself.** Every "WhatsApp at once" alarm depends on open question 5 (whether the agent may message first outside WhatsApp's 24-hour window). If it may not, almost every alarm in 5.17 is silent. Make "a second channel chosen and tested" a Phase C exit condition. Only REQ-103a has a channel outside the host today.
- **G9. Can GitHub enforce REQ-73, and whose name is on the host's commits?**
  1. Branch protection and rulesets on a **private** repo need a paid GitHub plan (Pro or Team). On GitHub Free they cannot be turned on. Check the founder's plan.
  2. Classic branch protection works per branch, not per file. It cannot refuse a push to `topics/RULES.md` while letting a push to `data/ledger.csv` through on the same `main`. Path rules need push rulesets, which have their own plan limits. The fallback is a GitHub Action that raises an alarm on any direct commit to a rule page.
  3. REQ-78 gives the host "a GitHub key for this one repo". A deploy key cannot open pull requests. A personal token acts **as the founder**, so the agent could merge its own pull request and "merged by the founder" proves nothing. The host needs its own identity (a bot account or a GitHub App) with no merge right on rule pages.
  4. GitHub's own secret scanning and push protection were raised in the first review. They are still not a requirement, and on private repos they may need a paid add-on.
- **G10. Learning health will raise false alarms.** REQ-104 alarms when "a measure [is] worse two months running", with no minimum change and no minimum number of reels. The numbers are small: the most follows on any reel is 9 (`PLAYBOOK.md` P-14), and R73's forecast error goes 0.30 → 0.42 → 0.55 follows. With five measures, chance alone makes at least one of them "worse two months running" most months. Each measure needs:
  - a minimum count before it is judged (for example 20 reels; 5 hit flags);
  - a change larger than its noise;
  - a comparison with a naive baseline (for example "every reel gets the usual follows"). Without the baseline, "forecast error" says nothing about whether the forecasts help;
  - a rule for an empty month (no hits, no trending passes).
- **G11. The 500-view floor leaves out the worst reels.** REQ-18 counts only reels "with … 500+ views", and REQ-47 says "a reel under 500 views does not count". So a group whose reels flop never builds misses and never loses a slot, and a belief that leads to flops can never be dropped by them. The floor makes sense for graph and follow-rate readings, which are noisy at low views. It does not make sense for views-based verdicts, where low views **is** the result. Recommended: a reel under 500 views counts as a miss, or as "against", for views-based decisions.
- **G12. REQ-18 is still incomplete.**
  - Where does a slot go when a group loses one and nobody gains?
  - Which group wins when two qualify to gain?
  - Is "above" judged on views, follows, or both? The verdict has two halves (`COLUMNS.md`: "for example `above/below`").
  - "A miss is below the usual reel" (under 1.0×) is not the verdict band "below" (under 0.67×). That asymmetry is probably not intended: half of all reels fall under the median, so four in a row happens often by chance. In 9 money reels a week, a run of four below-median reels is likely within a few weeks.
  - Which groups exist (C11)?
- **G13. REQ-94 is too weak.** "Each side has at least 5 follows (or 300 views at day 7)": at about 1,600 views a reel, the 300-view option is always met, so the follows floor never applies. And 30% on 5 to 9 follows is within noise. R74 calls flat-2d 9 follows against 6 "50%, a proposal", but 9 against 6 is well within chance for counts this small. Use a simple count test (for example the smaller side needs at least 15 follows, and the ratio is at least 1.5), or a fixed table of the follow counts that settle a test.
- **G14. Event files: their format and order.** "Applying an event twice changes nothing" (REQ-97) needs:
  - a unique event ID and a record of which events are applied (where is it kept?);
  - an order rule when events disagree: a YES then a re-cut; a YES then a NO; two YESes at two desks;
  - one clock: whose time counts, in India time;
  - what happens to an event for a film the host does not know yet;
  - an agreed format: type, film, time, machine, fingerprints, words.

  None of this is written, and REQ-97 cannot be built or tested without it.
- **G15. Facts go stale on the shelf, and a yes never expires.** A reel can wait 8 weeks (REQ-20) after its yes. Tax and PF numbers change, and the Union Budget on 1 February is the obvious case (`CALENDAR.md`). Nothing re-checks the facts before a reel is scheduled, and nothing ends an old yes. Add: a reel whose yes is older than N days, or whose topic was hit by a calendar event, goes back to the desk with its facts re-checked.
- **G16. How the founder and build sessions change anything.** With the hook refusing local edits of shared pages (REQ-97) and direct pushes of rule pages (REQ-73), a session like the one that built Phase A cannot work. Require: work on the computer that is not a job goes on a branch, as a pull request. The hook allows it there.

### Should fix

- **G17. Restoring a damaged file.** REQ-110 "names the last good version" but says nothing about how to restore it, or who does. Better: make the ledger rebuildable from pulls, readings and events (one command). Then a restore is a rebuild, and the rebuild doubles as a check of REQ-97.
- **G18. Two jobs at once.**
  - Two host jobs on one clone (the 08:00 pull and daily run, or a change notice during the nightly) hit git's lock.
  - Two Claude Code sessions on the computer (the desk and making) do the same.
  - REQ-80's "only one of them runs at a time" has no mechanism. A lock file with a heartbeat, or a check of the last commit's author, is needed.
- **G19. The host down for several days.**
  - Catch-up order: apply events oldest first, then the pulls, then verdicts. Not written.
  - REQ-102's limits (10 playbook rows, 5 notices) will trip on any real catch-up. Say that a late run may exceed them, after one ask.
  - REQ-37 leaves 48-hour numbers blank if the pull is more than 4 days late. A host down for 3 days loses them for about 6 reels. Decide whether that is accepted.
  - Meanwhile the computer works from a week page and shelf that may be days old.
- **G20. Delay between a yes and the host seeing it.** The computer pushes "at end of job" (REQ-72), and a desk session may stay open for hours. Require that the desk pushes each yes at once, and that pings and alarms pull and apply events before they speak. Otherwise the 20:00 ping lists reels the founder approved at 15:00, and the alarms fire falsely.
- **G21. Problems on Instagram's side.** Nothing notices:
  - a reel removed, muted or restricted (a known ID missing from a later pull, or its views stuck);
  - an account restriction;
  - a sudden fall in reach.

  REQ-103h covers only "every reel at 0 views".
- **G22. Costs.** REQ-109 covers only the host. Voice and picture generation in the studio (Phase D) and Claude Code use on the computer are likely the larger, more variable costs. "Spend logged per job" does not say where the figure comes from. At 100%, "only the pull, the nightly update and the alarms run", so the collated pings (REQ-90) stop and reels start missing their deadlines. Keep the pings.
- **G23. What the pause switch covers.** REQ-101 is about hosted jobs. Does `PAUSE` stop local posting and the desk? Does it stop the pings (same problem as G22)?
- **G24. The shadow week has no pass mark.** REQ-111 and Phase E ("the shadow week passed") compare choices "with the old pipeline's" but say nothing about what result passes.
- **G25. Meta's rules.** Two risks are open, and neither has a requirement or a recorded decision:
  - browser automation of Business Suite in the founder's logged-in session (REQ-31, REQ-35);
  - an AI agent using an "insights-only" person login.

  Also choose a token type that does not lapse every 60 days, if Meta's setup allows one. That would make REQ-103c rare rather than routine.
- **G26. YouTube and Facebook after the switch.** The old daily job "rebuilds the shared numbers (… the Google Sheet and the 'Needs you' list)" for every platform (`JOBS.md`), and the old pipeline posts the same reels to YouTube. REQ-118 only stops jobs being switched off by accident. It does not say how studio-made reels (Phase D) reach YouTube, or what feeds the shared numbers.
- **G27. Uneven reel ages.** With one 08:00 pull:
  - a noon reel's "48-hour" number is really 68 hours old, and an evening reel's is 62 hours (and its 7-day number about 188 against 182 hours);
  - follows come from Mon and Thu readings 7 to 10.5 days after posting;
  - the hit flag compares a 2–3-day number with a 7-day usual.

  Record each number's true age, and use follows at a set age, or adjusted for age. Forecast error (REQ-104) mixes ages today.
- **G28. The 5% follower alarm at 40 followers.** REQ-103h: "followers down more than 5% in a day". At 40 followers that is 2 unfollows. Add a floor (for example 5% and at least 20 followers).
- **G29. A pull run twice on one day.** REQ-106 allows any job to run twice, and REQ-36 says raw pulls are "never edited". A second pull must write a new file or refuse; it must not rewrite `data/pulls/<today>/`.
- **G30. Packaging details, and what is kept.** REQ-85 should take its rules from the old `PACKAGING.md`:
  - the fixed closing line;
  - 1 or 2 topic hashtags plus #pattekibaat, never #viral;
  - no first comment;
  - Devanagari on-screen captions;
  - the upload copy.

  REQ-66 keeps only the four text files, so the caption and cover are lost at cleanup. Both are needed later, to check a yes and to learn from caption tests. Keep `caption.txt` and the cover's text.
- **G31. The founder's note.** The role table says he "writes a note per reel" and `founder_note` exists, but no requirement says when (at the desk?), where (an event?), or what happens if he writes none.
- **G32. Follow-ups in away mode.** REQ-92 skips trending, but case R60 also expects "no follow-up is made". Put it in REQ-92 or remove it from the case.
- **G33. Who watches the watcher.** If the GitHub Action is turned off or fails to start, REQ-103a is silent. GitHub's scheduled runs can also start 10 to 30 minutes late, which makes X1's "by 10:30" fragile. Add a weekly "watcher alive" line in the weekly summary, and allow more time.

### Nice

- **G34.** Read comments (read only) as evidence: score lines already cite "a real comment" (`RULES.md`), but no job collects them.
- **G35.** Each verdict should record the rule versions it used (score weights, status rules), not only the usual reel (Z7).
- **G36.** `data/events/` will reach thousands of files a year. Exempt it from the "unlisted page" check, and decide on a roll-up.
- **G37.** The old pipeline's 24-hour "fresh read" was dropped, and the log does not say so on purpose (first review item 30, still open).
- **G38.** Privacy note: Agent37 holds a full copy of the repo and the WhatsApp thread. Record what it keeps and for how long.

---

## 3. Requirements too vague to build or test

| REQ | What is vague | What would make it testable |
|---|---|---|
| REQ-03 | "A milestone missed by more than half" | "Followers on the milestone date under 50% of the milestone (for example under 250 on 21 Jan 2027)" |
| REQ-08 | "27 made, 21–26 reworked, under 21 dropped" | Give the scale: "out of 35; 27 or more made" (as `RULES.md` says) |
| REQ-10 | "when its belief is dropped" | Which belief: the one the topic's forecast leans on (`forecast_reason`)? |
| REQ-17 | "need nothing from the founder" | List the founder's quiet-week tasks (C16) |
| REQ-18 | Window, groups, views or follows, loss with no gain (G12) | See G12 |
| REQ-41 | "a careful reading", "matches" | Name the F2 tolerance in the requirement |
| REQ-43 | "losing more than usual" | By how much: points over the beat's median loss? |
| REQ-50 | "where our reels disagree" | How many counted reels against |
| REQ-52 | "which score lines predicted results" | The method (for example rank correlation with 7-day follows) and the minimum number of reels |
| REQ-56 | "scouted weekly" | What counts as a scouted entry, and how many a week |
| REQ-57 | Skip, hook hold, watch time and follows | How they combine when they disagree. Which one decides? |
| REQ-59, V10 | "a repeated loss at one kind of shot" | How many reels; how big a loss |
| REQ-75 | "a problem in an unrelated page" | Which checks block the data push (secrets, size) and which only report (dates, listing) |
| REQ-80 | "does not follow the folder reliably" | A measure: for example 2 failed rehearsal cases, or 2 wrong runs in a week |
| REQ-87 | "a fingerprint of the video file" | The uploaded file (C8); the hash type |
| REQ-92 | "When the founder says he is away" | Where he says it (desk or WhatsApp) and what is recorded |
| REQ-94 | "(or 300 views)", 30% | G13 |
| REQ-96 | "a second copy off the laptop" | Where, how often, how soon after making, and whether it is encrypted |
| REQ-102 | "Each job writes only the files on its 'Writes' list … the hook checks" | How does a git hook know which job made the commit? For example a required `job:` line in the commit message, checked against `agent/SYNC.md` |
| REQ-104 | All five measures (G10); "learning-health line" (REQ-61) | Minimum counts, noise band, baseline, empty-month rule |
| REQ-105 | "below usual" | Views, follows, or the verdict band? "Made topics" in what time window? |
| REQ-109 | "spend logged per job" | The source of the figure, and which costs (G22) |
| REQ-110 | "checked for shape" | The checks: header, column count, ID uniqueness, date format, row count not falling |
| REQ-111 | "compared with the old pipeline's" | A pass mark (G24) |
| REQ-114 | "pass their checks" | Only the ledger and folder checks exist. Name the bank, playbook, week and shelf checks, to write |
| REQ-90 | 09:30 and 20:00 | Fine as text, but fails against REQ-89 (C12) |
| REQ-103n | "repeated only if still true the next day" | When the next day's repeat is sent, and what "still true" means for one-off alarms (a refused push) |

---

## 4. Story problems

### Must

- **S4: the path list is wrong.** "The computer's commits only add new files under `data/events/` or `data/readings/`" contradicts REQ-97 (events only). It also forbids `reels/scripts/<film>/`, which making must push (C2). Fix together with REQ-97.
- **W3: the one-writer rule forbids it.** "A change I make is kept by later runs." No story says how the founder makes that change (C3). As written, W3 can pass only by breaking S4.
- **P2 and O5: batch approval.** P2 (and R39 line 4) refuse a line naming "more than one film". REQ-92 and O5 rely on approving a batch before leaving. Say "one `YES <film>` line per film; several lines in one sitting are fine".
- **P7 and X6: they test the deadline only after it has passed.** Neither checks that the founder was warned while he could still act (C12). The alarm in R41 fires at 08:00 for the noon slot, after the 09:30 ping could help.
- **P12: timing is not tested.** "At 09:30 and 20:00 one WhatsApp message …". It should also check that every waiting reel appears in a ping before its deadline, and that a yes given earlier the same day is not listed (G20).
- **Q2: one half can never fail.** "How many hit flags were still above usual at 7 days": a hit is 3× usual at about 48 hours, and views only grow. So every hit is at least 3× usual at 7 days, which is "above" on views. R72 checks this ("T015 … still above"). Measure hits on **follows** at 7 days, or on 7-day views of at least 3× usual.
- **Q5: the minimum difference lets noise through.** It tests REQ-94 as written, and REQ-94 is too weak (G13). R74's "9 against 6 is a win" would pass a rule that declares chance a win.
- **Q8: false alarms.** "A learning-health measure worse two months running raises an alarm". With no noise band, this story passes on false alarms (G10).
- **REQ-28 is in effect untested.** Its stories are H1 (a follow-up is proposed) and D6 (collisions). Nothing checks that the follow-up is "made from the hit's kept script within 48 hours of the flag". Add a story.
- **E5 tests only one third of REQ-26.** "`research.md` lists two independent sources for each number." Nothing tests "no advice; no party or leader". U-E5 tests a single-source number only.
- **No story for G1, G2 and G7** (a post on Instagram without a yes; a yes not written by the desk script; failures on the computer side). See section 6.

### Should

- **E2** checks "the beliefs it used" but not "the beliefs this reel tests", which REQ-24 v2 added. Q6 covers that only through the verdict.
- **S5** says "refused by GitHub", but R51 uses "a pre-receive hook standing in for branch protection" (`system.md` harness table). That proves the stand-in, not GitHub's setting (G9). Add a live check on the real repo.
- **X1:** "by 10:30" and "by 23:45" leave 30 and 15 minutes. GitHub's scheduled runs can be late by more than that (G33).
- **X8:** 5% at 40 followers is 2 unfollows (G28).
- **X12:** only R65 tests it, and only for the pull alarm, and only "cleared next day". Nothing tests "repeated if still true the next day", or the cleared line for any other alarm. Yet section 5.17 says "Each alarm has a case that makes the failure happen on purpose". X5, X6 and X9 have no "fixed" case.
- **O4:** "at 100% only the pull, the nightly update and the alarms run". Add "and the collated pings", or approvals stall (G22).
- **O5:** "only reels I approved before leaving are scheduled". It doesn't say who schedules them while he is away (G5).
- **O13:** its only case is R50, which tests two agents running at once being reported. Nothing tests the story's main claim, "Switching from Hermes to Claude Code changes no file in the repo".
- **Q3:** follows REQ-104's measure, which is stricter than the status rule (C14).
- **Q10:** "A push is refused if a job changed a file outside its 'Writes' list" cannot be built until there is a way to know which job made a commit (section 3, REQ-102). And `weekly.md`'s current Writes list leaves out writes its own steps make (step 2 moves slots; step 4 adds playbook guesses). The hook would refuse the real weekly job.
- **Z1:** "a page compares its choices with the old pipeline's" passes with any comparison. It needs a pass mark (G24).
- **Z3:** tests only the hand-over at the switch. REQ-29 is about the ongoing period before Phase D, when reels are "made in the old folder but chosen, tagged and recorded here". No story checks that a reel made in the old folder this week gets its row, tags and four text files here.
- **W9:** "When I override a rule …". It doesn't say where the override is given, or whether an override of a rule page is a pull request (G3).
- **A3:** "missed by more than half" is untestable until REQ-03 is defined.
- **C6 and V4** still only check that something exists. C6 passes if every source is "not reached". Add "at least N sources read, or an alarm" (REQ-105's 14 days). V4 passes with one low-effort entry a week.
- **I2 and V11** still share R36 (TRACE: I2 → R24, R36), although R36 is a visual test. Keep R36 only on V11.
- **B2** still lists R09, which writes `TEST_GROUPS.md`, not `VIEWER.md`. U-B2 was added, but R09 should be dropped from B2.

### Nice

- **I1 and W7** overlap. I1 is the behaviour and W7 the written rule; keep both, but W7's "a script computes" duplicates R83.
- **J3**'s "Each such change" can't be checked for completeness. J4 (one line per notice) carries it.
- **K3**'s "nothing changes before I merge it" should say "no rule page"; `LOG.md` does change the same day.
- **Seven stories can only be checked live or in Phase D** (F2, V3, O8, O9, O11, O12, O14). TRACE shows them "not run (live)". Phase A's acceptance ("Every story passes in a sandbox") can never be met while they count. Either exclude live stories from Phase A, or say so in section 8.

### Coverage spot-check (TRACE pairs I checked by hand)

| Pair | Finding |
|---|---|
| REQ-28 → H1, D6 → R02, R03 | Wrong target. R02 only proposes a follow-up; R03 resolves a collision. Neither checks "made from kept script" |
| REQ-26 → E5 → U-E5 | Partial. Only the two-sources half |
| REQ-85 → P8 → R45 | Partial. R45 tests a missing cover and AI line only, not hashtags, caption format or the quality checks |
| REQ-103n → X12 → R65 | Partial (above) |
| REQ-73 → S5, N3 → R25, R51 | R51 tests a stand-in hook. R25 is the viewer-proposal case, which tests that a rule change becomes a proposal, not branch protection |
| REQ-92 → O5 → R60 | The case adds "no follow-up", which is not in the requirement |
| REQ-89 → P7 → R41 | Matches the requirement, but shows the C12 flaw (alarm at 08:00, after the deadline) |
| REQ-18 → I1, W7 → R83 | Matches, but R83's "one slot from ambition to Sonu" depends on Sonu being a slot-holding group (C11) |
| REQ-104 → Q1–Q3 → R72 | Matches the requirement, but locks in the hit-flag measure that cannot fail (Q2) |
| REQ-94 → Q5 → R74 | Matches the requirement. The requirement is the problem |
| REQ-77 → O12 → U-O9 | OK (U-O9's second check is the memory line) |
| REQ-116 → W6 → R82 | OK |
| REQ-46 → W8 → R11 | OK (stale) |
| REQ-97 → S4 → R42, R48, R49 | OK for the ledger, but no case covers an event applied out of order or for an unknown film (G14) |

---

## 5. The earlier review's items: closed, partly or open in v2

### Its section 2 (gaps in the PRD)

| # | Item | v2 | Why |
|---|---|---|---|
| 1 | Graph timing against readings | Partly | REQ-40 is fixed ("first reading on or after day 7"). `agent/jobs/graph.md` still says "7 days after a reel" (marked "to fix") |
| 2 | Roll-up against raw data | Partly | REQ-70 is fixed. `_tools/CONTEXT.md` rule 9 still says "Daily reports and raw pulls older than 90 days are folded" |
| 3 | Pull requests against chat decisions; no list of rule pages | Partly | REQ-65 and REQ-73 are consistent now, but `agent/CONTEXT.md` (not marked) and `questions.md` still say "change it on its page". The rules list waits for `agent/SYNC.md` (to write). C4 adds a new problem: rule and data share files |
| 4 | Wrong Writes lists | Partly | REQ-102 says "job files (to fix)". `weekly.md` and `monthly.md` are unchanged, and the hook would refuse them |
| 5 | 08:00 pull against the 10 AM rule | Open | Open question 7; nothing decided or logged |
| 6 | How the yes travels | Closed (design) | The desk is local, the yes is an event, posting is local. The new problem is that the model writes the event (G2) |
| 7 | Where he watches the reel | Closed | REQ-32 |
| 8 | What the yes is bound to | Partly | Re-cut and caption are covered (REQ-87); a partial yes is `CHANGE`. Missing: yes expiry (G15), the upload file (C8), and an "approved" status or yes columns in `COLUMNS.md` (status still has no "approved") |
| 9 | Deadline and lead time | Partly | REQ-89 exists. Pings fall after deadlines (C12); a trending reel's lead time is unplanned (G4) |
| 10 | Packaging | Partly | REQ-85 exists (page to write). The AI label can't be done that way (C8); first comment, hashtag and closing-line rules are not named (G30) |
| 11 | Checking the schedule | Partly | REQ-31 read-back and REQ-117 are there. REQ-117 contradicts the founder's 16 Dec "never a third" (C7) |
| 12 | Limits on the local Business Suite session | Partly | REQ-91 exists but is too tight: it forbids unscheduling (C6) |
| 13 | When each side pushes | Partly | REQ-72 and REQ-97 say what should happen. `SYNC.md` doesn't exist, and `posting.md`, `cleanup.md` and `hand-reading.md` still say nothing about pushing. Founder edits and build work have no path (G16) |
| 14 | Several writers on one file | Partly | Solved in design (REQ-97), contradicted by six current pages (C1, C2) |
| 15 | One bad page blocks every push | Partly | REQ-75 (to change); `pre-push` still runs the whole check and blocks |
| 16 | GitHub-side enforcement | Partly | REQ-73 names branch protection, but it may not exist on the plan and can't work per file (G9). Secret scanning is still absent |
| 17 | Alarm for silence | Closed | REQ-103a and the watcher (watcher self-check: G33) |
| 18 | Run twice; catch-up | Closed | REQ-106, REQ-107 (catch-up order: G19) |
| 19 | Time zones | Closed | REQ-108 |
| 20 | API version, token, metrics, rate limits, insights login, Meta's terms, pull never run live | Partly | REQ-93, 103c and 103d are added. Rate limits, the insights login hitting 2FA or a logout, Meta's terms (G25), and a first live pull are still not requirements |
| 21 | Too few views to judge | Partly | REQ-94 exists, but the 300-view option and the 30% bar don't protect against noise (G13) |
| 22 | Costs | Partly | REQ-109 and 103l exist. The limit is not set, the source of spend is vague, studio costs are out of scope, and pings stop at 100% (G22) |
| 23 | The founder away | Partly | REQ-92 exists. Scheduling while away, and an undeclared absence, are unsolved (G5, G4) |
| 24 | Damaged data and recovery | Partly | REQ-110, REQ-96 and REQ-100 are added. There is no restore step (G17) |
| 25 | Agent misbehaving | Partly | REQ-101 and REQ-102 are added. The hook can't identify the job, and the one-at-a-time lock has no mechanism (G18) |
| 26 | Agent accuracy | Partly | REQ-104 exists, but its measures are noisy, one can't fail, and there is no baseline (G10, Q2). The accuracy of answers to the founder is still unmeasured |
| 27 | First live week | Closed (pages to write) | REQ-111 to 115 and REQ-118. YouTube supply after Phase D: G26. Shadow pass mark: G24 |
| 28 | Usual reel definition per verdict | Closed | REQ-45 and Z7 |
| 29 | Failed report delivery | Partly | REQ-63 exists. The email credential isn't allowed on the host (C13), and the 24-hour window is still open (G8) |
| 30 | Smaller items | Partly | AGENTS.md yes: closed (REQ-95). Third reel: closed but contradicted (C7). Swatch job: partly (a scouting job is required; making the swatch still has no job). Fresh read dropped: open (G37) |

### Its section 3 (story problems)

| # | Item | v2 | Why |
|---|---|---|---|
| 1 | No Status column | Closed | Status is kept in `TRACE.md`, as stated in STORIES "How to read" |
| 2 | H3 against H4 | Closed | H3 now says "the status rules are applied" |
| 3 | I1 untestable | Partly | REQ-18 is much more exact, but has gaps (G12, C10, C11) |
| 4 | D2 "next two days" | Closed | |
| 5 | J1 and J2 "it arrives" | Closed | "logged as sent"; arrival is tested live in O11 |
| 6 | K1 passes a wrong answer | Closed | "and what it says matches that page" |
| 7 | B2 has the wrong case | Partly | U-B2 added, R09 still mapped |
| 8 | Overlaps B3/N3, I2/V11 | Partly | B3 and N3 now test different things; I2 still carries R36 |
| 9 | C4 filters | Closed | |
| 10 | E4 must-passes | Closed | (`MAKING.md` still lacks them at gate 2: C15) |
| 11 | A1 sends + saves | Closed | |
| 12 | F1 too weak | Closed | "With my computer marked off" |
| 13 | F2 tolerance; F3 vague | Closed | |
| 14 | F5 wording | Closed | |
| 15 | H2 missing parts | Closed | |
| 16 | L3 points outside tests | Closed | "in U-L3" |
| 17 | N1 request from chat | Closed | R47 |
| 18 | N2 only blocks push | Partly | The environment part is added; where secrets live is live-only (O14) |
| 19 | Live-only stories counted as covered | Open | Seven stories are still live or Phase D only, and Phase A acceptance can't be met while they count |
| 20 | Stories that only check existence | Partly | V4 improved a little; C6 and V2 still pass on empty or weak content |
| 21 | No stories for approval, sync, and so on | Closed | Groups P, S, O, X, Q, W, Z |

**Count:** of 51 items, 22 are closed, 27 partly closed and 2 open (section 2 item 5; section 3 item 19). Section 2 has 7 closed, 22 partly, 1 open; section 3 has 15 closed, 5 partly, 1 open.

---

## 6. Proposed new or changed stories

| ID | As the founder, I want… | Done when | REQ |
|---|---|---|---|
| S4 (changed) | the two sides never to edit the same file | The computer's commits on `main` only add new files under `data/events/`, `data/readings/` and `data/graphs/`, or change files under `reels/scripts/<film>/`. The host's commits never touch `reels/scripts/`. A local commit to `main` that edits any other tracked file is refused, naming the file | 97 |
| S10 (new) | my own changes to go through the right door | An edit I make on the computer to a shared or rule page is refused on `main` and accepted on a branch, and arrives as a pull request. After I merge it, the host's next run keeps it | 97, 73, 21 |
| S11 (new) | events applied correctly in any order | Given YES T1 then a re-cut, or YES then NO, or an event for an unknown film, or one event twice, or events from a computer clock 10 minutes off: the ledger ends the same as `expected.json` each time, and the applied-events record holds each event ID once | 97, 106 |
| S12 (new) | the host's identity to be separate from mine | The host's commits and pull requests carry the bot's name. The bot cannot merge a pull request touching a rule page (a live test is refused). The GitHub plan and the rule-page protection are recorded in `agent/SYNC.md` with the date checked | 73, 78 |
| P13 (new) | only a yes I typed to count, never one the model wrote | Posting refuses a yes event not written by `_tools/desk.py`. A yes event written by hand or by the model in a test is refused and reported. Each yes event records that the cut was opened and the seconds between opening and the yes | 86, 87 |
| P14 (new) | to be warned while I can still act | Every reel without a yes appears in at least one collated ping and one WhatsApp warning at least 8 hours before its deadline (for a noon reel: by 00:00 the night before). The deadline alarm says which reel replaced it | 89, 90, 103f |
| P15 (new) | a reel's facts checked again if it waited long | A reel whose yes is older than N days, or whose topic is named by a calendar event since the yes (for example the Budget on 1 Feb), is not scheduled. It returns to the desk with its facts re-checked | 26, 87 |
| P16 (new) | approved reels scheduled ahead, so a day off costs nothing | Every approved reel planned in the next N days is scheduled in Business Suite within one hour of its yes, if the computer is on. With the computer off for 3 days, every planned slot with an approved reel posts | 31, 19 |
| P17 (new) | the posting session allowed to fix only its own schedule | A bumped or voided reel that this system scheduled is unscheduled, with a read-back. An attempt to change any other post is refused and reported | 91, 14, 31 |
| P18 (new) | the upload checked against my yes | The fingerprint in the yes event equals the fingerprint of the exact file uploaded (the upload copy); a different file is refused | 87 |
| N6 (new) | to know if anything posts that I did not approve | Every media ID in the daily pull has a matching "scheduled" event. One with none gets a ledger row marked "outside the system" and a WhatsApp alarm naming it, the same morning | 81, 113 |
| X13 (new) | to know when the computer side fails | No event from the computer in 48 h, a reel due in 24 h with no "scheduled" event, or a local "failed" event, each gives an alarm naming the reel or job | 103 (new letter) |
| X14 (new) | alarms that reach me when WhatsApp can't | With WhatsApp refusing to message first, every "at once" alarm arrives on the second channel within 15 minutes; tested once live | 63, 103 |
| X15 (new) | the watcher itself watched | The weekly summary carries "watcher last ran at …". A watcher that has not run in 26 hours gives an alarm from the host | 103a |
| X16 (new) | every alarm proven once | Each of REQ-103a–m has a case that makes it fire, repeat the next day while still true, and send one "fixed" line | 103n |
| Q2 (changed) | the hit flag scored on something that can fail | The monthly page shows how many hit flags were "above" **on follows per 1,000** at 7 days. With fewer than 3 hits in the month it says "too few to judge" | 104 |
| Q8 (changed) | to be told only when learning really gets worse | A measure raises the alarm only when it is worse two months running **and** each month has the minimum count **and** the change exceeds its noise band. The rehearsal's chance changes (R73-like) raise no alarm; a planted real decline does | 104, 103m |
| Q12 (new) | forecasts compared with doing nothing | The monthly page shows forecast error beside the error of "every reel gets the usual follows". A forecast no better than that for 2 months is flagged | 104 |
| Q5 (changed) | small differences not called wins | A test, look verdict or slot move with fewer than the minimum follows on the smaller side (no views option), or a ratio under the bar, ends "no clear difference". A 9-against-6 follows result is "no clear difference" | 94, 57 |
| I6 (new) | flops to count against | A group's reel under 500 views counts as a miss for the slot rule. A reel under 500 views that tested a belief counts against it for views-based beliefs, and is excluded only from graph and follow-rate beliefs | 18, 47 |
| W10 (new) | the slot rule complete | For each of: a loss with no gain, two groups qualifying to gain, a group at one slot, and the test slots shared among groups, the Monday review moves exactly what `expected.json` says, and `PLAN.md` states the rule used | 18, 116, 06 |
| H7 (new) | a hit's follow-up actually made in time | After a hit flag, the follow-up's `script.txt` cites the hit's kept script, its yes event exists, and it is scheduled within 48 hours of the flag, or it is dropped with the reason | 28 |
| E6 (new) | no advice and no politics in any reel | A script naming a fund, share or product to buy, or a party or leader, fails gate 1, naming the line | 26 |
| E7 (new) | reels made in the old folder still recorded here | Before Phase D, each reel made in the old folder has, before its desk, a ledger "made" event with all tags and its four text files in `reels/scripts/<film>/` | 29 |
| D7 (new) | trending reels to get made in time, or dropped cleanly | When news passes the gate, the next ping names it and its 48-hour deadline. If the computer is off or I am away, it is dropped by the deadline with a note. No go-ahead is taken from WhatsApp unless the decision table allows it | 13, 15, 92 |
| K4 (new) | to know which channel each decision is valid on | `agent/CONTEXT.md` has a table of every decision type with its valid channel. Each type given on a wrong channel in a test is refused, naming the right one | 86, 65, 53 |
| O16 (new) | a damaged ledger rebuilt, not guessed | `ledger.py rebuild` from pulls, readings and events reproduces the current ledger exactly in the rehearsal. After planted damage, the rebuild restores it | 110 |
| O17 (new) | one runner at a time, enforced | With Hermes and Claude Code both scheduled, the second finds a live lock, does nothing, and reports. A lock older than its heartbeat is taken over with a note | 80 |
| O18 (new) | catch-up after a long outage done in order | After the host is down 3 days, the first run applies events oldest first, then the pulls, then verdicts, each marked late. It asks once if the limits in REQ-102 would trip, and loses no event | 107, 102, 98 |
| Z8 (new) | a shadow week with a pass mark | The shadow comparison page gives agreement with the old pipeline's choices, and every difference with its reason. The week passes only if the agreed pass mark is met and no job failed | 111 |
| O19 (new) | costs counted where they are spent | Monthly spend includes the host, the model, and the studio's generation services. At 100%, the pings and the desk still run | 109 |

---

## 7. Top 10, in priority order

1. **Make the one-writer rule true on the pages that exist** (C1, C2, C3, G16). Rewrite `MAKING.md`, `posting.md`, `COLUMNS.md`, `data/CONTEXT.md`, `week/CONTEXT.md` and `daily.md` step 6. Define the computer's write area, including `reels/scripts/`. Give the founder and build sessions a branch-and-pull-request path. Until then REQ-97 is contradicted by the folder, and S4 and W3 cannot both pass.
2. **Write the event format and its apply rules** (G14, S11): IDs, the applied record, order and conflict rules, the clock. Without these, "applying an event twice changes nothing" can't be built or tested.
3. **Make the approval timings work** (C12, G5, G20, P14, P16): warnings before deadlines, a scheduling horizon so the shelf really is a buffer, an immediate push of each yes, and pings that apply events first.
4. **A yes the model cannot write** (G2, P13): a desk script reads the founder's keys, computes the fingerprint of the exact upload file (C8, P18), and posting trusts only its events.
5. **Catch any post without a yes** (G1, N6): compare every media ID in the pull with "scheduled" events, and make rows for reels from outside the system (the old folder's S174 to S185 first).
6. **Let Business Suite unschedule what this system scheduled** (C6, P17). Otherwise bumps, voided yeses and read-back fixes all break REQ-91.
7. **Settle GitHub enforcement and the host's identity** (G9, C4, S12): check the plan, split rule text from data files, and give the host a bot identity that cannot merge rule pull requests.
8. **Fix the learning-health and minimum-difference arithmetic for the real numbers** (G10, G13, Q2, Q5, Q8, Q12): minimum counts, a noise band, a naive baseline, no "or 300 views", and a hit measure that can fail.
9. **Fix the slot rule and the 500-view floor** (G11, G12, C9, C10, C11, W10, I6): flops count as misses; a loss with no gain; the group list; the bump cap; how REQ-94 relates to it.
10. **Close the silent paths** (G7, G8, G6, G33, X13 to X16): alarms for computer-side failures, a tested second channel before Phase C, a run-time table for alarm checks, a watched watcher, and a fire-repeat-clear case for every alarm. Also ask the founder about the third-reel rule (C7), since it reverses his 16 Dec decision.

**Counts:**
- Contradictions: 17, all must fix.
- PRD gaps: 38 (16 must, 17 should, 5 nice).
- Vague requirements: 27 rows.
- Story problems: 11 must, 17 should, 4 nice.
- Earlier review: 51 items; 22 closed, 27 partly, 2 open.
- Proposed stories: 31 (4 changed, 27 new).
