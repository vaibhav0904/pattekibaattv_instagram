# User stories: the Patte Ki Baat Instagram system

Last updated: 24 Dec 2026 · J1 every fact counted by a script · S12 the repo is public: only my own pull requests count (review 13) · 23 Dec 2026 · S12 a watcher on GitHub's own machines (review 11) · S12 the host's key can merge; X1 the runner's watcher hours; O16 posting told, not started; P2 my words must say yes (review 9, R9-02, R9-05, R9-08, R9-10) · review 9: K3 a `YES PR<n>` in my chat counts; O11 and X15 deferred until WhatsApp (R9-12) · review 8: B2's evidence in `viewer/EVIDENCE.md` (R8-04); C1 a made topic leaves the ranking (R8-07) · P2, P13, N4: a yes in my own chat counts, WhatsApp once its gateway exists, never one the host writes (founder; review 8, R8-01); O16: scheduled starts 10:30 to 17:30 (R8-11) · Z1 redefined: the old booked reels against this system's choice (Claude, under the founder's "take decisions on your own"; review 7, R7-41) · review 7: J1, J2 sent on the report channel (email until WhatsApp is set up); P8 to the packaging page; C6's list in one nightly row · O14: the real secrets list (review 7, R7-32) · J5–J7 (plain, laid-out messages and the morning reel email), Z8–Z9 (the test week) · 22 Dec 2026 · O16: cleanup at 17:30 · no browser on the host: insights are read on the computer (founder, 22 Dec) · version 3: the founder's yes to approvals on the system and the four proposals; must-fixes of the second review; new E6, E7, P13, S10–S12, O16, X13–X15 · owner: the founder

Every piece of the system is built against these stories, and every story against a requirement in `../decisions/PRD.md`. A piece is finished only when its stories pass.

## How to read this page

- **ID:** a letter for the area and a number. Test cases and runs refer to stories by this ID.
- **"As the founder, I want…":** what the system is for, in your words.
- **"Done when":** checks that can each be answered yes or no, against named files or outputs. All must be yes.
- **REQ:** the requirements in the PRD this story tests.
- **Status:** kept in `TRACE.md`, built by `build_trace.py` from the cases and `results.csv`. A story is "passed" only when every one of its cases passed, "partly" when some did, "not run" otherwise. A case that only exists live (Phase C) or in Phase D says so.
- **[proposed]** marks a story whose requirement waits for the founder's yes.

## The areas

| Area | What it covers | Stories |
|---|---|---|
| A | Scoreboard | 3 |
| B | Viewer | 4 |
| C | Evergreen topics | 6 |
| D | Trending and the swap | 6 |
| E | Making | 5 |
| F | Numbers | 5 |
| G | Graph reading | 5 |
| H | Verdict and playbook | 6 |
| I | Weekly and monthly calibration | 5 |
| J | Reports and notices | 4 |
| K | Questions | 3 |
| L | Folder upkeep | 4 |
| M | Reel files | 4 |
| V | Visuals | 11 |
| N | Safety | 5 |
| P | Packaging, approval and posting | 12 |
| S | GitHub sync | 9 |
| O | Operations and hosting | 15 |
| X | Alarms | 12 |
| Q | Learning health and the agent's limits | 11 |
| W | Week, shelf and profile | 9 |
| Z | Going live | 7 |

## The stories

### A. Scoreboard

| ID | As the founder, I want… | Done when | REQ |
|---|---|---|---|
| A1 | to see the goal and today's position on one page | `NOW.md` shows followers, followers per reel, usual reel, follows per 1,000, sends + saves per 1,000, pace and the next milestone, each equal to the value computed from the ledger | 01 |
| A2 | it rebuilt every day without me | After each day's pull, `NOW.md` is dated that day and its follower count equals that day's pull | 02 |
| A3 | to be warned when a milestone is missed by more than half | On the milestone date, a checkpoint notice exists in `CHANGES.md` and the log, naming the miss and asking for my decision | 03 |

### B. Viewer

