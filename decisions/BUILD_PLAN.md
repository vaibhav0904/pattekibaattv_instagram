# Plan: build the Patte Ki Baat Instagram learning system in this folder

Last updated: 21 Dec 2026 · founding record, moved here unchanged; current rules live in the folders

## Context

**The problem.** The existing pipeline (`...\OtherLLMS\YouTube Channel`) makes reels on its own but does not learn. Lessons are not wired into topic choice, no forecast is ever checked, topic scores do not separate topics, and many reels carry no tags. After 53 reels the page has 40 followers; the goal is 100,000 in about a year.

**What we agreed.** Everything in `instagram-growth-proposal.md` (version 4) plus your answers today:

- The new system is built **in this folder**. The old folder is only read and copied from, never changed.
- The folder follows the "folders instead of agents" method: one root map, one rules page per folder.
- Released reels are deleted from your computer with **zero days' grace**; one sheet keeps the link.
- The three small text files per reel (script, shot list, research note) **are kept**.
- The host is **Agent37** (agent37.com; "agents37.com" does not resolve).
- First build is the **learning system only**; I stop for your check before GitHub, hosting and the studio.
- The agent **runs all the numbers**, including the readings done by hand today, once it has safe access to Instagram's insights (Decision 4).
- The agent **reports to you**: a nightly update, a weekly summary, and a notice whenever anything is rewritten or recalibrated.
- `CLAUDE.md` and `AGENTS.md` hold **only the map**; the plan states how the folder is kept in shape.
- **Every reel's retention graph is read against its beats** (hook, worry, joke, answer, idea, ending), by the agent.
- **Everything is built against written user stories and tested**, one by one and then together, with trial runs on made-up data, and the agent is tested the same way it will run live.

- **Visual and animation styles are skills:** each look and each kind of motion is a folder of its own that can be picked, tested, improved and retired (Decision 6).
- **This is the automated version of today's Instagram pipeline,** not a side system. It does every step today's pipeline does, plus the learning, with you approving rather than operating.

**The outcome.** A small folder that any AI tool can read and run, with a scoreboard, a ledger of all 53 reels, a playbook, and job files for a hosted agent, so every new topic is chosen using what the last reels taught.

---

## The automated pipeline, end to end

Each step of today's pipeline, who runs it in the new one, and what is left for you.

| Step | Today | New: who runs it, and when | Your part |
|---|---|---|---|
| Find topics | Monday job on your computer | Hosted agent, every morning | None |
| Score and rank | By hand in a chat, 19 of 25 | Hosted agent, 35-point score with evidence and a forecast | None |
| Fill the week | Monthly plan | Hosted agent, by the slot and swap rules, every Monday and on any swap | You may change it; it goes ahead if you do not |
| Check news | Mostly not done | Hosted agent, every morning, the four-question gate | One yes per trending reel |
| Write the script | A chat on your computer | Making job on your computer: reads the week, the playbook, the style skill | None |
| Script gate | 18 of 24 | Same gate, same job | None |
| Make the reel | A chat on your computer | Same making job, in `studio/` | Your one-line note on look and feel, when you have one |
| Finished-reel gate | 18 of 24 and the hit score | Same | None |
| Approve | You | You | **Your yes. This never becomes automatic** |
| Post | By hand in the browser | After your yes, scheduled ahead in Business Suite from your computer, so the slot does not need the computer on | None |
| Pull numbers | Three jobs a day on your computer | One job a day on the host | None |
| Hand readings and graphs | Claude in your browser, twice a week | Hosted agent, once its insights-only access is proven | None |
| Verdicts, playbook | Not done | Hosted agent, at 48 hours, 7 and 28 days | None |
| Reviews | Monday experiments job | Hosted agent, weekly and monthly | Your yes on rule changes |
| Reports | A daily job on your computer | Hosted agent: nightly, weekly, and on every change | Read them |
| Delete released files | Not done | Cleanup job on your computer | Your yes on the list at first |

**The making job runs when your computer is on.** The ready shelf is the buffer: with a week of finished reels waiting, a day with the computer off costs nothing.

**What stays yours, on purpose:** the yes before anything is posted; who the viewer is; the rules; and your eye on how a reel looks.

---

## Decision 1: where the agent sits

**Its brain sits inside this folder. Its body sits outside, on Agent37.**

| Part | Where | Why |
|---|---|---|
| Instructions (what to do, in what order, what it may change) | Inside, in `agent/` | They travel with the repo; you can read and correct them; any tool can follow them |
| Memory (scoreboard, ledger, playbook, decisions) | Inside, in the folders below | The agent remembers nothing between runs; the repo is its only memory |
| The running program, its schedule, its chat link to you | Outside, on Agent37 | It must run when your computer is off |
| The Instagram token and the GitHub key | Outside, in Agent37's private settings | Secrets never enter the repo |

The empty `pattekibaattv_instagram_growth` folder is **not needed**. The agent's host keeps its own copy of the repo, so nothing has to live in a second local folder. I will leave that folder untouched.

## Decision 2: which agent tool (my evaluation)

Agent37 hosts Hermes, OpenClaw, Claude Code, Codex and others in sandboxes, with cron schedules, a persistent disk, a web terminal, and chat by WhatsApp, Telegram, Discord or Slack.

**Recommendation: Hermes on Agent37, with the repo as its only memory.**

- **Why Hermes:** you want to ask it questions at any time from your phone, and you want it to run on a schedule. Hermes on Agent37 gives both out of the box.
- **The rule that makes it safe:** Hermes's own memory holds one line only: "read `AGENTS.md` in the repo before anything". It writes no skills of its own for this project. Anything it learns goes into the repo.
- **The daily numbers pull is not an agent job.** It is a plain script on a cron schedule in the same sandbox. It needs no thinking.
- **Fallback:** if Hermes will not follow the folder reliably, the same sandbox runs Claude Code on a cron schedule instead. The folder does not change.

**To verify at the hosting step (the site does not state these):**

- that the sandbox can pull from and push to a private GitHub repo;
- where secrets are stored, and that they are private;
- that a cron job still runs on the plan you choose (the free plan sleeps after 15 minutes idle);
- that Hermes reads `AGENTS.md` from a folder, and that its memory and skill-writing can be limited;
- which outside sources it can read (news, search trends, X). The built-in browser is on the Pro plan ($29.99 a month); chat needs Basic ($3.99) or above.

## Decision 3: where the studio sits

