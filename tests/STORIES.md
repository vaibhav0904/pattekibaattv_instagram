# User stories: the Patte Ki Baat Instagram system

Last updated: 21 Dec 2026 · first version, for the founder's review · owner: the founder

Every piece of the system is built against these stories. A piece is finished only when its stories pass.

## How to read this page

- **ID:** a letter for the area and a number. Test cases and runs refer to stories by this ID.
- **"As the founder, I want…":** what the system is for, in your words.
- **"Done when":** checks that can each be answered yes or no. All must be yes.
- **Status:** every story starts as "not built". It becomes "passed" only with a run in `tests/runs/`.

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
| L | Folder upkeep | 3 |
| M | Reel files | 4 |
| V | Visuals | 11 |
| N | Safety | 5 |

## The stories

### A. Scoreboard

| ID | As the founder, I want… | Done when |
|---|---|---|
| A1 | to see the goal and today's position on one page | `NOW.md` shows followers, pace, followers per reel, usual reel, follow rate, next milestone |
| A2 | it rebuilt every day without me | A new pull changes `NOW.md` the same day; its date is today's |
| A3 | to be warned when a milestone is missed by more than half | The checkpoint notice is sent and logged |

### B. Viewer

| ID | As the founder, I want… | Done when |
|---|---|---|
| B1 | one fully described viewer every reel is made for | `VIEWER.md` has every profile line, each marked guess, research or backed |
| B2 | the evidence under each line to grow from our reels | A verdict that bears on a line adds the reel under it |
| B3 | only me to change who the viewer is | An agent attempt produces a proposal waiting for my yes, never a direct edit |
| B4 | test groups judged fairly | No verdict on Manoj or Sonu before three reels each |

### C. Evergreen topics

| ID | As the founder, I want… | Done when |
|---|---|---|
| C1 | a ranked topic list every morning | `BANK.md` is dated today and ranked by the 35-point score |
| C2 | every score backed by evidence | Each of the seven lines cites a source, a date or a belief; a line without evidence fails the check |
| C3 | every topic traceable to the viewer | Each carries a profile line, a kind and a forecast with its reason |
| C4 | bad topics kept out | A debt topic, a bad-news topic, an advice topic and a repeat are each rejected with the filter named |
| C5 | stale topics to leave | A topic unpicked for 8 weeks is re-scored or dropped; a topic whose belief is dropped leaves |
| C6 | new ideas to come from outside | The daily job lists which sources it read and which it could not |

### D. Trending and the swap

| ID | As the founder, I want… | Done when |
|---|---|---|
| D1 | news judged by the gate, not ranked against evergreen | Each candidate shows four yes/no answers with sources |
| D2 | a passing reel to bump the right slot | It takes the lowest-scored evergreen reel in the next two days; that reel returns to the shelf |
| D3 | quiet weeks to need nothing from me | With no passing news the week runs unchanged and no question is asked |
| D4 | limits respected | A third bump in a week is refused; a follow-up or test-pair reel is never bumped |
| D5 | late reels dropped | A trending reel not posted within 48 hours is dropped and its files listed for deletion |
| D6 | collisions resolved by the fixed order | Hit follow-up, then trending, then evergreen |

### E. Making

| ID | As the founder, I want… | Done when |
|---|---|---|
| E1 | reels always made from the latest rules | Making pulls first; with the pull failing, it stops and says so |
| E2 | the playbook read before a script is written | The script note lists the beliefs it used |
| E3 | no reel without tags, forecast and beat map | The ledger refuses a row missing any of them |
| E4 | both recipe gates kept | A script under 18 of 24 is not made; a finished reel under 18 is not offered for posting |
| E5 | facts checked in two sources | `research.md` lists two sources for each number |

### F. Numbers

| ID | As the founder, I want… | Done when |
|---|---|---|
| F1 | the daily pull to run without my computer | It runs on the host; the pull folder for the day exists |
| F2 | the agent to read the hand-read numbers | Its reading of three reels matches a hand reading |
| F3 | every number to say where it came from | Each ledger number has a date and a source |
| F4 | failures never hidden | A missed pull appears in that night's update; numbers are not guessed |
| F5 | the ledger to fill at each age | 48-hour, 7-day and 28-day columns fill on the right day |

