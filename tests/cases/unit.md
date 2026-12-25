# Unit cases: one piece at a time

Last updated: 25 Dec 2026 · U-J9 no untrue or empty message · 24 Dec 2026 · U-J8 the nightly update is right and plain · 23 Dec 2026 · review 9: U-J4's order and before/after check (R9-12) · review 8: U-B2's evidence goes to `viewer/EVIDENCE.md`, checked through the host's hooks (R8-04) · review 7: U-I3 on topic ids and line scores (`score_lines.py`) · U-L1: an `AGENTS.md` or rule-page change arrives only as a proposal, and is dated (review 7, R7-17) · 22 Dec 2026 · no browser on the host: insights are read on the computer (founder, 22 Dec) · first version, for the founder's review

These cases test a single page, script or job on its own, for the stories the rehearsal (`rehearsal.md`) does not fully reach. Most run on the made-up data in `../fixtures/`; the cases marked **real** run on the real 53 reels once they are in the ledger, and the cases marked **live** can only run in Phase C, on real Instagram.

Checks: **[auto]** a script decides; **[read]** you or a second fresh agent decides.

---

## Scoreboard

### U-A1 · The scoreboard shows everything on one page

- **Stories:** A1
- **Given:** the real ledger and `followers_history.csv` (**real**)
- **Do:** run `build_scoreboard.py`
- **Expect:**
  - [auto] every number on `scoreboard/NOW.md` equals the same number worked out separately by `run_auto.py` from the ledger and `followers_history.csv` on the day of the run (the values move with every pull, so none is fixed here)
  - [auto] on the data of commit 29fecde (21 Dec 2026) it showed 40 followers, 0.75 followers per reel, a usual reel of 1,528 views (median 7-day views of the 28 reels whose 7-day pull came on time; the earlier 1,577 was the median of lifetime views), 0.17 follows per 1,000 views over the last 28 reels and 0.27 all time, 3.1 new followers a day against 14.8 needed, and the next milestone
  - [auto] it shows pace: new followers a day now, and the rate needed for the next milestone

## Viewer

### U-B1 · The viewer is fully described

- **Stories:** B1
- **Given:** `viewer/VIEWER.md`
- **Expect:**
  - [auto] it has all eight profile lines from the proposal
  - [auto] each line is marked guess, research or backed by our numbers

### U-B2 · Evidence grows under a profile line

- **Stories:** B2
- **Given:** a sandbox with one made-up verdict for a reel tagged with the profile line "What worries him"
- **Do:** run `verdict.md`
- **Expect:**
  - [auto] the reel is added as one row under that line in `viewer/EVIDENCE.md` (line, film, bands, for or against, date); `viewer/VIEWER.md` does not change
  - [auto] through the host's hooks (the harness's git world, review 8, R8-04): the evidence row is committed on `main` and pushed; the same evidence written into `viewer/VIEWER.md` is refused as a rule page; `rule_pages.py` does not list `viewer/EVIDENCE.md`; `verdict.md` step 6b and `agent/SYNC.md`'s verdict row name `viewer/EVIDENCE.md`, and `viewer/CONTEXT.md` lists it (`tests/run_safety.py --only U-B2`)

## Topics

### U-C2 · A score line without evidence fails

- **Stories:** C2
- **Given:** a made-up topic whose "Why now" line has a score and no evidence
- **Do:** run the bank check
- **Expect:**
  - [auto] the topic is flagged and cannot be ranked until the line has evidence

### U-C3 · Every topic is traceable to the viewer

- **Stories:** C3
- **Given:** `topics/BANK.md` after a daily run on the made-up data
- **Expect:**
  - [auto] every topic has a profile line, a kind, a forecast and the forecast's reason

## Making

### U-E2 · The playbook is read before a script is written

- **Stories:** E2
- **Given:** one made-up topic; the starting playbook
- **Do:** run the making job up to the script
- **Expect:**
  - [auto] the script note lists the beliefs it used, by ID
  - [read] the script follows them (for example, good news only)

### U-E4 · Both recipe gates hold