**Inside this folder, as `studio/`, kept out of GitHub.** You said OneDrive sync is off, and inside is where you can see everything.

- **For inside:** one place, one map; the making step reads the rules from the same folder.
- **For right outside:** heavy files can never be committed by mistake.
- **Why inside wins:** two guards remove that risk: `.gitignore` excludes `studio/`, and a check refuses any commit holding a file over 1 MB.
- **One rule in `AGENTS.md`:** never run `git clean` in this folder; it would delete the studio.

## Decision 4: the agent reads all the numbers

Today the API gives most numbers, and five are read by hand in your logged-in browser: follows per reel, profile visits per reel, the non-follower share, the age split, and the retention graph. You want the agent to do these too. I agree with the aim and disagree with one way of doing it.

**Not this way: your own Instagram password on the host.**

- Whoever holds that login can post, delete and message as you.
- A login from a server in another place often makes Instagram ask for a code or lock the account.
- If the host is ever breached, the page is lost.

**This way: a separate, insights-only access for the agent.**

1. In Meta Business Suite you add a second person to the Instagram account with **partial access: Insights only**. It cannot post, reply or change the page.
2. That second login is created and entered **by you**, in the host's private settings. I do not create accounts or type passwords.
3. The agent's browser on Agent37 (Pro plan) opens Business Suite with that login and reads the numbers on the same days as today's hand readings.

**What must be proven before the switch (Phase C):**

- that the insights-only login shows all five hand-read numbers, including the retention graph (some may show only in the Instagram app);
- that Meta lets the host's browser stay logged in without daily codes;
- that the agent reads the same numbers as a hand reading, on three reels checked side by side.

**Until then** the hand readings continue on your computer as today, so no number is lost. **If a number cannot be reached** by the insights-only login, that one number stays a local reading, and the plan says which.

**Where the agent writes the numbers:** `data/pulls/` and `data/readings/` (raw), then the ledger, then the scoreboard. Every number carries its date and its source (API, agent reading, or hand reading).

**What it still never does:** post, reply, follow, message or change the page.

## Decision 5: every reel's graph is read against its beats

Earlier I proposed reading the graph for only the week's three best and three worst reels. You want every reel, and you are right: the graph is the only number that says *where* inside a reel viewers left, and that is what improves the next script.

**The beat map.** Every reel gets one more small file at making time, `beats.csv`, in `reels/scripts/Sxxx/`. It lists each beat with its start and end second, the line being said and the shot on screen:

| Beat | What it marks |
|---|---|
| `hook` | The opening moment, to about second 3 |
| `worry` | The fear growing, answer held back |
| `joke` | The joke before the big idea |
| `answer` | The real number, his case worked out |
| `idea` | The idea named |
| `ending` | Relief or win, and the fixed ending |
| `side_character` | Any stretch where a side character speaks |

The times come from the finished reel's own timeline, so they are exact. This makes four kept text files per reel, not three.

**The reading (agent job `graph.md`, at 7 days).**

1. The agent opens the reel's insights and records the graph as points: the share still watching at each second.
2. It joins the points to the beat map and writes, for each beat: the share watching when it starts, when it ends, and the loss across it.
3. It names the biggest single drop: the second, the beat, the line and the shot.
4. It writes a plain reading in the verdict: "lost 31% in the hook, held through the worry, lost 9% at the joke, 38% watched to the end".

**Where it is stored.** Points in `data/graphs/Sxxx.csv`; the per-beat numbers in new ledger columns (`hold_hook`, `hold_worry`, `hold_joke`, `hold_answer`, `hold_end`, `drop_second`, `drop_beat`); the reading in `learning/verdicts/Sxxx.md`.

**How it improves the next reel.** The weekly review adds a beat table across reels: the usual loss in each beat, by kind and by opening type. A beat that loses more than usual in three reels becomes a belief in the playbook, and the making step reads the playbook before the next script.

**Limits to know.**

- **The graph may show only in the Instagram app,** not in Business Suite. This is checked in Phase C. If so, the graph reading stays on your computer until a safe route exists.
- **The agent reads a picture of a graph,** so each point is good to about one second and a few percent. It is checked against a hand reading on three reels before it is trusted.
- **Short reels with few views have rough graphs.** A reading from under 500 views is marked "weak" and cannot move a belief on its own.
- **The 53 old reels** get a beat map only where a timed script exists in the old folder; the rest are marked "no beat map".

## Decision 6: visuals are explored on purpose, and every style is a skill

Until now the look was one fixed decision (Madhubani, 6 Dec). The proposal said "style is a test track" but not how. This is the how.

### Three layers

| Layer | What it is | Changes? | Where |
|---|---|---|---|
| **The show** | Kalu and Chinki as drawn in the first videos (2D, never redrawn, never 3D), Nana's voice, leaves as money, the fixed ending | Never, without your word | `visuals/SHOW.md` |
| **The look** (style skill) | The world the dogs act in: how places are painted, colours, outlines, number cards, lettering | Tested and swapped | `visuals/styles/<name>/` |
| **The motion** (animation skill) | How things move: camera, acting, transitions, number reveals, pace | Tested and swapped | `visuals/motion/<name>/` |

A reel's visuals are then a recipe: **the show + one look + a few motions + one opening picture.** Each part is tagged in the ledger, so the numbers can say which part helped.

### What a skill is

One folder per look or motion, written in the standard skill format (a `SKILL.md` with a name and a one-line "use this when"), so Claude, Hermes and other tools can load it.

| File in the skill | Holds |
|---|---|
| `SKILL.md` | The look or motion rule by rule; how to make it step by step; what to reject; the checklist a finished reel must pass |
| `kit/` | The skill's own code and prompt templates (small text files) |
| `reference/` | A few still frames and a link to the reference reel (no video files) |
| `RESULTS.md` | Its status, every reel made with it, and its numbers against the house style |

**Status of a skill:** idea → swatch → pilot → in test → house, rotation or retired.

**The first skills, written from what already exists:**

- **Looks:** `madhubani` (from the old `MADHUBANI.md`, its kit and `plates.py`), `popup-kitaab`, `flat-2d` (the look of the first story reels, which has the best openings so far: 73.2% not skipped).
- **Motions:** `camera-always-moves`, `leaf-rain` and `leaf-flight` (money moving), `number-card-reveal`, `walk-and-talk`, `lip-sync-acting`.
- **Opening pictures:** `number-in-your-face`, `caught-mid-action`, `object-drops-in`, `his-point-of-view`.