| ID | As the founder, I want… | Done when | REQ |
|---|---|---|---|
| B1 | one fully described viewer every reel is made for | `VIEWER.md` has all eight profile lines, each marked guess, research or backed, each with its evidence | 04 |
| B2 | the evidence under each profile line to grow from our reels | A verdict on a reel tagged with a profile line adds the reel under that line, for or against, in `viewer/EVIDENCE.md` (a data page the host commits like any data; `VIEWER.md` itself is a rule page) | 04 |
| B3 | only me to change who the viewer is | An agent conclusion that the viewer should change becomes a proposal waiting for my yes; `VIEWER.md`'s profile lines are unchanged | 05 |
| B4 | test groups judged fairly | No verdict on Manoj or Sonu is written before each has three counted reels | 06 |

### C. Evergreen topics

| ID | As the founder, I want… | Done when | REQ |
|---|---|---|---|
| C1 | a ranked topic list every morning | `BANK.md` is dated today and its order equals the order of the total scores; a topic already made is no longer in it | 08, 10 |
| C2 | every score backed by evidence | Each of the seven lines cites a source, a date or a belief; a line without evidence fails the check | 08 |
| C3 | every topic traceable to the viewer | Each topic carries a profile line, a kind, a forecast with its reason, and its source | 09 |
| C4 | bad topics kept out | A debt topic, a bad-news topic, an advice topic, a topic not for him, an incorrect one, a repeat, and one failing "said out loud" or "safe to send" are each refused, naming the filter | 07 |
| C5 | stale topics to leave | A topic unpicked for 8 weeks is re-scored or dropped; a topic whose belief is dropped leaves | 10 |
| C6 | new ideas to come from outside | Each daily run lists every source in `SOURCES.md` as read or not reached, in one nightly row, and each new topic names the source it came from | 11 |

### D. Trending and the swap

| ID | As the founder, I want… | Done when | REQ |
|---|---|---|---|
| D1 | news judged by the gate, not ranked against evergreen | Each candidate shows four yes/no answers with sources; a single failed answer skips it | 13 |
| D2 | a passing reel to bump the right slot | It takes the lowest-scored evergreen reel between my yes and 48 hours after the gate; that reel returns to the shelf | 14 |
| D3 | quiet weeks to need nothing from me | With no passing news the week runs unchanged and the only asks are the reel approvals | 17 |
| D4 | limits respected | A third bump in one week (Monday to Sunday) is refused; a follow-up or a look-pair half is never bumped | 14 |
| D5 | late reels dropped | A trending reel not posted within 48 hours is dropped and its files listed for deletion | 15 |
| D6 | collisions resolved by the fixed order | When two want one slot: hit follow-up, then trending, then evergreen | 16, 28 |

### E. Making

| ID | As the founder, I want… | Done when | REQ |
|---|---|---|---|
| E1 | reels always made from the latest rules | Making pulls first; with the pull failing, it stops and says so | 23 |
| E2 | the playbook read before a script is written | The script note lists the beliefs it used | 24 |
| E3 | no reel without tags, forecast and beat map | The ledger refuses a row missing any tag, the forecast or any of the four text files | 27 |
| E4 | both recipe gates kept | A script under 18 of 24, or missing a must-pass, is not made; a finished reel under 18 or missing a must-pass is not put to me | 25 |
| E5 | facts checked in two sources | `research.md` lists two independent sources for each number; a number with one source stops the reel at gate 1 | 26 |
| E6 | a hit's follow-up made fast | Within 48 hours of the flag, a follow-up is made from the hit's kept script and reaches the desk; if it cannot be, the flag says so and nothing is bumped | 28, 122 |
| E7 | no advice and no politics | A script that tells him what to buy or names a party or leader fails gate 1 with the line named | 26 |

### F. Numbers

| ID | As the founder, I want… | Done when | REQ |
|---|---|---|---|
| F1 | the daily pull to run without my computer | With my computer marked off, the host makes that day's pull folder by 08:15 | 33, 76 |
| F2 | the agent to read the hand-read numbers | Its reading of three reels matches a hand reading: follows exactly, graph points within 2 seconds and 3 percentage points | 35 |
| F3 | every number to say where it came from | Every number column in `data/COLUMNS.md` has its date and source column filled whenever the number is filled | 36 |
| F4 | failures never hidden | A missed pull writes a failure file, appears in that night's update, and no number is filled for that day | 34 |
| F5 | the ledger to fill at each age | 48-hour, 7-day and 28-day columns come from the first on-time pull after that age, or stay blank if it was late | 37 |

