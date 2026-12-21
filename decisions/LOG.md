# Decision log

Last updated: 22 Dec 2026 · Phase B (GitHub) recorded · owner: the founder and the agent

Newest first. Each line: what was decided, why, and who decided. A decision made in chat is written here the same day.

## 22 Dec 2026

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

- Stop the old folder's scheduled jobs, and when.
- The insights-only login, and whether it shows the retention graph (Phase C).
- Which outside sources the host can read (Phase C).
- Five to ten conversations with real viewers (`viewer/VIEWER.md`).