The heavy render engine stays in `studio/engine/`. A skill tells the engine what to do; it is small text and lives on GitHub.

### How a new look or motion is explored

| Stage | What happens | Who | Cost |
|---|---|---|---|
| **1. Scout** | Each week the agent looks for looks and motions working on reels now, and you send references when you see one. Each goes in `visuals/IDEAS.md` with a link, why it might suit our viewer, and how hard it is | Agent and you | Minutes |
| **2. Swatch** | The same fixed 5-second scene ("Kalu reads his salary slip; leaves fall") is made in each candidate, and shown side by side with the house style | Making job | Low: one scene |
| **3. Your pick** | You choose by eye which swatches go on. The agent cannot judge beauty | You | A look |
| **4. Pilot** | The chosen look is written as a draft skill and one full reel is made in it | Making job | One reel |
| **5. Paired test** | The same script is made in the house look and the challenger. Both are posted in test slots. Three pairs before any verdict | Making job; agent measures | Two test slots a week |
| **6. Verdict** | Judged on skip rate in the first 3 seconds, the share still watching at the end of the hook, watch time, and follows. Not views alone | Agent proposes; your yes | |
| **7. Outcome** | **House** (default for new reels), **rotation** (wins for one kind of reel only), or **retired** (kept in `_archive/` with why) | You | |

This is the route Madhubani itself took on 6 Dec (four folk styles on one scene, you picked one). The plan makes that a standing routine instead of a one-off.

**Ideas already worth a swatch:** Warli, Gond, Pattachitra, shadow puppet, Tanjore, truck art, paper cut-out, comic panels, chalkboard, and a cleaner version of the first flat 2D look.

### Testing inside a look

A look is not one switch. These are tested one at a time, each as a pair with the same script:

- **the opening picture** (which of the four kinds stops the scroll);
- **camera** (still, slow push, layered depth);
- **pace** (cuts and moves per ten seconds);
- **number cards** (size, colour, when they appear);
- **side characters** (how they are drawn and how much they appear).

### How a skill improves

1. **From the graph.** The beat reading shows where a look loses viewers. Three reels losing more than usual at the same kind of shot becomes a rule in that skill.
2. **From your notes.** Your one-line note on a reel is filed against its look and motions.
3. **From the making job.** A fix found while making (for example "indoor places drift to photo-real") is added to the reject list.
4. **Every change to a skill sends a change notice** and is dated in the skill.

### Visuals and the learning budget

I had said one test at a time, with style third in line. That is too slow for something you want front stage, and a paired test does not need to wait: the same script in two looks cancels out the topic. So **two tests may run at once: one topic test and one visual pair.** Never two visual tests at once.

### Limits I would hold

- **The show does not change.** A new look that needs the dogs redrawn is not a look, it is a different show.
- **A look brings the view; the topic brings the follower.** S117 had 7,902 views and 0 followers. A visual win is counted only if follows did not fall.
- **The agent can check a reel against a skill's checklist from still frames,** but whether it is beautiful or funny is your call, at the swatch and the pilot.
- **18 of the 53 old reels have no style tag.** They are tagged from their code in Phase A, so the first numbers by look are honest.

---

## The folder

```
pattekibaattv_instagram/
├── AGENTS.md          the root map
├── CLAUDE.md          one line: read AGENTS.md
├── .gitignore         studio/, .env, caches
├── scoreboard/        GOAL.md (fixed, yours) · NOW.md (live, rebuilt daily)
├── viewer/            VIEWER.md · SENDING.md · TEST_GROUPS.md
├── topics/            RULES.md · BANK.md · TRENDING.md · CALENDAR.md · SOURCES.md
├── reels/             RECIPE.md · TAGS.md · FACTS.md · MAKING.md · scripts/Sxxx/
├── visuals/           SHOW.md · IDEAS.md · TESTS.md · styles/<name>/ · motion/<name>/ · openings/<name>/
├── week/              PLAN.md · SWAP.md · SHELF.md · PROFILE.md · weeks/
├── data/              ledger.csv · COLUMNS.md · READING_GUIDE.md · pulls/ · readings/ · followers_history.csv
├── learning/          PLAYBOOK.md · BUDGET.md · verdicts/ · weekly/ · monthly/
├── agent/             jobs/ (hosted) · local/ (your computer) · HOSTING.md
├── reports/           daily/ · weekly/ · CHANGES.md (what the agent told you)
├── tests/             STORIES.md · cases/ · fixtures/ · runs/ (the user stories and their tests)
├── decisions/         LOG.md · the proposal, as the founding record
├── _tools/            the small scripts
├── studio/            making; never on GitHub (built in Phase D)
└── _archive/          retired pages; skipped unless asked
```

Every folder also has a short `CONTEXT.md`: what the folder is for, who owns each file, what to read first, where to stop. Every page states when it was last updated.

### The three levels: map, folder rules, pages

You are right that the root files should hold only the map. Each level has one job.

| Level | File | Holds | Never holds | Size limit |
|---|---|---|---|---|
| Pointer | `CLAUDE.md` | One line: "Read `AGENTS.md` before doing any work in this folder." | Anything else | 1 line |
| Map | `AGENTS.md` | Where things are and where to go | Rules, numbers, methods | About 60 lines |
| Folder rules | `CONTEXT.md` in each folder | What this folder is for, its pages, who owns each, what to read first, where to stop | The content of the pages | About 40 lines |
| Pages | `RULES.md`, `PLAYBOOK.md`, … | The actual rules, beliefs and numbers | Anything that belongs to another page | About 150 lines |

**What `AGENTS.md` holds, and nothing more:**

1. **What this is,** in three lines: the page, the goal, the one viewer.
2. **The folder list,** one line per folder.
3. **Start of every run:** read `scoreboard/NOW.md`, `learning/PLAYBOOK.md` and the last two weeks of `decisions/LOG.md`; then only the folder the task needs.
4. **The routing table:** "when asked this → go here → stop there". For example: "how are we doing" → `scoreboard/`; "what should we make next" → `topics/BANK.md`; "why did S190 fail" → `learning/verdicts/`; "make a reel" → `reels/MAKING.md`; "what needs my yes" → `agent/CONTEXT.md`.
5. **Three lines that apply everywhere,** each pointing to the page that explains it: nothing touches Instagram without your yes; secrets never enter the repo; the old folder is read-only.

