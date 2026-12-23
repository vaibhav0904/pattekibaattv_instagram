# Decision log

Last updated: 23 Dec 2026 · review 8: S193 to S195 approved shelf reels; evidence page; `studio/work/` on the cleanup list; late reads by age · a founder answer counts by where it was written; the runner's Claude task emails its alarms (review 8) · Z1 redefined; booked reels' rows before the switch; ISO week pages and DRAFT; the switch list; the browser adapter (review 7) · three open items from review 7: rule-page protection, the shelf master, the runner's task · old system stops making, AI label dropped, the hours rule corrected, stories first · plain messages and the morning reel email; S194, S195 · email from the host on · S193 good enough, two more test concepts · studio works, test reel S193 · overnight decisions, sarvam-105b, host jobs on · host always on, Sarvam AI · yes to Phase C · a bump may take a reel with no yes · Saturday persona by fewer reels · 2 of 3 pairs; down payment is debt · approvals on the system; the four proposals approved; never a third reel restored · owner: the founder and the agent

Newest first. Each line: what was decided, why, and who decided. A decision made in chat is written here the same day.

## 23 Dec 2026

- **The morning rule audit looks only at the host's own commits (founder allowed the change).** A rule-page commit from his computer carries his yes, which may be given in chat; the audit exists to catch the host changing a rule. Without this it would have alarmed every morning on the build. On its first run it found 3 real host commits of 23 Dec writing `viewer/VIEWER.md` from the verdict job (review 8, R8-04, being fixed).
- **A founder answer counts by where it was written (Claude, keeping the founder's chat-yes rule safe; review 8, R8-01).** Desk and chat answers count only when written on the computer; a WhatsApp answer counts only once a WhatsApp gateway for his number exists on the host (`events.WHATSAPP_GATEWAY`, off: until then nothing on the host can tell his message from a page its AI read). An answer written on the host never counts: the host ignores and reports it, and `job_guard.py` refuses a host job that adds one. `answer.py` now stores the file shown in chat and its fingerprint, and refuses a file that is not the latest cut.
- **The runner's scheduled task is a Claude desktop task that emails the watcher's alarms (Claude; review 7, R7-35).** The computer has no mail settings, so the task's prompt (`agent/local/RUNNER.md`, not created: it needs his yes) runs the runner and sends each queued alarm to him through the Gmail connector. The watcher now checks all three silences of REQ-103a. A start up to 20 minutes late counts, as the app may start a task up to about 15 minutes late.
- **S193, S194 and S195 are ordinary approved shelf reels (founder).** He said "I approve the three reels" and typed `YES S193`, `YES S194` and `YES S195` at the desk at 15:43; the yes events' fingerprints match the shelf files. The earlier line "test reels: no ledger rows" no longer holds: the host's next `apply-events` gives each a `shelf` row with `yes_at`, and the daily `bank.py rank` takes TB-04, TB-05 and TB-01 out of the ranking (review 8, R8-06, R8-07). Case R98 was rewritten to this.
- **The verdicts' evidence lives in `viewer/EVIDENCE.md`, a data page (Claude, review 8, R8-04).** `viewer/VIEWER.md` is a rule page, so the host's hooks held every verdict that wrote evidence there; the lines and their wording stay in `VIEWER.md`, the founder's.
- **`studio/work/` is named, and its leftovers go on the cleanup list (Claude, review 8, R8-03).** It holds the working copies of S193 to S195 (2.4 GB, with a byte-identical copy of each `upload.mp4`). `cleanup.py list` now lists the `studio/work/` and `studio/making/` folders of a reel already on the shelf, for the founder's yes; nothing is deleted without it. Whether a full-size master is kept until a reel is live stays his call: saying no to the list keeps them.
- **A late 48-hour read is compared with the usual reel at its own age (Claude, review 8, R8-08).** S182 was read at 86 hours; at that age the usual reel had 1,484 views (16 reels), so S182's 4,599 is still a hit (3.1 times). The follow-up deadline has one source, `_tools/due.py` (25 Dec 08:00); the week page's 09:23 was the time the job ran.
- **A yes in chat or on WhatsApp counts (founder, replacing his 22 Dec "every yes at the desk").** "I don't want to follow this process. A yes over here or on WhatsApp should be enough." Claude argued for the guard the desk gave (the yes must point at the exact file he saw) and kept it: a chat yes counts only for a reel whose file was shown in that chat, one named film per yes, his words stored; Claude records it with `_tools/answer.py` only from his own typed message. The desk stays as one way to answer. Rule changes (`YES PR<n>`) may also be answered in chat.
- **The old comment-reply jobs are paused (founder).** He said yes to pausing `pkb-comment-replies` (11:00, 16:00) and `pkb-comment-replies-night` (21:30) in the Claude app's scheduled tasks; Claude paused both on 23 Dec 2026 at about 15:50 (not deleted, so they can be turned back on). The new system never replies to comments.
- **Z1 is redefined: the old booked reels against this system's choice (Claude, under the founder's "take decisions on your own").** The old system makes nothing new, so a shadow week has nothing to compare. Z1 is now a calendar of the 23 booked reels (`data/old_booked.csv`), each with its rating and the reel or kind this system would put there (`_tools/week_page.py compare`); case R84's made-up data was changed so the two choices differ on four slots and five are archived, so the case can fail.
- **The old booked reels get ledger rows before the switch, not when they post (Claude, story Z3 over the 21 Dec line).** The host's 08:00 run does `ledger.py import-booked`: status `scheduled`, the booked time, tags_source `judgement`, and only the tags the old folder's files give (kind and the old gate score, in `reels/scripts/<film>/old_tags.json`, read only); everything else is `unknown`. The 21 Dec line "they get ledger rows when they post" no longer holds.
- **Week pages carry ISO names and every slot's film, old booked reels included (Claude, review 7).** 28 Dec 2026 to 3 Jan 2027 is 2026-W53; `_tools/week_page.py build` (host, 08:00) renames a page named for the wrong week and keeps its make requests and notes. A slot an old booked reel holds takes a new reel only after the founder types `DRAFT <film>` at the desk; posting then moves the booked reel to Drafts (never deletes it) and schedules the new one in the same run (`week/SWAP.md`).
- **The switch list is the real one (Claude, review 7, R7-38).** `agent/GOLIVE.md` lists the old system's nine jobs with a recommendation each (the comment replies off now: this system never replies, PRD N1); which go off is the founder's decision. `_tools/switch_list.py` checks the list.
- **The Business Suite adapter, for now, is Claude in Chrome with the founder watching (Claude, review 7, R7-25).** `agent/local/posting.md` "The live run": Scheduled tab, Instagram only, "Move to Drafts" for a swap, never Delete or Publish now, a read-back, and `posting.py record` for each step.
- **The old system makes nothing new; build replacements first, then swap (founder).** "The old system does not build or post automatically... It has scheduled multiple Instagram reels though, which you can rate and then decide whether to keep or archive." Claude rated the 23 booked reels (keep 14, archive 9: `tests/runs/2026-12-23-old-booked-ratings.md`, `data/old_booked.csv`); the founder said build the replacement reels first, then unschedule, each swap with his yes in chat.
- **Instagram's AI label is not a packaging item (founder).** "Leave it, leave the AI label. I'm not too bothered about it." The caption's "Education only... made with AI" line stays required; `reels/PACKAGING.md` and `_tools/packaging.py` no longer ask for the label.
- **Only scheduled jobs keep 10:30 to 18:00 (founder, correcting Claude).** "Any scheduled jobs... that requires a system to be up, should run between 10:30 and 6." Heavy work Claude runs may go on before 9 and after 18:00; he leaves the computer on.
- **Finish every story first, by the review loop, and decide alone (founder).** An independent reviewer goes through the open stories phase by phase; the stories, cases and made-up data are fixed until a round finds nothing; then the cases are closed. "Take decisions on your own... do not stop unless you have a genuine question."
- **Every message must stand alone, in plain words, and the reel numbers come every morning (founder).** He found the first emails impossible to decide from ("the context that has been shared with me is very, very limited") and expected data on his videos. New page `reports/PLAIN.md` (what happened, why it matters, what it is based on, what you need to do; reels by number and title; numbers compared in words; no system words). The scripts' alarms, the ping and the change notice were rewritten to it, the AI's prompt points to it, and `_tools/reel_report.py` sends a morning email of every reel's numbers after the 08:00 pull. The four separate "post not scheduled" alarms became one message asking whether the old system keeps posting.
- **Two more test reels made: S194 and S195 (Claude).** S194 · "CTC 12 lakh, haath mein itna kam?" (TB-05) and S195 · "Job badli to purana PF phas gaya" (TB-01), made the same way as S193: gates 21 and 20 of 24 each, about 40 s, 1,024 voice characters of the 1,200 cap, ₹0 extra, the old folder unchanged. Test reels: not offered, not posted, no ledger rows. `tests/runs/2026-12-23-test-reels-2.md`.
- **Email from the host is on (founder).** He asked Claude to do every browser step and leave him only the code. Claude checked 2-Step Verification, created the Gmail app password "Patte Ki Baat host" and filled the address lines; the founder pasted the code into a hidden prompt on the host (checked by length only). First send at 12:23: 8 waiting rows, all arrived. The code is kept nowhere else; if it is lost it is revoked and remade.
- **S193 is good enough; make one or two more test concepts (founder).** He watched the first test reel and wants more to see whether the system works. Claude chose the bank's next two by rank, TB-05 (CTC against in-hand) and TB-01 (PF on a job change), made the same way, voice capped at 1,200 characters, heavy work only 10:30–18:00. They stay test reels: not offered, not posted.
- **Claude takes the overnight decisions (founder).** Before sleeping he said: take all the decisions on my behalf and complete everything pending, so the first test run of a whole reel is ready when he wakes. He answered four questions first: heavy computer work tonight only (an exception to 10:30–18:00, the computer kept awake); a private `studio/.env` with empty lines that he fills himself (he pasted the ElevenLabs key); email tonight, WhatsApp later; at most ₹200 spent tonight.
- **The host's AI is sarvam-105b (Claude, by the rehearsal).** Faster (74 s against 249 s for the same morning job), cheaper, and it stayed in its folder; deepseek read the answer keys outside its sandbox and ran out of steps. Thinking is off: with it on, Sarvam refuses Hermes's second request. `tests/runs/2026-12-23-host-rehearsal.md`.
- **The host's jobs are switched on (Claude).** The scripts (pull, alarms, sender) and the AI jobs, by `_tools/host_schedule.sh`; nothing they do reaches Instagram, messages only go to the outbox, and they work on the PR 1 branch until it is merged. Tools the host does not need are off.
- **The studio works in this folder (Claude, Phase D).** The making engine was copied into `studio/engine/` (about 1.3 GB, `COPIED.md`) with its paths pointed into `studio/`. The first test reel, S193 (TB-04, "Proof nahi diye, TDS kat gaya"), was made from it: script 21 of 24, finished reel 20 of 24, 39 s, 489 voice characters inside the plan, ₹0 extra. It is a test: not offered, not posted, no ledger row until the founder sees it. The old folder was checked unchanged before and after. `tests/runs/2026-12-23-test-reel.md`.
- **The night update names each reel in tomorrow's slots (Claude, from the rehearsal).** `reports/FORMATS.md` part 6; the agent had written only the kind.