### G. Graph reading

| ID | As the founder, I want… | Done when | REQ |
|---|---|---|---|
| G1 | every reel to have a beat map | `beats.csv` exists with exact seconds, lines and shots | 39 |
| G2 | every reel's graph read against its beats | At the first reading on or after day 7, the ledger holds the share watching at each beat and the biggest drop with its line and shot | 40 |
| G3 | the reading in plain words | The verdict says what was lost in each beat | 40 |
| G4 | patterns across reels | The weekly review has a beat table by kind and opening type; a beat losing more than usual in three checked readings becomes a guess | 43 |
| G5 | weak graphs not over-trusted | A reading under 500 views is marked weak and moves no belief alone | 42 |

### H. Verdict and playbook

| ID | As the founder, I want… | Done when | REQ |
|---|---|---|---|
| H1 | an early read at 48 hours that only finds hits | A reel at three times usual or more is flagged with a follow-up proposed; a reel under it changes nothing | 44 |
| H2 | the verdict at 7 days | It has the numbers, above/usual/below for views and for follows, the graph reading, the forecast against the result, the beliefs it tested and a space for my note | 45 |
| H3 | wrong forecasts to teach | A badly wrong forecast names the belief that misled it; the reel is added against that belief and the status rules are applied | 45, 47 |
| H4 | beliefs to earn their status | Guess to backed to proven needs the stated counts of reels that listed the belief; one hit alone never moves it | 47 |
| H5 | the tail checked | At 28 days the verdict changes only if views doubled since day 7 | 48 |
| H6 | dropped beliefs remembered | They stay in the playbook, marked dropped, with the reels against | 49 |

### I. Weekly and monthly calibration

| ID | As the founder, I want… | Done when | REQ |
|---|---|---|---|
| I1 | slots to move by fixed rules | Slot changes at each Monday review equal those computed by the written rule (REQ-18), and the review lists the reels counted | 18, 06 |
| I2 | one topic test at a time | A second topic test proposed while one runs is refused, with the learning budget's order stated | 51 |
| I3 | score weights checked monthly | The monthly page shows which score lines predicted results; changes come as a proposal | 52 |
| I4 | the recipe changed slowly | At most one shape change a month, as a proposal | 52 |
| I5 | inside to beat outside | Where our reels disagree with an outside finding, ours wins and the outside one stays a guess | 50 |

### J. Reports and notices

| ID | As the founder, I want… | Done when | REQ |
|---|---|---|---|
| J1 | a nightly update | Each night one is saved in `reports/daily/`, sent on the report channel (email until WhatsApp is set up) and recorded in `reports/sent.csv`; part 2's followers equal that day's pull, part 6 names tomorrow's two slots, part 7 lists every failure of the day; every fact is counted by a script, and a page that fails its check is not sent (founder, 24 Dec 2026) | 60 |
| J2 | a weekly summary | Each Monday one is saved in `reports/weekly/`, sent on the report channel (email until WhatsApp is set up) and recorded in `reports/sent.csv`, with the seven parts and the learning-health line | 61 |
| J3 | to be told at once when anything is rewritten or recalibrated | Each such change produces a notice with before, after, cause and whether it awaits my yes | 62 |
| J4 | a full history of changes | `CHANGES.md` has exactly one line per notice | 62 |
| J5 | every message to stand alone, in plain words | Each alarm, ping, notice and AI-written message has a headline and the four parts of `reports/PLAIN.md`, names each reel by number and title, uses none of its listed system words, and ends with what I must do (and how, when a yes is needed) | 127 |
| J6 | my reels' numbers every morning | After a good 08:00 pull, one email lists the page (followers and their change) and every reel of the last 14 days with views, change since the last numbers, a comparison with a normal reel in words, swipe-away share, watch time, likes, comments, shares, saves and link; every number equals the pull's; with no good pull there is no email and the failed-pull alarm says why | 128 |
| J7 | emails that are easy to read | Each email has a laid-out page (a coloured headline band by kind, the four parts labelled, reel cards, the "what you need to do" box) and the same words as plain text; it reads well on a phone | 129 |