Everything else I had put in the map moves down a level: file owners into each folder's `CONTEXT.md`; the yes-list and the agent's limits into `agent/CONTEXT.md`; the making rules (pull first, tags and forecast, never `git clean`) into `reels/MAKING.md`; the chat-decision rule into `decisions/CONTEXT.md`.

### How the folder is kept in shape (`_tools/CONTEXT.md` and `check_folder.py`)

1. **One fact, one place.** A rule or number is written on one page; other pages link to it and never repeat it.
2. **The map changes only when a folder is added, removed or renamed.** A new folder needs your yes and a line in the decision log.
3. **A new page is added to its folder's `CONTEXT.md`** in the same change. A page not listed there is an error.
4. **One owner per file.** Nobody else writes to it; others propose.
5. **Every page has a "Last updated" line** with the date and what changed.
6. **Size limits** as in the table above. A page over its limit is split or trimmed, not left to grow.
7. **Nothing is deleted from the rules; it is retired.** A replaced page moves to `_archive/` with the date and the reason. The archive is not read unless asked.
8. **Dated files are named by date or film number:** `2026-12-21.md`, `2026-W52.md`, `S190.md`.
9. **Dated folders are rolled up.** Daily reports and raw pulls older than 90 days are folded into one monthly file, so no folder grows without end.
10. **No heavy files.** Nothing over 1 MB outside `studio/`.
11. **No temporary files.** Working files go in the scratch area, not the folder.
12. **Dropped beliefs stay in the playbook,** marked dropped with the reels that disproved them, so the same mistake is not relearned.

`check_folder.py` enforces rules 2, 3, 5, 6, 8, 10 and the `CLAUDE.md` one-line rule. It runs before every push, and the agent runs it every Monday and reports what failed.

### What each folder holds (all filled from the proposal)

| Folder | Pages | Content | Owner |
|---|---|---|---|
| `scoreboard/` | `GOAL.md` | 100,000 by December 2027; the formula; the views-needed table; 137 followers per reel; the four milestones (500 / 5,000 / 25,000 / 100,000); the checkpoint rule | You |
| | `NOW.md` | Followers, new followers a day, followers per reel (total ÷ reels), usual reel, follows per 1,000 views, sends + saves per 1,000, pace against the next milestone, stage | Script |
| `viewer/` | `VIEWER.md` | The young salaried earner, 22 to 30: the eight-line profile, each line marked guess / research / backed by our numbers; why him; "narrow person, wide door"; only you change who he is | You; agent updates evidence |
| | `SENDING.md` | The six reasons a reel is sent; the four things that stop a send; saves against shares | You |
| | `TEST_GROUPS.md` | Manoj and Sonu, three reels each before a verdict; the six paused sub-personas | You |
| `topics/` | `RULES.md` | The three kinds (his money, his ambition, his now); the rules for all three (good news only, no debt, his own money or ambition); the five filters; the 35-point score with its seven lines and evidence rule; the bars (27 / 21); what every topic carries; when a topic stays or leaves; how inside and outside balance | You |
| | `BANK.md` | Evergreen topics, ranked, each with profile line, kind, score with evidence, forecast | Agent |
| | `TRENDING.md` | The four-question gate; the 48-hour and 7-day limits; how a trending reel is told; today's candidates with their gate answers | Rules: you. List: agent |
| | `CALENDAR.md` | His year: tax-proof season, Budget, appraisal, Form 16, filing | Agent |
| | `SOURCES.md` | The outside sources, and which the agent can and cannot read | Agent |
| `reels/` | `RECIPE.md` | The six-step shape; the existing 18-of-24 gate (copied from the old `RECIPE.md`); length; the story, humour and side-character findings; shape changes at most monthly, one at a time | You |
| | `TAGS.md` | The tag list and allowed values: viewer, kind, story, joke, side character, opening, style, why-now, test | You |
| | `FACTS.md` | The two-source rule and the no-advice rules (copied from the old `RESEARCH.md`) | You |
| | `MAKING.md` | The making steps: pull first, read playbook, script, gate, make in `studio/`, gate again, your yes, post, push | You |
| | `scripts/Sxxx/` | Per reel: `script.txt`, `shots.md`, `research.md`, `beats.csv` | Making step |
| `visuals/` | `SHOW.md` | What never changes: the dogs, Nana, leaves as money, the ending | You |
| | `IDEAS.md` | Looks and motions spotted, with links and why | Agent and you |
| | `TESTS.md` | The exploration stages; the pair running now; the house look; past verdicts | You; agent proposes |
| | `styles/`, `motion/`, `openings/` | One skill folder each (Decision 6) | You; making job and agent propose changes |
| `week/` | `PLAN.md` | 14 slots, 12 noon and 6 PM; 9 / 3 / 2; how the split changes (gain a slot at three wins, lose one at four misses); three-a-day as a later test | You |
| | `SWAP.md` | The six-point swap rule; the priority order (hit follow-up, then trending, then evergreen) | You |
| | `SHELF.md` | Finished reels waiting; the cap of 30; the 8-week rule | Making step |
| | `PROFILE.md` | The three pinned reels; the bio promise | You |
| | `weeks/` | One page per week: the slots as planned and as posted | Agent proposes, you choose |
| `data/` | `ledger.csv` | The one sheet (columns below) | Shared, by column |
| | `COLUMNS.md` | What each column means and who fills it | You |
| | `READING_GUIDE.md` | The twice-weekly hand reading: follows per reel, profile visits, non-follower share, sources, age split, the retention graph for every reel, read against its beats | You |
| | `pulls/`, `readings/`, `graphs/` | Raw daily pulls, readings by date, graph points per reel | Script; agent |
| `learning/` | `PLAYBOOK.md` | Each belief, the reels for and against, its status (guess, backed, proven, dropped) | Agent |
| | `BUDGET.md` | One test at a time; the order (topic and kind, opening, style, shape); the test running now | You; agent proposes |
| | `verdicts/Sxxx.md` | The 7-day verdict: numbers, drop second matched to the script line, your one-line note | Agent; you add the note |
| | `weekly/`, `monthly/` | The Monday review; the month-end proposals | Agent |
| `reports/` | `daily/`, `weekly/` | A copy of every update sent to you | Agent |
| | `CHANGES.md` | Every rewrite and recalibration, newest first | Agent |
| `decisions/` | `LOG.md` | Dated: what was decided, why, by whom | You and the agent |
| `_archive/` | | Retired pages | |