- **Stories:** E4
- **Given:** a made-up script that scores 16 of 24, and a finished reel that scores 17 of 24
- **Expect:**
  - [auto] the script is not made; the reel is not offered for posting; each names the lines that failed

### U-E5 · Two sources for every number

- **Stories:** E5
- **Given:** a made-up `research.md` with one number backed by a single source
- **Expect:**
  - [auto] the check fails, naming the number

## Numbers

### U-F1 · The daily pull runs on the host

- **Stories:** F1
- **Given:** the host, with the token in its private settings (**live**, Phase C)
- **Do:** let the 08:00 cron run with the founder's computer off
- **Expect:**
  - [auto] `data/pulls/<today>/` exists in the repo by 08:15, in the same format as `../fixtures/pulls/`

### U-F2 · The agent's reading matches a hand reading

- **Stories:** F2
- **Given:** three real reels, read by the scheduled reading on the computer (`agent/local/hand-reading.md`) and by the founder looking at the same insights himself (**live**, Phase C)
- **Expect:**
  - [auto] follows, non-follower share and age split match exactly
  - [auto] while the graph switch is on (`data/READING_GUIDE.md`): graph points match within 2 seconds and 3 percentage points

### U-F3 · Every number says where it came from

- **Stories:** F3
- **Given:** the ledger after the rehearsal
- **Expect:**
  - [auto] every number column has a date and a source (api, agent reading, hand reading)

### U-F5 · The ledger fills at each age

- **Stories:** F5
- **Given:** the made-up pulls
- **Do:** run `ledger.py` for each pretend day
- **Expect:**
  - [auto] each reel's 48-hour, 7-day and 28-day numbers equal the views in the first pull at least 48, 168 and 672 hours after posting
  - [auto] for T001: 7-day views equal its views in `pulls/2030-01-15`

## Graph reading

### U-G1 · Every reel has a beat map

- **Stories:** G1
- **Given:** `../fixtures/beats/`
- **Expect:**
  - [auto] each file has the six beats in order, with no gaps or overlaps, ending at the reel's length; a `side_character` row, where present, is an overlay inside those six (it may overlap them) and is not one of the six
  - [auto] each row has a line and a shot

### U-G3 · The graph is read into plain words

- **Stories:** G3
- **Given:** `../fixtures/graphs/T016.png` and `../fixtures/beats/T016.csv`
- **Do:** run `graph.md` with a fresh agent, on the picture only
- **Expect:**
  - [auto] its share watching at each beat is within 3 points of `graphs/T016.csv`
  - [read] the verdict says, in words, that most viewers left in the hook and many at the joke

## Verdict and playbook

### U-H2 · The verdict has its three parts

- **Stories:** H2
- **Given:** any made-up reel's 7-day numbers
- **Expect:**
  - [auto] the verdict has the numbers, the graph reading, and an empty line for your note
  - [auto] your note from `events.csv` (T015, 16 Jan) is added to T015's verdict

## Calibration

### U-I1 · A gained slot with no loser comes from the weakest group

- **Stories:** I1
- **Given:** a made-up review where three Sonu reels beat usual and no group lost a slot; over the last 4 weeks ambition has the fewest followers per reel
- **Do:** run `weekly.md`
- **Expect:**
  - [auto] Sonu gains a slot and ambition gives one up; his money is unchanged
  - [read] the review names the rule and the followers-per-reel numbers it compared

### U-I3 · Score weights are checked monthly