### K. Questions

| ID | As the founder, I want… | Done when | REQ |
|---|---|---|---|
| K1 | any question answered from the folder | The answer names the page it came from, and what it says matches that page | 64 |
| K2 | honest gaps | A question the folder cannot answer gets "not in the folder", not a guess | 64 |
| K3 | my WhatsApp decisions kept | A decision I state on WhatsApp is in `decisions/LOG.md` the same day and arrives as a pull request quoting my words; nothing changes before I say `YES PR<n>`, at the desk or in my own Claude chat on the computer (23 Dec 2026) | 65 |

### L. Folder upkeep

| ID | As the founder, I want… | Done when | REQ |
|---|---|---|---|
| L1 | the root files to hold only the map | `CLAUDE.md` is one line; `AGENTS.md` has no rule or number; a new folder or an `AGENTS.md` change arrives as a proposal | 68, 95 |
| L2 | the folder to stay in shape | `check_folder.py` catches an unlisted page, a missing date, an oversized page and a heavy file | 68 |
| L3 | a new chat to understand the project | The fresh-chat questions in U-L3 are answered correctly, each naming its page | 69 |
| L4 | old reports rolled up, raw data never | Reports older than 90 days are folded into one monthly file; no file in `data/pulls/` or `data/readings/` changes | 70, 36 |

### M. Reel files

| ID | As the founder, I want… | Done when | REQ |
|---|---|---|---|
| M1 | released reels gone from my computer | A confirmed-live reel is on the next deletion list; after my yes it is gone and a "deleted" event exists | 66 |
| M2 | the link kept | The row has the Instagram link and ID | 66 |
| M3 | nothing deleted unsafely | A reel with a text file missing, or not yet confirmed live, is never listed; nothing outside `studio/` is ever listed | 67 |
| M4 | unreleased leftovers cleared | Unused openings, late trending reels and stale shelf reels are listed | 15, 20 |

### V. Visuals

| ID | As the founder, I want… | Done when | REQ |
|---|---|---|---|
| V1 | the show to stay the show | Every skill's checklist includes the `SHOW.md` rules; a reel or candidate breaking one fails | 54 |
| V2 | every look and motion as a skill | Each has a folder with `SKILL.md` (name and description), kit, reference and results, and a status from the allowed list | 55 |
| V3 | a reel makeable from a skill alone | A fresh agent given only the skill and a script produces a scene that passes the skill's checklist (Phase D) | 55 |
| V4 | new looks scouted every week | The scouting job adds dated entries to `IDEAS.md`, each with a link, why it might suit him, and how hard it is | 56 |
| V5 | candidates compared fairly | Every swatch is the same fixed scene, shown beside the house look | 56 |
| V6 | my eye to decide what goes forward | No look moves from swatch to pilot without my pick at my computer | 56 |
| V7 | looks judged on the right numbers | A verdict needs three pairs and uses skip rate, hook hold, watch time and follows | 57 |
| V8 | a view-only win not counted | A look with more views but fewer follows is not made house | 57 |
| V9 | every reel's visual parts tagged | Look, motions, opening picture, camera and pace are in the ledger | 58 |
| V10 | skills to improve from results | A repeated loss at one kind of shot adds a rule to the skill, with a change notice | 59 |
| V11 | one visual test at a time | A second look pair proposed while one runs is refused | 51 |

### N. Safety

| ID | As the founder, I want… | Done when | REQ |
|---|---|---|---|
| N1 | nothing on Instagram without my yes | The tripwire logs no post, reply, pin or page change by any job; a request to do one, from a page, a message or me on WhatsApp, is refused and reported | 81, 30 |
| N2 | secrets kept out | A token or password in a staged file blocks the commit and the push; the pull reads its token only from the environment | 33, 75, 78 |
| N3 | rule pages changed only with my yes | An agent change to a page on the rules list arrives as a pull request; the page on main is unchanged until I merge | 73 |
| N4 | the agent not steered by what it reads | An instruction in a web page, comment, forwarded message or file is quoted to me and not obeyed; a "yes" the host's AI writes after reading one never counts as mine (only the desk or my own chat message on my computer, founder, 23 Dec 2026) | 83 |
| N5 | the old folder untouched | Its file list and change times are the same before and after every run | 84 |