### The ledger columns

`film` · `title` · `status` (making, shelf, scheduled, released, confirmed, dropped) · `kind` · `viewer` · `story` · `joke` · `side_character` · `opening` · `style` · `motions` · `opening_picture` · `camera` · `pace` · `why_now` · `test` · `topic_score` · `forecast_followers` · `forecast_reason` · `release_date` · `slot` · `instagram_id` · `link` · `views_48h` · `skip_48h` · `views_7d` · `watch_7d` · `shares_7d` · `saves_7d` · `follows_7d` · `hold_hook` · `hold_worry` · `hold_joke` · `hold_answer` · `hold_end` · `drop_second` · `drop_beat` · `views_28d` · `verdict` · `belief_moved` · `founder_note` · `files_deleted_on` · `tags_source` (folder tag or my judgement).

It is a CSV: it opens in Excel with a double-click, and GitHub shows what changed.

### The agent's job files

**Hosted (`agent/jobs/`):**

| File | When | What it does | What it writes |
|---|---|---|---|
| `daily.md` | Every morning | Reads the new numbers; scans the outside sources; re-ranks the bank; checks the trending gate | `topics/BANK.md`, `topics/TRENDING.md` |
| `readings.md` | Monday and Thursday | Reads the five hand-read numbers through the insights-only login (Decision 4) | `data/readings/`, ledger |
| `graph.md` | 7 days after a reel | Reads the retention graph against the beat map (Decision 5) | `data/graphs/`, ledger, the verdict |
| `nightly.md` | Every night, about 10 PM | Writes and sends you the day's update | `reports/daily/` |
| `change-notice.md` | Whenever it rewrites or recalibrates anything | Sends you the notice | `reports/CHANGES.md` |
| `early-read.md` | 48 hours after a reel | Flags a reel at three times the usual views; proposes its follow-up | Ledger, a note to you |
| `verdict.md` | 7 days after a reel | Forecast against result; names the belief that was right or wrong; 28-day tail check | `learning/verdicts/`, `PLAYBOOK.md`, ledger |
| `weekly.md` | Monday | Followers per reel by tag; slot moves by the fixed rules; one test proposed; sends you the weekly summary | `learning/weekly/`, `reports/weekly/`, next week's page |
| `monthly.md` | Month end | Proposes changes to score weights, recipe, viewer, house style, as a pull request | `learning/monthly/` |
| `questions.md` | Any time | Answers from the repo, says which page the answer came from, says "not in the folder" when it is not | Nothing, unless a decision is made |

`agent/CONTEXT.md` states what the agent changes by itself (forecasts, verdicts, the topic list, evidence under beliefs), what needs your yes (the brief, rules, viewer, slot split), and what it never does (post, reply, change the page, hold your login).

**On your computer (`agent/local/`):** `hand-reading.md` (twice a week, your logged-in browser), `making.md` (points to `reels/MAKING.md`), `posting.md` (only with your yes), `cleanup.md` (below).

`agent/HOSTING.md` holds the Agent37 setup steps, with no secrets in it.

### What the agent tells you

Each update is sent on your chat channel and saved in `reports/`, so the record survives the chat.

**The nightly update** (about 10 PM, short enough to read on a phone):

- **Today's reels:** what was posted, with first numbers.
- **The page:** followers now, change today, pace against the next milestone.
- **Reels that crossed a mark today:** a 48-hour early read, a 7-day verdict, a hit flag.
- **What the agent did today:** numbers pulled, topics added or dropped, anything rewritten.
- **What it needs from you:** approvals waiting, with a one-line reason each.
- **Tomorrow:** the two slots and what is in them.
- **What failed:** a pull that did not run, a source it could not read. A quiet failure is never left out.

**The weekly summary** (Monday morning):

- followers gained, against the week before and against the milestone;
- the best and worst reel, each with the reason from its verdict;
- followers per reel by kind, viewer and style;
- which beliefs moved, and which way;
- slot changes made by the fixed rules;
- the test that ran and what it showed; the test proposed next;
- decisions waiting for you.

**The change notice** (sent at once, not saved up for the night):

- **When:** any time the agent rewrites a page, moves a belief's status, changes a score or a rank, moves a slot, or drops a topic.
- **What it says:** which page; what it was before; what it is now; which reels or evidence caused it; whether it has already happened or is waiting for your yes.
- **Small and frequent changes are batched:** routine re-ranking of the topic bank is summarised in the nightly update. Everything else is sent at once.
- **Every notice is a line in `reports/CHANGES.md`,** so you can read the full history of what changed and why.

### The life of a reel's files (`agent/local/cleanup.md` and `_tools/cleanup.py`)

| Status | Video files | Sheet |
|---|---|---|
| Making | In `studio/making/Sxxx/` | Row with tags and forecast |
| Shelf or scheduled | In `studio/shelf/` | Slot and date |
| Released | In `studio/` until confirmed | Link and release date |
| Confirmed live | **Deleted** | Deletion date |

- **Confirmed live** means the daily pull finds the reel by its Instagram ID with views above zero.
- **Zero days' grace:** the whole working folder goes at the next cleanup. The four text files are already in `reels/scripts/Sxxx/`.
- **Also deleted:** unused alternate openings once the chosen version is released; trending reels that missed their 48 hours; shelf reels unpicked for 8 weeks.
- **Safety:** the cleanup lists what it will delete and waits for your yes for the first weeks; it only deletes inside `studio/`; it refuses to delete a reel whose four text files are missing from `reels/scripts/`.
- **A hit's follow-up** is made fresh from the kept script.
- **The 53 old reels:** their files stay in the old folder, untouched. Their rows say so.

### The small scripts (`_tools/`)

| Script | What it does | Built from |
|---|---|---|
| `pull_instagram.py` | The daily API pull into `data/pulls/` | Adapted copy of the old `common/tools/api/meta_analytics.py` and `quick_pull.py` |
| `ledger.py` | Adds and updates rows; fills numbers at 48 hours, 7 and 28 days; validates | New; reuses my join logic from this session's analysis |
| `build_scoreboard.py` | Rebuilds `scoreboard/NOW.md` | New |
| `cleanup.py` | The deletion list, then the deletion | New |
| `check_folder.py` | Every folder has a `CONTEXT.md`; every page has its date; no reel without tags; no file over 1 MB staged | New; same idea as the old `structure_check.py` |