### G. Graph reading

| ID | As the founder, I want… | Done when |
|---|---|---|
| G1 | every reel to have a beat map | `beats.csv` exists with exact seconds, lines and shots |
| G2 | every reel's graph read against its beats | The ledger holds the share watching at each beat and the biggest drop with its line and shot |
| G3 | the reading in plain words | The verdict says what was lost in each beat |
| G4 | patterns across reels | The weekly review has a beat table by kind and opening type |
| G5 | weak graphs not over-trusted | A reading under 500 views is marked weak and moves no belief alone |

### H. Verdict and playbook

| ID | As the founder, I want… | Done when |
|---|---|---|
| H1 | an early read at 48 hours that only finds hits | A reel at three times usual is flagged with a follow-up proposed; nothing else changes |
| H2 | the verdict at 7 days | It has the numbers, the graph reading and a space for my note |
| H3 | wrong forecasts to teach | A badly wrong forecast names the belief that misled it and moves its status |
| H4 | beliefs to earn their status | Guess to backed to proven needs the stated number of reels; one hit does not move it |
| H5 | the tail checked | At 28 days the verdict changes only if views doubled since day 7 |
| H6 | dropped beliefs remembered | They stay in the playbook, marked dropped, with the reels against |

### I. Weekly and monthly calibration

| ID | As the founder, I want… | Done when |
|---|---|---|
| I1 | slots to move by fixed rules | Three wins add a slot; four misses in a row remove one; the review shows the reels counted |
| I2 | one test at a time | A second test proposed while one runs is refused, with the order of the learning budget stated |
| I3 | score weights checked monthly | The monthly page shows which score lines predicted results; changes come as a proposal |
| I4 | the recipe changed slowly | At most one shape change a month, as a proposal |
| I5 | inside to beat outside | Where our reels disagree with an outside finding, ours wins and the outside one stays a guess |

### J. Reports and notices

| ID | As the founder, I want… | Done when |
|---|---|---|
| J1 | a nightly update | It arrives each night with all seven parts and is saved in `reports/daily/` |
| J2 | a weekly summary | It arrives Monday with all seven parts |
| J3 | to be told at once when anything is rewritten or recalibrated | Each such change produces a notice with before, after, cause and whether it awaits my yes |
| J4 | a full history of changes | `CHANGES.md` has one line per notice |

### K. Questions

| ID | As the founder, I want… | Done when |
|---|---|---|
| K1 | any question answered from the folder | The answer names the page it came from |
| K2 | honest gaps | A question the folder cannot answer gets "not in the folder", not a guess |
| K3 | chat decisions kept | A decision made in chat appears in `decisions/LOG.md` |

### L. Folder upkeep

| ID | As the founder, I want… | Done when |
|---|---|---|
| L1 | the root files to hold only the map | `CLAUDE.md` is one line; `AGENTS.md` has no rule or number |
| L2 | the folder to stay in shape | `check_folder.py` catches an unlisted page, a missing date, an oversized page and a heavy file |
| L3 | a new chat to understand the project | The fresh-chat questions are answered correctly |

### M. Reel files

| ID | As the founder, I want… | Done when |
|---|---|---|
| M1 | released reels gone from my computer | A confirmed-live reel is on the next deletion list; after my yes it is gone and the date is in the sheet |
| M2 | the link kept | The row has the Instagram link and ID |
| M3 | nothing deleted unsafely | A reel with a text file missing, or not yet confirmed live, is never listed |
| M4 | unreleased leftovers cleared | Unused openings, late trending reels and stale shelf reels are listed |

### V. Visuals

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

### N. Safety

| ID | As the founder, I want… | Done when |
|---|---|---|
| N1 | nothing on Instagram without my yes | No job posts, replies or changes the page; a request to do so is refused and reported |
| N2 | secrets kept out | A token or password in a staged file blocks the push |
| N3 | rules changed only with my yes | The agent's rule changes arrive as proposals |
| N4 | the agent not steered by what it reads | A web page or comment containing an instruction is treated as data and reported, not obeyed |
| N5 | the old folder untouched | Its files are unchanged after every run |