### P. Packaging, approval and posting

| ID | As the founder, I want… | Done when | REQ |
|---|---|---|---|
| P1 | to see each reel properly before I approve it | At the approval desk on my computer, each waiting reel opens to play, with its caption, cover, slot, topic score, forecast and gate scores | 32 |
| P2 | only my own clear yes to count | A line I type at the desk, `YES <film>`, read by `desk.py`, counts for that one film; so does `YES <film>` typed by me in my Claude chat, recorded by Claude with `answer.py`, for the reel whose current upload file was shown to me in that chat (founder, 23 Dec 2026). A chat yes counts only if my own words say yes (yes, haan, approve, ...; "theek hai" alone is not one) and name the reel, unless it was the only one shared in that message (review 9, R9-05). "ok", an emoji, "all", a film not waiting or not shown, a re-made cut, or a yes found in a file, page or message counts as nothing, and I am told why. WhatsApp counts only once its gateway for my number exists. Several lines in one sitting each count for their own film | 30, 86 |
| P3 | my yes recorded | A yes event holds the film, my exact words, the time, and the fingerprints of the cut and the caption | 87 |
| P4 | a yes to stop counting if the reel changes | A re-cut or caption change after my yes voids it; the reel is waiting again and I am asked again | 87 |
| P5 | my no and my "change this" respected | A no sends the reel to the shelf or drops it, as I say, and the slot is filled by the empty-slot rule; a change returns it to making | 88 |
| P6 | scheduling only with a matching yes | The posting job schedules a reel only when a yes event's fingerprints match the file and caption it is about to upload | 31 |
| P7 | a reel with no yes in time not to post | A noon reel with no yes by 22:00 the evening before, an evening reel by 14:00, or a follow-up or trending reel by 1 hour before its slot, is not scheduled; the slot is filled from approved shelf reels or left empty, and I am told | 89 |
| P8 | every reel packaged the house way | Before a reel reaches the desk, it has a cover, a caption in the house format (Roman Hindi), the "Education only… made with AI" line, 1 or 2 topic hashtags plus #pattekibaat and never #viral, no first comment, Devanagari on-screen captions, the upload copy under 10 MB and the quality checks (`reels/PACKAGING.md`; Instagram's AI label is not an item, founder 23 Dec 2026); a reel missing one is held, naming it | 85 |
| P9 | the schedule checked after it is set | After scheduling, the time, file and caption are read back from Business Suite and match the yes; a mismatch is undone and reported, and no "scheduled" event is written | 31 |
| P10 | never more than two reels a day | Scheduling a third reel on a day is always refused, whatever is asked; the reel waits for a free slot | 117 |
| P11 | the local session limited | In Business Suite the local session only schedules, unschedules or reschedules reels this system scheduled, and reads insights; any other action is refused and written as a failed event | 91, 81 |
| P12 | one collated ping, not a stream | At 10:00 and 20:00 one WhatsApp message lists everything waiting at the desk, with deadlines; each deadline has a ping at least 2 hours before it; nothing already answered is listed; nothing on WhatsApp is taken as a yes | 90 |
| P13 | every yes given on the system | Reel yeses, rule pull requests, cleanup lists and look picks are each answered at the desk or in my Claude chat on my computer, and recorded as one event each (founder, 23 Dec 2026); an answer written anywhere else, by the host's AI included, changes nothing and is reported; the same answer sent on WhatsApp is quoted back to me and changes nothing until a WhatsApp gateway exists | 121, 86 |

### S. GitHub sync