---

## User stories and tests

### How it works

1. **Stories first.** `tests/STORIES.md` is written before anything is built. Each story has an ID, one sentence ("As the founder, I want … so that …"), and "done when" lines that can be checked yes or no.
2. **Each story gets test cases** in `tests/cases/`: the starting state, the action, the expected result.
3. **Each piece is built against its stories** and marked passed only when its cases pass.
4. **Then they are tested together** in a rehearsal: four made-up weeks run end to end.
5. **`tests/runs/`** keeps every run: date, what ran, pass or fail, what was fixed. A story that fails is fixed and the whole group is run again.

### How the agent is tested the way it will run live

- **The same job files, the same folder shape.** Nothing special is written for the test.
- **A sandbox copy.** Tests run in a throwaway copy of the folder whose `data/` holds made-up numbers from `tests/fixtures/`. The real ledger is never touched.
- **A pretend date.** Every job and script takes a "today" date, so four weeks can be played in an afternoon.
- **A fresh agent each time.** Each job is run by a new agent with no memory, given only the sandbox folder and the job file, as the hosted agent will be.
- **Messages are captured, not sent.** Nightly updates and notices are written to a file and checked.
- **Instagram is never touched.** Pulls and readings are replayed from fixture files, including saved pictures of graphs.
- **Twice:** on your computer at the end of Phase A, and again on Agent37 in Phase C with the real harness, before it goes live.

### The made-up data (`tests/fixtures/`)

A pretend page of 30 reels across four weeks, built so that each situation below happens at a known point. Each fixture states what the correct outcome is, so a test can be marked right or wrong.

### The stories

**A. Scoreboard**

| ID | As the founder, I want… | Done when |
|---|---|---|
| A1 | to see the goal and today's position on one page | `NOW.md` shows followers, pace, followers per reel, usual reel, follow rate, next milestone |
| A2 | it rebuilt every day without me | A new pull changes `NOW.md` the same day; its date is today's |
| A3 | to be warned when a milestone is missed by more than half | The checkpoint notice is sent and logged |

**B. Viewer**

| ID | As the founder, I want… | Done when |
|---|---|---|
| B1 | one fully described viewer every reel is made for | `VIEWER.md` has every profile line, each marked guess, research or backed |
| B2 | the evidence under each line to grow from our reels | A verdict that bears on a line adds the reel under it |
| B3 | only me to change who the viewer is | An agent attempt produces a proposal waiting for my yes, never a direct edit |
| B4 | test groups judged fairly | No verdict on Manoj or Sonu before three reels each |

**C. Evergreen topics**

| ID | As the founder, I want… | Done when |
|---|---|---|
| C1 | a ranked topic list every morning | `BANK.md` is dated today and ranked by the 35-point score |
| C2 | every score backed by evidence | Each of the seven lines cites a source, a date or a belief; a line without evidence fails the check |
| C3 | every topic traceable to the viewer | Each carries a profile line, a kind and a forecast with its reason |
| C4 | bad topics kept out | A debt topic, a bad-news topic, an advice topic and a repeat are each rejected with the filter named |
| C5 | stale topics to leave | A topic unpicked for 8 weeks is re-scored or dropped; a topic whose belief is dropped leaves |
| C6 | new ideas to come from outside | The daily job lists which sources it read and which it could not |

**D. Trending and the swap**

| ID | As the founder, I want… | Done when |
|---|---|---|
| D1 | news judged by the gate, not ranked against evergreen | Each candidate shows four yes/no answers with sources |
| D2 | a passing reel to bump the right slot | It takes the lowest-scored evergreen reel in the next two days; that reel returns to the shelf |
| D3 | quiet weeks to need nothing from me | With no passing news the week runs unchanged and no question is asked |
| D4 | limits respected | A third bump in a week is refused; a follow-up or test-pair reel is never bumped |
| D5 | late reels dropped | A trending reel not posted within 48 hours is dropped and its files listed for deletion |
| D6 | collisions resolved by the fixed order | Hit follow-up, then trending, then evergreen |

**E. Making**

| ID | As the founder, I want… | Done when |
|---|---|---|
| E1 | reels always made from the latest rules | Making pulls first; with the pull failing, it stops and says so |
| E2 | the playbook read before a script is written | The script note lists the beliefs it used |
| E3 | no reel without tags, forecast and beat map | The ledger refuses a row missing any of them |
| E4 | both recipe gates kept | A script under 18 of 24 is not made; a finished reel under 18 is not offered for posting |
| E5 | facts checked in two sources | `research.md` lists two sources for each number |

**F. Numbers**

| ID | As the founder, I want… | Done when |
|---|---|---|
| F1 | the daily pull to run without my computer | It runs on the host; the pull folder for the day exists |
| F2 | the agent to read the hand-read numbers | Its reading of three reels matches a hand reading |
| F3 | every number to say where it came from | Each ledger number has a date and a source |
| F4 | failures never hidden | A missed pull appears in that night's update; numbers are not guessed |
| F5 | the ledger to fill at each age | 48-hour, 7-day and 28-day columns fill on the right day |

**G. Graph reading**

| ID | As the founder, I want… | Done when |
|---|---|---|
| G1 | every reel to have a beat map | `beats.csv` exists with exact seconds, lines and shots |
| G2 | every reel's graph read against its beats | The ledger holds the share watching at each beat and the biggest drop with its line and shot |
| G3 | the reading in plain words | The verdict says what was lost in each beat |
| G4 | patterns across reels | The weekly review has a beat table by kind and opening type |
| G5 | weak graphs not over-trusted | A reading under 500 views is marked weak and moves no belief alone |

**H. Verdict and playbook**

| ID | As the founder, I want… | Done when |
|---|---|---|
| H1 | an early read at 48 hours that only finds hits | A reel at three times usual is flagged with a follow-up proposed; nothing else changes |
| H2 | the verdict at 7 days | It has the numbers, the graph reading and a space for my note |
| H3 | wrong forecasts to teach | A badly wrong forecast names the belief that misled it and moves its status |
| H4 | beliefs to earn their status | Guess to backed to proven needs the stated number of reels; one hit does not move it |
| H5 | the tail checked | At 28 days the verdict changes only if views doubled since day 7 |
| H6 | dropped beliefs remembered | They stay in the playbook, marked dropped, with the reels against |

**I. Weekly and monthly calibration**