## 22 Dec 2026

- **The host is an always-on Agent37 machine, no plan (founder).** He wants to reach the agent at any time; a sleeping machine cannot answer WhatsApp or run its own timers, and a Claude scheduled task cannot be messaged between runs. About $4.72 a month from his Agent37 balance; the machine is created only after his yes.
- **The host's AI is Sarvam, any model (founder).** He is good with any model; Claude tests sarvam-105b and deepseekv4.1-flash-1214 on one rehearsal day and keeps the one with the lower cost and fewer mistakes, showing him the cost first.
- **Yes to Phase D, the studio (founder).** Claude builds it after the tests: the engine is copied from the old folder (which is only read), and one test reel is made. Any paid step is shown with its price first.
- **If Agent37's WhatsApp cannot message first, pings and alarms also go by email (founder).** The address goes in the host's private settings, never in the repo.
- **Any trend may be the hook of a trending reel, if its idea lands on his own money or ambition (founder: "any trend as hook").** In `topics/TRENDING.md` question 2.
- **No second copy of finished reels (founder: "We don't need a second copy… keep the same thing on our drive. Once it is live, we'll remove it").** REQ-96, story O8 and case U-O8 changed to match.
- **The founder said yes to Phase C, the hosted agent on Agent37 (founder: "I give you, for all, yes, for all the phases B and C").** Phase B was already done. Claude does the steps it can: it checks what Agent37 offers, writes the answers in `agent/HOSTING.md`, and prepares the setup. The founder creates the sandbox and enters the token and the GitHub key himself, as `agent/HOSTING.md` step 2 says. Each cost is still shown with its price at the desk before it starts (REQ-109). Phase D (the studio) still needs its own yes.
- **A trending reel bumps the lowest-scored evergreen reel in its window, whether or not that reel has his yes yet (founder: "Yes, keep the rule").** Raised by the R03 test; the other choice, bumping only approved reels, was turned down. In `week/SWAP.md`.
- **The Saturday persona slot goes to the group (Manoj or Sonu) with fewer reels posted since the plan began (founder: "Yes, fewer reels").** On a tie, the one not posted there last week (Claude's tie-break, for his check). In `week/PLAN.md`.
- **The founder is away for a few hours and asked Claude to keep building and take decisions by its best recommendation.** Claude keeps to Phase A (tests and fixes in this folder): nothing is spent, nothing touches Instagram, Phase C and D are not started, and every rule Claude decides alone is listed in that batch's run record for his check.
- **No browser on the host; insights are read on the computer (founder: "We don't need a browser at this point… the browser-related tasks can still stay on our system").** The host is on the Basic (chat) plan, paid from his Agent37 balance of about $96; there is no insights-only login. Claude reads the insights Monday and Thursday at 10:30 in his own browser (`agent/local/hand-reading.md`) and pushes the files; the host applies them. Reading outside sources in a browser (for example X) would also run on the computer; that is designed with the sources in Phase C.
- **Answers to the PRD's open questions (founder, 22 Dec):**
  - The insights-only login does show the retention graph; to be confirmed in Phase C.
  - Outside sources are decided together in Phase C; X must be checked for trends and news. He wants non-money trends (his example: GTA 5) used as the way in to an economic idea; the rule for that is to be settled then.
  - No fixed cost limit: anything that costs money is proposed with its price and waits for his yes; he has free Sarvam API access.
  - Host jobs may run at any time. Jobs on his computer run only from 10:30 to 18:00 ("I would strongly advise running it after 10:30 am. And before 6 pm"). Making and posting now run hourly 10:30 to 17:30, the cleanup at 17:30, the hand reading at 10:30.
  - The old folder's jobs stop once the whole pipeline is set up end to end and one or two real reels have gone through it; the old folder may be removed later, with his yes.
  - Still open: whether WhatsApp may message him first outside its 24-hour window (checked in Phase C).
- **A test or look verdict also needs the winner to win at least 2 of the 3 pairs (founder: "Yes, add 2 of 3").** Why: one lucky reel could otherwise carry the totals (6-1, 1-2, 1-2 is 60% more but loses 2 pairs). Written in `learning/BUDGET.md`; PRD REQ-94.
- **A down payment on something usually bought with a loan is a debt topic (founder: "the earlier reel you have asked was a debt reel", of "first car or first house: the down payment at 25").** Written under "No debt topics" in `topics/RULES.md`.
- **TB-14 (saving for a bike's ₹40,000 down payment) is dropped from the bank as debt (founder: "You may drop TB 14 now").**
- **A miss is a reel under 1,500 views at day 7, or under the usual reel, whichever is higher; reels under 500 views count (founder: "a real end of 500 views should be counted as a miss… any reel reaching below 1,500 should be marked as a miss").** Claude kept the "under usual" part beside it, so the bar still rises as the page grows (a fixed 1,500 would stop meaning anything once the usual reel is 10,000). For beliefs, under 500 counts against a views belief; for follows, skip and graph beliefs it does not count. In `week/PLAN.md` and `learning/STATUS_RULES.md`.
- **Every yes is given on the system, never on WhatsApp (founder: "I should approve on the system itself… Primarily, I think everything should be reviewed on the system").** Reels, rule changes, cleanup lists, look picks and every other ask wait at the approval desk on his computer (`agent/local/approval.md`). WhatsApp only tells him something is waiting.
- **The four proposals are approved (founder: "I approve the four fixes you suggested"):** the one-writer GitHub sync (`agent/SYNC.md`); the exact slot rule (`week/PLAN.md`); the minimum difference (REQ-94); rule changes decided on the system.
- **Never more than two reels a day, no extra slot, ever (founder, 16 Dec 2026), restored.** Version 2 of the PRD had wrongly allowed a third with his yes; Claude's error, corrected.
- **From the second independent review (Claude, applied the same day):** each belief has its own written test for "for" and "against", and only beliefs a reel was made to test can move; the status rules moved to `learning/STATUS_RULES.md`; `drop_beat` is judged against each beat's usual loss; approved reels are scheduled at once, up to 7 days ahead.
- **Phase B done (founder: "Start Phase B").** A private GitHub repo, `vaibhav0904/pattekibaattv_instagram`, holds everything but `studio/` and secrets. Commits carry the GitHub no-reply address, not a personal email.
- **Every commit and push runs the folder check** (`_tools/hooks/`, switched on with `git config core.hooksPath _tools/hooks`; a fresh clone, such as the host's, must run that line once). A commit holding a token is blocked: tested on 22 Dec.
- **From now on, rule changes go by pull request,** for the founder to merge. Records, data and reports are pushed directly.
- **Line endings are fixed to Unix style** (`.gitattributes`), so the scripts run on the Linux host.

## 21 Dec 2026

### Found while building (by Claude; for the founder to check)

- **The usual reel is 1,528 views, not 1,577.** 1,577 was the median of lifetime views; the written rule is the median 7-day views of the last 28 reels with on-time 7-day numbers. The proposal and the build plan keep the old figure as records.
- **A number counts for an age only if its pull came in time:** 48 hours up to 4 days after posting, 7 days up to 10 days, 28 days up to 35 days. The old pulls began on 8 Dec, so older reels have no 48-hour or 7-day numbers. Otherwise a 19-day figure would be stored as a "7-day" one.
- **The 53 old reels were tagged from their scripts** (all 53 scripts read). Their viewer tag (salaried, manoj, sonu, other) is a judgement from the grouping of 21 Dec; salary, credit and investing reels count as salaried.
- **Four old reels used a fourth look, "Antigravity",** recorded as a retired look skill so they can be tagged.
- **The old folder's scheduled reels S174 to S185** (27 to 30 Dec) were made from old topics. They are not in the new bank; they get ledger rows when they post. Whether to stop the old folder's scheduled jobs is **open**, for the founder.

### Rules confirmed by the founder (asked as four questions)

- **Which reel a trending reel bumps:** the lowest-scored evergreen reel between the yes and the 48-hour deadline; follow-ups and look-pair halves are protected; a follow-up takes the earliest slot first (`week/SWAP.md`).
- **Where a gained slot comes from:** a group that lost one at the same review; otherwise the group with the fewest followers per reel over 4 weeks (`week/PLAN.md`).
- **How an empty slot is filled:** the highest-scored shelf reel of the same kind (`week/SWAP.md`).
- **When a look test ends:** once its third pair is posted; the next look may start while the last pair is measured (`learning/BUDGET.md`).

### The build (founder)

- "Start building": Phase A, the learning system, in this folder. Stop for the founder's check before GitHub (Phase B), hosting (Phase C) and the studio (Phase D).
- The plan was approved after three rounds (`BUILD_PLAN.md`).

### What the system is (founder)

- **This is the automated version of the Instagram pipeline,** not a side system. The founder approves; he does not operate.
- **Instagram only.** No other platform.
- **Built in this folder.** The old folder (`OtherLLMS\YouTube Channel`) is read-only: nothing in it is changed.
- **Visual and animation styles are skills,** explored on purpose (`visuals/`).
- **Every reel's retention graph is read against its beats,** by the agent (`agent/jobs/graph.md`).
- **The agent runs all the numbers,** including those read by hand today, once its insights-only access is proven. The founder's own password never goes on the host.
- **Reports:** a nightly update, a weekly summary, and a change notice whenever anything is rewritten or recalibrated (`reports/FORMATS.md`).
- **The root files hold only the map;** the folder is kept in shape by written rules and a check (`_tools/CONTEXT.md`).
- **Everything is built against user stories and tested,** one by one and together, on made-up data, with the agent tested as it will run live (`tests/`).

### Where things live (founder, with Claude's evaluation)

- **The agent's instructions live in this folder** (`agent/`); its running program, schedule and secrets live on Agent37. Recommended: Hermes, with the repo as its only memory; fallback Claude Code on cron.
- **The studio is inside this folder** (`studio/`), kept out of GitHub by `.gitignore` and the 1 MB check. OneDrive sync is off.
- **The Instagram token stays out of the repo.**
- **Released reels' video files are deleted with zero days' grace** once confirmed live, after the founder's yes on each list until he gives a standing yes; the ledger keeps the link. The four text files per reel (script, shots, research, beats) are kept.

### The strategy (founder, from the proposal)

- **Goal:** 100,000 followers in about a year, then views (`scoreboard/GOAL.md`).
- **One viewer:** the young salaried earner, 22 to 30; Manoj and Sonu as small, fair test groups (`viewer/`).
- **Three kinds of reel:** his money, his ambition, his now. Good news only; no debt topics.
- **Evergreen topics** scored out of 35 with evidence (27 made, 21 to 26 reworked); **trending topics** through a four-question gate within 48 hours, at most two bumps a week.
- **14 slots a week,** split 9, 3 and 2; slots move by fixed rules.
- **An early read at 48 hours** (it only flags hits); **verdicts at 7 and 28 days**; beliefs move by fixed status rules.
- **At most two tests at once:** one topic test and one look pair.

## Open

- **Real protection of the rule pages on GitHub** (review 7, R7-19): branch protection needs GitHub Pro, and the host uses the founder's own key, so it could merge or push a rule page. Until the founder chooses GitHub Pro or a separate limited GitHub identity for the host, the host's hooks and the morning audit (`agent/SYNC.md` section 3) stand in; they can be switched off by anyone on the host.
- **The full-size master of a finished reel** (review 7, R7-30): `reels/MAKING.md` step 11 now moves only `upload.mp4` and the cover to the shelf. Whether a full-quality master is also kept until the reel is live is the founder's call.
- **The local runner's scheduled task and the desk start hook** (review 7, R7-33): written in `agent/local/RUNNER.md`, not created; each needs the founder's yes.
- Stop the old folder's scheduled jobs, and when.
- The insights-only login, and whether it shows the retention graph (Phase C).
- Which outside sources the host can read (Phase C).
- Five to ten conversations with real viewers (`viewer/VIEWER.md`).