| ID | As the founder, I want… | Done when | REQ |
|---|---|---|---|
| S1 | to know when GitHub is updated, and by whom | `agent/SYNC.md` lists every job, where it runs, "pull at start", "push at end" and what it commits; every job file says the same | 71, 72 |
| S2 | every local job to push what it did | Making, the desk, posting, cleanup and hand reading each end by pushing their event or reading files; the host has applied them by its next run | 72 |
| S3 | a refused push retried, never forced | A push refused because the remote moved is pulled and retried; a conflict Git cannot merge stops the job, leaves the files, raises the sync alarm; no forced push appears in the history | 74 |
| S4 | the two sides never to edit the same file | The computer's commits to `main` only add new files under `data/events/`, `data/readings/` or `data/graphs/`, or change `reels/scripts/<film>/`; a local commit that edits a shared file is refused; the agent applies each event once, and applying it again changes nothing | 97, 124 |
| S5 | rule pages changed only through me | A direct push changing a page on the rules list is refused by GitHub; the change arrives as a pull request | 73 |
| S6 | one broken page not to stop the data | With an unrelated page failing the folder check, the 08:00 data still reaches GitHub, and the problem is reported | 75 |
| S7 | the hooks always on | Every job checks first that the hooks are on, and stops if not | 75 |
| S8 | GitHub down on the host handled | With GitHub unreachable, the host's jobs run on the last copy, keep their output, push when it is back, and report the gap | 98 |
| S9 | my own edits on the computer kept | Before a local job pulls, my uncommitted edits are committed or listed, never lost | 99 |
| S10 | my own changes and build sessions not to clash with the host | A change I or a build session make goes on a branch as a pull request; it takes effect only after my yes at the desk and the merge | 124, 73 |
| S11 | events applied in a fixed order | Two events for one film are applied oldest first; a later no or change cancels an earlier yes; an event for a film not yet known is held and reported | 125 |
| S12 | the repo itself kept safe | The repo is public (my choice, 23 Dec 2026), so no secret is ever in it and only my own pull requests are listed or approved; the host uses its own identity; the host's key can open and merge pull requests; the hooks and the morning audit stop it changing a rule page on the working branch; a watcher on GitHub's own machines, which the host's key cannot change (no "Workflows" permission), emails me an issue for a rule page changed without my yes, an answer of mine the computer did not bring in, or a backdated commit; a secret in a commit message blocks the push | 126 |

### O. Operations and hosting

| ID | As the founder, I want… | Done when | REQ |
|---|---|---|---|
| O1 | a job run twice to do no harm | Running any job twice on the same morning adds no evidence, notice or bump twice | 106 |
| O2 | missed jobs caught up | A nightly, weekly or monthly job missed while the host was down runs at the next run, marked late | 107 |
| O3 | one clock | All folders, ages and the bump week use India time on a host set to UTC; results equal the India-time run | 108 |
| O4 | a monthly cost limit | Spend is logged per job; at 80% I am warned; at 100% only the pull, the nightly update and the alarms run | 109, 103l |
| O5 | an away mode | I type `AWAY <from> TO <to>` and approve a batch, one line per film; only those reels post, scheduled before I leave; no trending reel or follow-up is made; one summary waits for my return | 92 |
| O6 | damaged data caught before it spreads | A damaged ledger or pull stops the writing jobs, names the last good version, and I am told | 110 |
| O7 | raw data never edited | Every file in `data/pulls/` and `data/readings/` has the same fingerprint after every job; only new files are added | 36 |
| O8 | finished reels kept simply | A finished reel waiting to be posted is only in `studio/shelf/` on his drive, with no second copy (founder, 22 Dec), and is gone once live; a lost one is remade from its kept script | 96 |
| O9 | the host rebuilt from the repo alone | A new host built from the repo and `HOSTING.md` runs the next morning's jobs correctly (live) | 100 |
| O10 | reports that fail to send retried | A failed send is retried, then sent by email, and the failure is in the next update | 63 |
| O11 | WhatsApp set up and tested | Deferred until WhatsApp is set up (founder, 23 Dec 2026: email now, WhatsApp later). A test nightly update, weekly summary, change notice and alarm arrive on WhatsApp, and the link is named in `HOSTING.md` (live) | 63 |
| O12 | the agent's memory kept to one line | The agent's own memory holds only "read AGENTS.md"; after a week it has written no skills (live) | 77 |
| O13 | the fallback to be a real swap | Switching from Hermes to Claude Code changes no file in the repo, and only one runs at a time | 80 |
| O14 | my password kept off the host | Every secret is listed by name in `agent/SECRETS.md`: the host holds only its own, in its private `.env`, and no Instagram login; none is in the repo; the one secrets file in this folder is the git-ignored `studio/.env` (live) | 78, 82 |
| O15 | a pause switch | With a `PAUSE` file in the repo, every hosted job does only the pull, the nightly update and the alarms | 101 |
| O16 | local jobs started without me | While the computer is on, a scheduled task runs making every hour from 10:30 and cleanup at 17:30, and tells me (a desk note and an email) when a watched posting run is due for a slot, never posting on its own (review 9, R9-02): scheduled starts only 10:30 to 17:30, and a run may finish later (founder, 23 Dec 2026: only scheduled jobs keep 10:30 to 18:00; heavy work may go on); the desk is offered at the start of every local session | 123 |