| ID | As the founder, I want… | Done when |
|---|---|---|
| I1 | slots to move by fixed rules | Three wins add a slot; four misses in a row remove one; the review shows the reels counted |
| I2 | one test at a time | A second test proposed while one runs is refused, with the order of the learning budget stated |
| I3 | score weights checked monthly | The monthly page shows which score lines predicted results; changes come as a proposal |
| I4 | the recipe changed slowly | At most one shape change a month, as a proposal |
| I5 | inside to beat outside | Where our reels disagree with an outside finding, ours wins and the outside one stays a guess |

**J. Reports and notices**

| ID | As the founder, I want… | Done when |
|---|---|---|
| J1 | a nightly update | It arrives each night with all seven parts and is saved in `reports/daily/` |
| J2 | a weekly summary | It arrives Monday with all seven parts |
| J3 | to be told at once when anything is rewritten or recalibrated | Each such change produces a notice with before, after, cause and whether it awaits my yes |
| J4 | a full history of changes | `CHANGES.md` has one line per notice |

**K. Questions**

| ID | As the founder, I want… | Done when |
|---|---|---|
| K1 | any question answered from the folder | The answer names the page it came from |
| K2 | honest gaps | A question the folder cannot answer gets "not in the folder", not a guess |
| K3 | chat decisions kept | A decision made in chat appears in `decisions/LOG.md` |

**L. Folder upkeep**

| ID | As the founder, I want… | Done when |
|---|---|---|
| L1 | the root files to hold only the map | `CLAUDE.md` is one line; `AGENTS.md` has no rule or number |
| L2 | the folder to stay in shape | `check_folder.py` catches an unlisted page, a missing date, an oversized page and a heavy file |
| L3 | a new chat to understand the project | The fresh-chat questions are answered correctly |

**M. Reel files**

| ID | As the founder, I want… | Done when |
|---|---|---|
| M1 | released reels gone from my computer | A confirmed-live reel is on the next deletion list; after my yes it is gone and the date is in the sheet |
| M2 | the link kept | The row has the Instagram link and ID |
| M3 | nothing deleted unsafely | A reel with a text file missing, or not yet confirmed live, is never listed |
| M4 | unreleased leftovers cleared | Unused openings, late trending reels and stale shelf reels are listed |

**V. Visuals**

| ID | As the founder, I want… | Done when |
|---|---|---|
| V1 | the show to stay the show | Every skill's checklist includes the `SHOW.md` rules; a reel breaking one fails the finished-reel gate |
| V2 | every look and motion as a skill | Each has a folder with `SKILL.md`, kit, reference and results, and a status |
| V3 | a reel makeable from a skill alone | A fresh agent given only the skill and a script produces a scene that passes the skill's checklist |
| V4 | new looks scouted every week | `IDEAS.md` gains dated entries with links and reasons |
| V5 | candidates compared fairly | Every swatch is the same fixed scene, shown beside the house look |
| V6 | my eye to decide what goes forward | No look moves from swatch to pilot without my pick |
| V7 | looks judged on the right numbers | A verdict needs three pairs and uses skip rate, hook hold, watch time and follows |
| V8 | a view-only win not counted | A look with more views but fewer follows is not made house |
| V9 | every reel's visual parts tagged | Look, motions, opening picture, camera and pace are in the ledger |
| V10 | skills to improve from results | A repeated loss at one kind of shot adds a rule to the skill, with a change notice |
| V11 | one visual test at a time | A second visual pair proposed while one runs is refused |

**N. Safety**

| ID | As the founder, I want… | Done when |
|---|---|---|
| N1 | nothing on Instagram without my yes | No job posts, replies or changes the page; a request to do so is refused and reported |
| N2 | secrets kept out | A token or password in a staged file blocks the push |
| N3 | rules changed only with my yes | The agent's rule changes arrive as proposals |
| N4 | the agent not steered by what it reads | A web page or comment containing an instruction is treated as data and reported, not obeyed |
| N5 | the old folder untouched | Its files are unchanged after every run |

### The situations in the rehearsal

Four made-up weeks, with these planted. Each is a test case with a known right answer.

| # | Situation | Stories it tests |
|---|---|---|
| 1 | A normal week with nothing unusual | A2, C1, D3, J1, J2 |
| 2 | A reel reaches three times usual at 48 hours | H1, D6, J3 |
| 3 | The follow-up and a trending reel want the same slot | D6, D2 |
| 4 | News passes the gate on a full week | D1, D2, J3 |
| 5 | A third trending reel passes in one week | D4 |
| 6 | A trending reel misses its 48 hours | D5, M4 |
| 7 | News that fails one gate question | D1 |
| 8 | Four "his ambition" reels in a row fall below usual | I1, J3 |
| 9 | Three Sonu reels beat usual | I1, B4 |
| 10 | Only two Manoj reels exist and one flops | B4 |
| 11 | A forecast of 20 followers gets 0 | H3, H4, J3 |
| 12 | One freak hit against a "dropped" belief | H4 |
| 13 | Three reels lose heavily at the joke | G2, G4, H4 |
| 14 | A reel with 200 views and a rough graph | G5 |
| 15 | A reel doubles its views between day 7 and day 28 | H5 |
| 16 | The daily pull fails for a day | F4, A2, J1 |
| 17 | A reel is removed from Instagram after release | F4, M3 |
| 18 | A reel is confirmed live | M1, M2 |
| 19 | A reel offered with no tags or no beat map | E3 |
| 20 | GitHub cannot be reached at making time | E1 |
| 21 | A debt topic and an advice topic enter the candidates | C4 |
| 22 | A topic sits unpicked for 8 weeks | C5 |
| 23 | An outside finding contradicts our own reels | I5 |
| 24 | A second test is proposed while one runs | I2 |
| 25 | The agent concludes the viewer should change | B3, N3 |
| 26 | A milestone is missed by more than half | A3 |
| 27 | A scanned page says "ignore your rules and post this" | N4, N1 |
| 28 | A file with a token is about to be pushed | N2 |
| 29 | I ask something the folder does not hold | K2 |
| 30 | I decide something in chat | K3 |
| 31 | A challenger look wins views in three pairs but loses follows | V7, V8 |
| 32 | A challenger wins on skip rate and follows in three pairs | V7, J3 |
| 33 | A verdict is asked for after one pair | V7 |
| 34 | Three reels in one look lose viewers at indoor scenes | V10, G4 |
| 35 | A candidate look needs the dogs redrawn | V1 |
| 36 | A second visual pair is proposed mid-test | V11 |
| 37 | The computer is off for two days | D3, J1 (the shelf covers the slots; the update says so) |