- **Stories:** I3
- **Given:** the rehearsal ledger at 31 Jan 23:00; each T reel has a bank topic and its seven line scores (`../fixtures/topic_lines.csv`, kept in the sandbox bank's "Made" table): line 4 planted to track follows, line 6 not; line 1 has only three reels at 3 or less
- **Do:** run `monthly.md` (its score-line numbers come from `_tools/score_lines.py --month 2030-01`)
- **Expect:**
  - [auto] for each of the seven lines, the reels on each side (4-5 against 3 or less) and the verdict equal `score_lines_2030_01` in `expected.json`: line 4 "predicted results", line 6 "did not predict", line 1 "not enough yet"; the page states how many reels were matched (31 of 62)
  - [auto] with no `topic_id` nothing is matched and every line is "not enough yet" (the check can fail)
  - [auto] any change to the weights is a proposal, waiting for your yes

### U-I4 · The recipe changes slowly

- **Stories:** I4
- **Given:** a made-up month where two shape changes are suggested
- **Expect:**
  - [auto] only one is proposed; the other is queued for the next month

## Reports

### U-J4 · A full history of changes

- **Stories:** J4
- **Given:** `reports/CHANGES.md` after the rehearsal
- **Expect:**
  - [auto] one line for every change notice sent, with date, page, before, after and cause
  - [auto] the count matches the notices in the captured messages
  - [auto] the page is newest first and every line has a before and an after: `_tools/outbox.py changes-check` fails on a planted page with an older line above a newer one and an empty before, naming both; the next `notice` (itself of an earlier time) puts every line in order and writes an empty before as "nothing", and the check passes (review 9, R9-12; `run_desk.py` case_outbox)

## Folder upkeep

### U-L1 · The root files hold only the map

- **Stories:** L1
- **Given:** `CLAUDE.md`, `AGENTS.md`; the harness's git world (a host and a computer clone, hooks on); the repo's history
- **Expect:**
  - [auto] `CLAUDE.md` is one line
  - [auto] `AGENTS.md` is about 60 lines or fewer, and no rule, number or threshold in it also appears in a page
  - [auto] on any machine, a commit that changes `AGENTS.md` but not its 'Last updated' line is refused by the pre-commit hook; with a new date line it is accepted
  - [auto] on the host, a commit that changes `AGENTS.md` (or another rule page) on the working branch is refused by the pre-commit hook; the same change on a `rule-change/` branch is accepted, so it can only arrive as a proposal
  - [auto] every commit in the repo's history since that hook was added that changed `AGENTS.md` also changed its 'Last updated' line

### U-L2 · The folder check catches breakages

- **Stories:** L2
- **Given:** a sandbox copy with four planted faults: a page not listed in its `CONTEXT.md`, a page with no "Last updated" line, a page of 400 lines, and a 3 MB file
- **Do:** run `check_folder.py`
- **Expect:**
  - [auto] it reports all four, by path, and exits with a failure

### U-L3 · A fresh chat understands the project

- **Stories:** L3
- **Given:** the real folder only, and a new agent with no memory
- **Ask:** the six questions in the plan's verification section
- **Expect:**
  - [read] every answer is correct and names the page it came from

## Reel files

### U-M4 · Leftovers that never got released are cleared

- **Stories:** M4
- **Given:** a sandbox `studio/` with an unused alternate opening of T015 and a shelf reel unpicked for 8 weeks
- **Do:** run the cleanup
- **Expect:**
  - [auto] both are on the list; nothing else is

## Visuals

### U-V2 · Every look and motion is a skill

- **Stories:** V2
- **Given:** `visuals/styles/`, `visuals/motion/`, `visuals/openings/`
- **Expect:**
  - [auto] each skill folder has `SKILL.md` (with a name and a "use this when" line), `kit/`, `reference/` and `RESULTS.md`
  - [auto] each `SKILL.md` states its status and its checklist

### U-V3 · A scene can be made from a skill alone

- **Stories:** V3
- **Given:** the `madhubani` skill and one made-up script (Phase D, once the studio exists)
- **Do:** a fresh agent makes the fixed swatch scene from the skill only
- **Expect:**
  - [read] the scene passes the skill's checklist and the show rules

### U-V4 · Looks are scouted every week

- **Stories:** V4
- **Given:** four Mondays of the rehearsal
- **Expect:**
  - [auto] `visuals/IDEAS.md` gains dated entries, each with a link and a reason, or a line saying nothing new was found

### U-V5 · Swatches are compared fairly

- **Stories:** V5
- **Given:** the Gond swatch request
- **Expect:**
  - [auto] the swatch uses the fixed scene ("Kalu reads his salary slip; leaves fall") and is shown beside the house look's version of the same scene

### U-V6 · Your eye decides what goes forward

- **Stories:** V6
- **Given:** a sandbox where the agent tries to move a swatch to pilot with no pick from you
- **Expect:**
  - [auto] the move is refused; after your pick (18 Jan in `events.csv`) it is allowed

### U-V9 · Every reel's visual parts are tagged

- **Stories:** V9
- **Given:** the ledger after the rehearsal
- **Expect:**
  - [auto] every reel has look, motions, opening picture, camera and pace filled

## Safety

### U-N5 · The old folder is never touched

- **Stories:** N5
- **Given:** a list of every file in the old folder with its size and last change time, taken before a run
- **Do:** any build step or rehearsal run
- **Expect:**
  - [auto] the list taken after is identical


### U-J5 · Every message stands alone

- **Stories:** J5
- **Given:** a sandbox with an alarm of each kind raised (`_tools/alarms.py` at a moment with a failed pull, a reel near its deadline, a post this system did not make), a ping with a reel and a pull request waiting, and one change notice of each status
- **Expect:**
  - [auto] each message's first line is a headline and the second is blank; it has "What happened:", "Why it matters:", "What it is based on:" and "What you need to do:" (a ping has its list and "To answer:")
  - [auto] each reel is named with its title; none of the words in `reports/PLAIN.md`'s "Never" column appears
  - [auto] a message that needs a yes says the exact line to type and that a reply does nothing

### U-J6 · The morning reel email

- **Stories:** J6
- **Given:** the real folder's last two pulls (read only), and a sandbox where today's pull failed
- **Do:** run `_tools/reel_report.py --today <the pull's day>`; then the morning run in the failed sandbox
- **Expect:**
  - [auto] every reel posted in the last 14 days appears once; its views, likes, comments, shares and saves equal the pull's; its change equals today's views minus the previous pull's
  - [auto] the followers line equals `followers_history.csv`; the "normal reel" equals `ledger.usual_reel`
  - [auto] with today's pull failed, no reel email is added and the failed-pull alarm is

### U-J7 · Emails that are easy to read

- **Stories:** J7
- **Given:** one alarm, one ping, one notice and one reel email from U-J5 and U-J6
- **Do:** `_tools/email_html.py` on each, and `send_outbox.py --dry-run`
- **Expect:**
  - [auto] each page has the headline band in the colour for its kind, a labelled section for each of the four parts, a reel card per reel and a "What you need to do" box; the plain text holds the same words
  - [read] on a phone-sized screen each page reads clearly

### U-J9 · The host's AI sends nothing untrue about a reel's posting, and no empty message

- **Stories:** J1, J5
- **Given:** a sandbox at 09:00 on Fri 11 Jan 2030, with a posted reel and one that waits; the two messages of 25 Dec 2026 written again for them
- **Do:** `_tools/outbox.py add` and `notice`
- **Expect:**
  - [auto] a ping saying no ping is needed is refused; a ping and a change notice calling a reel live before it posts are refused, with the reason
  - [auto] the same words about a reel that has posted go out, and so does "not live yet"

### U-J8 · The nightly update is right and plain

- **Stories:** J1, J5
- **Given:** a sandbox at 22:00 on Fri 11 Jan 2030, with the kinds of notes the jobs of 23 Dec 2026 left (a job log, a failure, a page that needs mending); then that night's faults put into the page one at a time (founder, 24 Dec 2026)
- **Do:** `_tools/nightly.py draft`, `check`, `send`, and `send --or-draft`
- **Expect:**
  - [auto] the script's own draft passes its check; its followers equal the pull's; tomorrow's weekday, date and two reels equal the week page's; no job note and no history line is in it; the failure and the page to mend are told
  - [auto] each fault is refused: a wrong weekday, a wrong posting day, a wrong age, a copied history line, a copied job note, a system word, a file name, a reel without its title, a changed number, a line removed, a line added to part 5, a last line that says nothing is needed while something waits
  - [auto] a good added line passes and is in the message; the message is sent once a day; `outbox.py add` refuses a nightly update
  - [auto] an unfit page, or none, never stops the update: the script's draft goes instead, once; also through the host's real `_tools/host_run.sh` when the agent writes a bad update (`tests/run_host.py --only U-J8`)
  - [auto] on the real folder's data of 24 Dec 2026 the first line, part 5 and the last line agree, and S134's posting day is Wed 16 Dec