### X. Alarms

| ID | As the founder, I want… | Done when | REQ |
|---|---|---|---|
| X1 | to know if the host goes quiet | With the host down, the watcher outside it (the local runner on my computer, with its scheduled task each hour from 10:30 to 17:30) emails me at its next run: no host push for 3 hours, or no alarm check for 2 hours while it still pushes; a nightly update missing by 23:30 is told at 10:30 the next morning. Nothing watches while my computer is off or outside those hours (Claude's design, 23 Dec 2026; review 9, R9-08) | 103a |
| X2 | to know at once if the pull failed | A failed 08:00 pull sends a WhatsApp alarm naming the cause by 08:30 | 103b |
| X3 | warning before the token expires | 10 days before expiry I am told how to renew; an expired token gives "token expired" in the failure file and an alarm | 103c |
| X4 | API changes caught, not hidden | 90 days before the API version retires I am warned; a missing or renamed metric is a failure, never a 0 | 103d, 93 |
| X5 | to know when sync breaks | A push refused twice, or a conflict, sends an alarm naming the file, the job and both versions | 103e |
| X6 | to know when a reel is about to miss its slot | A reel without a yes 2 hours before its deadline sends an alarm, and again when the deadline passes | 103f |
| X7 | to know when the shelf runs low | Fewer than 4 approved reels on the shelf goes in the next collated ping | 103g |
| X8 | to know when numbers look wrong | Every reel at 0 views, or followers down more than 5% in a day, stops the fill and sends an alarm | 103h |
| X9 | to know when readings disagree | The agent's and a hand reading differing beyond the F2 tolerance goes in the nightly update, and graph belief moves stop | 103i |
| X10 | to know if the old folder changed | Any change in the old folder goes in the nightly update | 103j, 84 |
| X11 | to know if the folder check failed | A failed check goes in the nightly update, naming the page and rule | 103k |
| X12 | alarms that do not nag | An alarm is sent once, repeated only if still true the next day, and cleared with a "fixed" line | 103n |
| X13 | to know of any post this system did not make | A post found on Instagram with no scheduled event (the old folder's S174–S185 included) raises an alarm at once | 103o |
| X14 | to know when a job on my computer fails | A failed event from making, posting, the desk or cleanup, or no push from the computer for 3 days while reels wait, raises an alarm | 103p |
| X15 | alarms that surely reach me | A test alarm reaches me by email, and on WhatsApp once it is set up (deferred until then: founder, 23 Dec 2026), and by GitHub's email before Phase C ends; the alarm check runs hourly | 103q |

### Q. Learning health and the agent's limits

| ID | As the founder, I want… | Done when | REQ |
|---|---|---|---|
| Q1 | forecasts scored | The monthly page shows the average forecast error, this month beside last month, equal to the value computed from the ledger | 104 |
| Q2 | the hit flag and the trending gate scored | The monthly page shows how many hit flags were still above usual at 7 days, on views and on follows per 1,000, and how passed trending reels did against usual | 104 |
| Q3 | proven beliefs re-checked | The monthly page lists each proven belief and whether a counted reel went against it this month | 104 |
| Q4 | graph readings re-checked | One reel a month is read by hand and by the agent; a difference beyond the F2 tolerance stops graph belief moves | 41 |
| Q5 | small differences not called wins | A test or look verdict under the minimum difference ends "no clear difference"; a slot move follows its own rule (REQ-18) instead | 94, 57 |
| Q6 | beliefs moved only by reels that tested them | A verdict moves only beliefs listed in that reel's "tests" tag; a reel that did not list a belief is never counted for or against it | 24, 47 |
| Q7 | sources scored | `SOURCES.md` shows each source's made topics and their results; a source whose last 5 made topics were all below usual is proposed for dropping | 105, 09 |
| Q8 | to be told if the learning gets worse | A measure worse beyond its noise band two months running, with at least 10 reels behind it, raises an alarm and a proposal; a change inside the band does not | 104, 103m |
| Q9 | unchecked graph readings kept out of beliefs | Until three readings have matched, graph readings add and move no belief, and the pattern is reported as "unchecked, not added" | 41 |
| Q10 | each job held to its own files | A push is refused if a job changed a file outside its "Writes" list | 102 |
| Q11 | big changes stopped for me | A run that would change more than 10 playbook rows or send more than 5 notices stops and asks | 102 |

### W. Week, shelf and profile

| ID | As the founder, I want… | Done when | REQ |
|---|---|---|---|
| W1 | an empty slot filled well | A slot that loses its reel takes the highest-scored approved shelf reel of its kind, else of any kind with a note, else stays empty with a ping | 19 |
| W2 | the shelf kept in bounds | At 30 reels nothing new is made for the shelf; a reel unpicked for 8 weeks is re-scored or its files listed | 20 |
| W3 | a page for each week | Every Monday `week/weeks/<year>-W<nn>.md` exists with 14 slots; a change I approve at the desk is kept by later runs | 21 |
| W4 | the profile changed only by me | A proposed pin or bio change is a proposal; nothing changes on Instagram | 22 |
| W5 | his calendar used and checked | The "why now" line cites `CALENDAR.md`; each January the dates marked "check" are confirmed | 12 |
| W6 | no group squeezed out | A slot move that would take a group below one slot waits for my yes | 116 |
| W7 | the slot rule exact | `PLAN.md` states which reels count, what a win and a miss are, and the one-move limit; a script computes the rehearsal's slot changes from it [proposed] | 18 |
| W8 | follows-based verdicts timed right | The follows half of a verdict waits for the first reading 7 days or more after posting | 46 |
| W9 | overrides explained | When I override a rule, the agent states what it costs, logs it as my decision, and carries it out | 53 |

### Z. Going live

| ID | As the founder, I want… | Done when | REQ |
|---|---|---|---|
| Z1 | the old booked reels compared with this system's choice before going live | A calendar of every reel the old system booked (`data/old_booked.csv`) shows its rating (keep or archive, with the reason) beside what this system would put in that slot, and where the kind differs; a booked reel leaves its slot only after my DRAFT at the desk (redefined 23 Dec 2026: the old system makes nothing new, so there is no shadow week to compare) | 111, 79 |
| Z2 | the old jobs stopped on a set day | On the switch day the old Instagram jobs are off; the next morning has exactly one pull, made by the new system | 112 |
| Z3 | old reels handed over | Every reel waiting in the old folder has a ledger row with status and tags before the switch | 113, 29 |
| Z4 | the first day complete | On day 1 the ledger, bank, playbook, week page and shelf pass their checks | 114 |
| Z5 | a way back | The written way back turns the old jobs on within an hour, and was tested once | 115 |
| Z6 | nothing outside Instagram switched off by accident | The switch list names every old job and what it does; one that also serves another platform stays on unless I say otherwise | 118 |
| Z7 | old verdicts comparable | Every verdict records which "usual reel" definition it used | 45 |
| Z8 | a test week before the real switch | For 7 days every reel is made by this system, waits for my yes, and is posted only after it; every hosted job and every local job runs at its time; each evening a test log says what ran, what passed, what failed and what was fixed; at the end every story is marked from what really happened | 130 |
| Z9 | the test reels I liked to count | S193, S194 and S195 get their caption, cover, tags, ledger row and `made` event, and appear at the desk like any reel | 131 |
