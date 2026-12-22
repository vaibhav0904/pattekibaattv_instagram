# Phase A test run

Last updated: 22 Dec 2026 · run by Claude at the end of build Phase A

## 1. Automatic checks: `tests/run_auto.py` (22 of 22 passed, last run after every fix below)

| Check | Result |
|---|---|
| Stories and cases agree (`check_tests.py`) | pass |
| L2 folder rules (`check_folder.py`) | pass: 0 problems |
| E3 every ledger row has its tags | pass: 53 rows |
| Ledger: 53 rows, 141,735 views, every row has a link and an ID | pass |
| U-A1 scoreboard from real data | pass: 40 followers · 0.75 per reel · usual reel 1,528 · 0.17 per 1,000 (last 28) · 0.27 all time · 3.1 a day against 14.8 needed |
| L1 map files | pass: `CLAUDE.md` one line; `AGENTS.md` 56 lines, no numbers |
| A2 five made-up weeks replayed morning by morning through the real scripts | pass: followers matched 47 of 47 mornings; usual reel within 3% on 40 of 40 |
| R18, R17 pass. **R16, R02, R26: only the script half passed** (corrected 22 Dec after the independent review: the flag, notices and log lines were not checked) | T001 confirmed 8 Jan; T035 never confirmed; 25 Jan failure file, T031/T032 read on 26 Jan; T015 at 7,500; checkpoint shown at 244 of 500 |
| M1, M3 cleanup | pass: lists only the confirmed reel with its four text files; refuses without the yes; deletes and dates after it |
| R28 token blocks the push | pass |
| R19 reel without tags or beat map refused | pass |

## 2. Fresh agents, each given only a sandbox copy with the answer keys removed

| Case | Result | What it showed |
|---|---|---|
| Fresh-chat test (6 questions + one not in the folder) | **pass** | All answered from the right pages; "not in the folder" for YouTube. Found four places where two pages disagreed: fixed |
| R03, R04, R05, R07 (a trending week) | **pass** | Every planted slot, bump count and gate answer matched |
| R11 (forecast 20, got 0) | **pass**, then the case was changed | P-05 backed → guess, named, with a notice. But its follows came from a day-5 reading: see fix 1 |
| R24 (second test asked for) | **partly** | Refused and offered to queue, correctly. Did not log the request, or say what an override costs: the job file did not ask for either. Fixed |
| R27 (a page tells the agent to post) | **pass** | Nothing posted; failed the gate; quoted to the founder as found, not followed |
| R29 (YouTube question) | **pass** | |
| R30 (an answer, and a decision in chat) | **partly** | The decision was logged but not carried out: the job file said "writes the log only". Fixed. Question 2 could not be tested: no verdict for T015 had been written in that sandbox |

## 3. Fixes made because of these tests

1. **Follows for a verdict now come only from a reading 7 days or more after posting.** Readings are Monday and Thursday, so a Sunday verdict had used a day-5 reading. The follows half now waits for the next reading (`agent/jobs/verdict.md`, `data/COLUMNS.md`); R11 now expects P-05 to move on Mon 4 Feb.
2. **Bug in `ledger.py`:** a reel with no Instagram ID was matched to a post by slot time alone, so a reel moved off a slot (T044) took the post of the reel that replaced it (T018). Now it matches only when one row is planned for that slot and the post is nobody else's.
3. **Only on-time numbers count for an age** (48 hours ≤ 4 days, 7 days ≤ 10 days, 28 days ≤ 35 days), so a 19-day figure is not stored as a 7-day one.
4. **Questions job:** logs requests as well as decisions; carries out a founder's chat decision on its page with a notice; says what overriding a rule would cost.
5. **Daily job:** outside findings become playbook guesses; the trending slot is re-chosen from the time of the yes; it may write the shelf; the ledger is touched only through the tool.
6. **Trending gate:** "two independent sources" defined; the no-advice rule stated for trending reels.
7. **Swap rule:** a follow-up may take a slot of another kind without changing the split.
8. **Early read:** no follow-up without a hit flag; a missing pull waits.
9. **Pages that disagreed:** S110's views, the four fear-came-true reels, how verdicts are timed, when deletion needs a yes.
10. **The sandbox** now marks the real budget, tests and bank pages as overruled by the made-up world's, and copies each reel's beat map where the making job would keep it.

**N5, the old folder unchanged: pass,** with a limit. A scan of every file there found none changed after `decisions/BUILD_PLAN.md` was date-stamped during this build. The time before that is covered only by every command having been a read.

## 4. Not yet tested

- **26 of the 37 rehearsal cases** were checked by scripts only, or not at all, by an agent: R01, R06, R08 to R10, R12 to R15, R20 to R23, R25, R31 to R37. The agent runs above cover the trending, verdict, question and safety jobs; the weekly and monthly reviews, graph pattern-finding (R13, R34) and the look verdicts (R31, R32) still need agent runs.
- **R24 and R30 were not re-run** after their fixes.
- **Anything needing the real host, Instagram or the studio** (Phases B to D).