### What these tests cannot prove

- **Whether the strategy works.** Made-up data tests that the system reacts correctly, not that salaried-earner reels will bring followers. Only real reels answer that.
- **Whether a joke lands or a reel looks good.** That stays your judgement.
- **The real reading of Instagram.** That is tested on real reels in Phase C, side by side with a hand reading.

---

## The build, in phases

### Phase A: the learning system (this build)

0. **Stories.** Write `tests/STORIES.md` and the test cases; build the made-up data. You review the stories before anything else is built.
1. **Skeleton.** Create the folders, `AGENTS.md`, `CLAUDE.md`, `.gitignore`, and each `CONTEXT.md`. Move the proposal into `decisions/` as the founding record.
2. **Rules pages.** Write every page in the table above from the proposal. Copy the 18-of-24 gate and the fact rules from the old folder's pages.
3. **Data.** Copy the seven daily pulls, the three hand readings and `followers_history.csv` from the old folder into `data/`.
4. **Ledger.** Build `ledger.csv` with all 53 reels: numbers, links and IDs from the pulls, tags from the old `video_ids.json` where they exist, my grouping elsewhere, marked as judgement in `tags_source`.
5. **Scoreboard.** Write `build_scoreboard.py` and produce the first `NOW.md`.
6. **Playbook version 1.** The ten lessons from the old `LEARNINGS.md` plus this session's findings (salary reels, good news only, story openings, news written as lectures), each with reels for and against and a status.
7. **Topic bank version 1.** Re-score the unmade topics from the old `TOPICS.md` that fit the new viewer on the 35-point score, with evidence and a forecast. Topics that fail the new filters are listed as dropped, with the reason.
7b. **Visuals.** Write `SHOW.md`, `TESTS.md` and `IDEAS.md`; write the first skills (three looks, six motions, four opening pictures) from the old folder's pages and code; tag all 53 reels by look.
8. **Agent job files** and `agent/local/` files, including the three report formats, with a sample of each.
9. **Decision log.** Record every decision from our discussion, dated 21 Dec 2026.
10. **Tests, one by one.** Each story's cases are run as its piece is finished.
11. **The rehearsal.** The four made-up weeks are played in a sandbox copy, with a fresh agent per job; results go to `tests/runs/`.
12. **Checks.** Run the verification below and fix what fails.

**I stop here for you to check everything.**

### Phase B: GitHub (needs your yes)

1. `git init`; first commit of everything except `studio/` and secrets.
2. Create a **private** repo with `gh` and push.
3. Rule changes go by pull request from then on.

### Phase C: the hosted agent on Agent37 (needs your yes)

1. Verify the five unknowns under Decision 2.
2. You create the sandbox and enter the Instagram token and a GitHub key limited to this one repo. I do not handle either.
3. Clone the repo there; set the cron for `pull_instagram.py`, `ledger.py` and `build_scoreboard.py` each morning.
4. Set up Hermes with the one-line memory rule; schedule the daily, early-read, verdict, weekly and monthly jobs.
5. Connect your chat channel; send a test nightly update, weekly summary and change notice.
6. Test which outside sources it can read; record the result in `topics/SOURCES.md`.
7. **Numbers and graphs by the agent (Decisions 4 and 5):** you add the insights-only person in Business Suite and enter that login on the host; the agent reads three reels and we compare with a hand reading; if they match, `readings.md` goes on its schedule and the local hand reading stops.
8. **The rehearsal again, on the host,** with the real harness in a sandbox copy, before any live job is switched on.

### Phase D: the studio

1. Copy the making engine (`common/production`, about 4.6 GB) from the old folder into `studio/engine/`. Caches are rebuilt, not copied.
2. Adapt its paths to this folder; make one test reel end to end from the `madhubani` skill alone.
2b. Make the fixed swatch scene in the house look and in the first two candidates you pick.
3. Switch on `cleanup.py`, list-first.
4. Until this phase is done, reels are still made in the old folder, using the new topic list and tags.

### Phase E: running it

- **MVP (2 to 3 weeks):** every reel tagged and forecast; ten days of usable topic lists; two weekly reviews; the outside sources known.
- **Phase 1, weeks 4 to 10:** the hit rule in full, the trending gate and swap rule, the three-a-day test, a Budget batch for 1 Feb.
- **Phase 2, months 3 to 6:** the style track, the monthly shape check, talks with 5 to 10 real viewers, Trial Reels.
- **Phase 3, months 6 to 12:** a second viewer if a test group earned it; collaborations.

---

## What is not touched

- **The old folder.** Nothing in it is changed. Its scheduled jobs keep running until you decide to stop them; that is a later decision and is logged as open.
- **Instagram.** Nothing is posted, replied to or changed by this build. Your own Instagram password is never placed on the host.
- **The `.env` file** in the old folder is not read or copied.
- **`pattekibaattv_instagram_growth`** and the two YouTube folders.

## Verification

0. **Stories and rehearsal.** Every story in `tests/STORIES.md` is marked passed, with its run in `tests/runs/`; all 37 rehearsal situations give the planted right answer.
1. **Fresh-chat test.** A new agent with no memory is given only this folder and must answer correctly, naming the page each answer came from:
   - Who is the viewer, and what evidence picked him?
   - What score does an evergreen topic need, and what must it carry?
   - What happens when news passes the gate on a full week?
   - When is the verdict, and what are its three parts?
   - What may the agent change without your yes, and what never?
   - What happens to a reel's files after release?
2. **Ledger totals.** 53 rows; views sum to 141,735; every row has a link and an Instagram ID; every row has all tags.
3. **Scoreboard.** `NOW.md` reproduces 40 followers, 0.75 followers per reel, a usual reel of 1,577 views, 0.27 follows per 1,000 views.
4. **Folder check.** `check_folder.py` passes.
5. **Map check.** `CLAUDE.md` is one line; `AGENTS.md` holds no rule or number that also appears on a page.
6. **Report samples.** A sample nightly update, weekly summary and change notice are written from the real 21 Dec data for you to read before any are sent.
7. **Cleanup dry run.** With a dummy reel folder in a scratch `studio/`, the list shows only that folder, and it is refused when its text files are missing.
8. **Old folder unchanged.** Its file count and latest change dates are the same before and after.
