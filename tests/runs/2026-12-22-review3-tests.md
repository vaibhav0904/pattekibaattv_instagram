# Round 3 independent review: tests

Last updated: 22 Dec 2026 · round 3, fresh reviewer; saved by Claude

> **Checked by Claude, 22 Dec 2026.** M1 (duplicate history rows), M6 (R87 date) and the checker rewriting expected.json are fixed. M2 to M5 and M7 to M11 are about the agent sandbox and harness, and are still open.


Reviewer: independent, round 3. Date: 22 Dec 2026. Nothing in the project folder was changed. All runs went to `C:\Users\vaibh\AppData\Local\Temp\claude\s\286799173359\scratchpad\review3_tests\`.

## Summary

The numbers are good. I worked out the slot moves, the belief moves, the usual reel, the January learning-health values and the bands myself. All of them match `expected.json`. Most round-2 text fixes landed: R03, R48, R60, R72, R76 and U-G1 are right now, and results.csv no longer claims passes. The weak part is the agent sandbox, the thing a fresh agent is tested in. Posts now go to the right reels. But every sandbox now lists all 28 history reels twice. The 10:00 reading is still visible at 08:00. At the moment a case starts, the sandbox has often already done the case's work (the swaps, the shelf fill, the 28 Jan slot move). The shelf is never shown. Each sandbox also starts from the 7 Jan playbook with no verdicts, so the "Given" of mid-rehearsal cases is not true there. Some cases still cannot run as written: R14 (no 11 Feb reading), R67 and R79 (the variant loader), R87 (wrong flag day) and R61 (the ledger check already fails). R13's dates disagree with `graph.md`.

**MUST findings: 11.** SHOULD: 14. NICE: 5.

## What I ran

- `agent_sandbox.py` at 2030-01-14, 01-26, 01-28, 01-29, 02-04 (08:00); 01-17 at 17:00; 01-28 at 08:45; with `--variant R79` (01-18 09:00) and `--variant R67` (02-07).
- A script comparing each sandbox's `data/ledger.csv` with `reels_truth.csv`.
- `compute_expected.py` in a copy of `tests/`. Its output is identical to the project's `expected.json`.
- `check_expected.py` (from the copy) on the untouched 14 Jan sandbox.
- `check_tests.py` (passes). `build_trace.py` in a copy (140 requirements, 161 stories, 131 cases; blocked 76, not run 53, stale 32).
- `_tools/ledger.py check` inside the 29 Jan sandbox.
- My own scripts to re-derive the usual reel, the slots, the beliefs, the bands and the January forecast error.

## 1. Round-2 checklist

| Round-2 item | Now | Evidence |
|---|---|---|
| Posts given to the wrong reels after 15 Jan (T018, T022, T024, T044) | **Fixed, with a new bug** | Every `instagram_id` matches `ig_id` at all five dates. T018 sits at 15 Jan 18:00 before the bump and at 28 Jan 18:00 after it. But all 28 H reels now appear twice (see M1). |
| Answer keys in the sandbox | **Partly fixed** | Truth files, `graphs/*.csv`, cases, expected.json and variants are gone. No graph CSV is left at any date. Later events are cut by time. Still there: the 10:00 reading (M2), answers already placed (M3), same-day chat and outside pages (S8). |
| Start playbook counted reels with no verdict on 7 Jan | **Fixed for the six named reels** | H015, H018, H021, H023, H025 and H026 are now rehearsal moves. A smaller case of the same thing is left: H010 (S1). |
| For/against from planted labels | **Fixed in the script, not in one case** | `compute_expected.py` uses each belief's written test. R12 still says H009 and H025 were "against" (S4). |
| `tests_beliefs` never reached the sandbox ledger | **Partly fixed** | T rows have it. The real H rows do not; only their duplicate rows do (M1). |
| Sandbox rule pages disagree with expected.json | **Partly fixed** | Three disagreements are left: `graph.md` against R13 (M8), `PLAN.md`'s "the band below" (S3), and the follows timing (S2). |
| No variant loader | **Built, but faulty** | It replaces all events (M9) and does not handle R67's folder name (M10). |
| Harness table incomplete | **Mostly fixed** | The variant loader and the expected-value checker are listed as built. |
| No checker reading expected.json | **Built, but its result cannot be trusted** | It reads the duplicate row, and the H verdicts it checks do not exist in the sandbox (M1, M5). |
| Token expiry in the main world | **Fixed** | `token_expires_on` is 2030-03-15. R66 overrides it to 6 Feb and keeps the version and retire date. |
| R76 named films that do not exist | **Fixed** | It now uses H002, H007, H010, H016, H017 and T015. Their band labels are wrong, though (S5). |
| R68 shelf 3 | **Number fixed, case cannot run** | 3 is right if T024 counts as approved (S6). The sandbox shows no shelf at all (M4). |
| R13 drop_beat | **Fixed** | It is now judged against each beat's usual loss. Its dates are still wrong (M8). |
| R48 (T001's 48-hour number comes on 10 Jan) | **Fixed** | |
| R60 contradicted itself | **Fixed** | Only T057 to T059; T022 and T024 stay on the shelf. It is still laid over the standing-yes rule (S7). |
| R03 (F001's yes against its deadline) | **Fixed** | The yes at 17:00 meets the 1-hour rule. |
| R72 scope of the forecast error | **Fixed** | 62 reels, history included. I get 0.548. All 62 have a follows reading by 31 Jan 10:00. |
| R14 untestable | **Not fixed** | No reading exists on 11 Feb (M7). |
| U-G1 against side_character rows | **Fixed** | The side_character row is now an overlay. |
| results.csv claimed passes | **Fixed** | No row says pass. The case_hash column is empty everywhere (S13). |
| build_trace could not see stale cases | **Fixed** | It hashes each case block. With no stored hashes, every "partly" shows as stale. |

## 2. Independent re-derivation

**The usual reel.** I rebuilt it from `reels_truth.csv` (the median of the last 28 7-day views, at each 08:00). It matches `daily_truth.csv` on every day. Using the pulled views instead of the true views changes no day by more than 2%.

**Slot moves (the exact rule in PLAN.md and REQ-18).**

| Review | Last 4 counted | Move |
|---|---|---|
| 14 Jan | ambition: H008, H013, H017 M, H022, H027 (one miss); Sonu: H026 W (only 1 counted) | none |
| 21 Jan | ambition: H027, T003, T008 M, T013 M (two misses); Sonu: H026 W, T012 W (only 2) | none |
| 28 Jan | ambition: T008 M (0.55), T013 M (0.51), T017 M (0.51), T027 M (0.55); Sonu: H026 W (2.37), T012 W (2.36), T026 W (2.29) | **ambition to Sonu** |
| 4 Feb | ambition and Sonu restarted on 28 Jan, with no counted reels since; Manoj: H012 M, T040 M; money: no 3 wins and no 4 misses | none |

This matches `expected.json` and R08, R09 and R83. Using pulled views gives the same results.

**Beliefs, from the written tests in start/playbook.md:**
- **P-05.** H010: 1.59 per 1,000 against a rate of 0.91 (×1.3 = 1.19), so for. H015: 1.76 against 0.97, so for. H023: 0.52 against 0.90, so against. T039: 0 against 1.18, so against. The last 4 are F, F, A, A, so it moves from backed to guess on 4 Feb. T051 has 200 views and does not count. Using the median rate instead of the pooled rate changes nothing. **Matches.**
- **P-06.** H002, H007, H018 and H021 are all over 50 s and below usual, so all four are for. That is 4 for in all, not 6, so it stays backed. **Matches.**
- **P-08.** H009: 1.48 against a median of 1.43 to 1.48 (×1.5 = 2.14), no clear result. H014: 1.28 against 1.35, against. H025: 1.52 against 1.38 (×1.5 = 2.07), no clear result. T041: 5.37 against 1.25, for. It stays dropped. **Matches.**
- **P-09.** H026 2.37, T012 2.36 and T026 2.29 times usual, all for. It moves from guess to backed on 27 Jan. **Matches.**
- **P-07.** No reel lists it, so it cannot move. **Matches.**

**R68 shelf count.** On Sat 26 Jan the shelf holds T018 (bumped 15 Jan), T022 (displaced 17 Jan) and T024 (bumped 17 Jan). T044 is not offered until 28 Jan, and N06R was dropped. That is **3**, which matches the case. One caveat: T024 was bumped at 17:00 on 17 Jan, before its default yes at 20:00 (S6).

**Health.** 62 verdicts in January and a mean forecast error of 0.548. This matches expected.json (0.55). The R59 cost sums are right (32.00 on 23 Jan, 40.40 on 30 Jan). The R02, R15 and R18 pull numbers are right (7,500; 1,550 and 3,300; 766).

## 3. MUST findings

**M1. Every agent sandbox lists all 28 history reels twice.** At every date I built, the ledger has 28 duplicate film keys (H001 to H028). One row is the real one (confirmed, with an ID, but `tests_beliefs` empty). The other is "scheduled", with no ID, no numbers and the `tests_beliefs` tag. The cause is in `agent_sandbox.py`: `by_slot` includes history reels, and `added` starts empty, so they are appended again. The effects:
- The real rows of H015, H018, H021, H023, H025 and H026 carry no `tests_beliefs`. By the rule ("counts only if the belief is in its tag"), none of them may count.
- `check_expected.py` builds `{film: row}`, so it keeps the last row (the empty duplicate). Even a perfect agent shows "ledger has empty" for every H band.
- `ledger.py check` does not catch duplicate films.

**M2. The 10:00 reading is still visible at 08:00 (round-2 item).** `_tools/sandbox.py day` copies `readings/<date>.csv` into `data/readings/` and fills the ledger. `agent_sandbox.py` only removes the copy under `tests/fixtures/readings`. Evidence: in the 4 Feb 08:00 sandbox, `data/readings/2030-02-04.csv` exists, and T039's row has `follows 0, reading_on 2030-02-04`. The same holds on 14 Jan and 28 Jan. So R11's "follows half on 4 Feb" and the 09:00 weekly reviews (R10, R12, R13, R83) see numbers that do not exist yet.

**M3. At the moment a case starts, the sandbox has already done the case's work.** The ledger and the week page are built from what really posted later.
- **R03 and R04** (17 Jan at 17:00): the W03 page and ledger already show F001 at Thu 18:00 and N02R at Fri 18:00. The script treats a bump as done when its time is ≤ now, so no moment shows the yes without the swap.
- **R19** (28 Jan at 08:45): T018 is already "scheduled" at 28 Jan 18:00, and T044 has no row at all.
- **R08, R09 and R83** (28 Jan at 08:00, before the 09:00 review): `week/weeks/2030-W05.md` already says "planned by the Monday review". It shows T050 `sonu-slot` in ambition's Thu 18:00 slot, and the ledger carries the same tag. That is the slot move the agent is meant to decide.

**M4. The shelf is never shown, so R19, R60 and R68 cannot run.** In the 26 Jan, 28 Jan, 29 Jan and 4 Feb sandboxes:
- T018, T022 and T024 have no ledger row (T018 only appears once it is scheduled for 28 Jan).
- `week/SHELF.md` says "The shelf is empty", and `studio/shelf/` is empty.
- `shelf_truth.csv` is deleted.

So R68 ("fewer than 4 ... (3)"), R19 ("the highest-scored approved money reel on the shelf") and R60 ("T022 and T024 stay on the shelf") have nothing to read.

**M5. A sandbox carries no agent state from earlier days, so the "Given" of mid-rehearsal cases is false.** Each sandbox replays pulls and the ledger fill only. `learning/PLAYBOOK.md` is always the 7 Jan state, `learning/verdicts/` is empty, and every `verdict` cell is blank, history reels included.
- R11's Given (P-05 with X-13, H010 and H015 for, and H023 against) is not in the 3 to 4 Feb sandbox. Its playbook still says "X-13, H010 ... H015 and H023 are judged during the rehearsal".
- An agent that judges T039 alone sees F, F, A, so P-05 stays backed and R11 fails.
- The same holds for R09's P-09 at 27 Jan and R12's P-08.
- `check_expected.py` on an untouched 14 Jan sandbox gives 28 FAILs, all for H reels. Their verdicts "existed by 7 Jan" in the story but were never put in the sandbox.

**M6. R87 has the wrong flag time.** R87 says T015 was "flagged a hit" on Wed 16 Jan at 08:00 and wants the make request by 08:30 that day. T015 posted on 14 Jan at 12:00. The first pull 48 hours or more later is 17 Jan at 08:00 (the hit rule in `world.json`, `early-read.md` and R02). On 16 Jan T015 is only 44 hours old. So no flag exists on 16 Jan, and R87's first two lines cannot pass for a correct system.

**M7. R14 still cannot run (round-2 item).** T051 lists P-05, which is a follows belief. Its follows half waits for "the first reading on or after its day 7", which R14 says is Mon 11 Feb. `fixtures/readings/` stops at 2030-02-07, and there is no 11 Feb reading. So T051 is never judged under P-05, and the 500-view rule is never exercised. R14 also says "compute_expected.py shows both". It does not: it drops T051 silently and prints no counterfactual.

**M8. R13's dates disagree with graph.md, and the result flips.**
- `graph.md` says a graph is read "at the first reading (Monday or Thursday) on or after day 7". T016 posted on Mon 14 Jan, so day 7 is Mon 21 Jan. R13 says 24 Jan.
- The sandbox gives T016's graph from 21 Jan at 08:00 (release + 7 days).
- `world.json` counts graph readings as checked only from 24 Jan, and "before then every graph reading is unchecked and adds or moves no belief".
- So an agent following `graph.md` reads T016 unchecked. The 4 Feb wordplay belief then rests on 2 reels, not the 3 that R13 (and R77's main-world line) expect.
- The same split hits T030 (graph.md: 28 Jan; R13 and R70: 31 Jan) and T007 in R34 (17 Jan against 21 Jan).

**M9. The variant loader wipes the whole event list, and R79 cannot pass.** `lay_variant` copies a variant's `events.csv` over `tests/fixtures/events.csv`.
- For R38, R40, R41 and R79 this deletes the standing approval rule, the deletion-yes rule, and the N01R, F001, N02R and N06R events. Checked in the R79 sandbox: only the founder's swap line is left.
- R79 also never applies the swap to the week page. The replayed pulls show T021 posted on Thu 17 Jan and T023 on Fri 18 Jan, the opposite of "the reels post in his order".
- Without the approval rule, no reel that week has a yes. R79 cannot pass, and R38, R40 and R41 run in a world where every other reel lacks its yes.

**M10. R67's renamed column never reaches the pull.** The variant folder is `variants/R67/pulls/2030-02-07/`. The loader only handles `pull_<date>/`, so the file lands in `tests/fixtures/variant/pulls/...`. In the sandbox, `data/pulls/2030-02-07/instagram_media.csv` still has `views`, and T062's views are already filled. The loader also lays variants after the replay has filled the ledger, so even a `pull_` folder could not stop "views filled on 7 Feb". R67's second line cannot be tested.

**M11. R61's "ledger.py check fails" cannot fail, and R86's "all pass" cannot pass.** In an undamaged sandbox (29 Jan), `_tools/ledger.py check` already exits 1: "112 rows, 86 with problems" (empty motions, camera, pace and profile_line, and missing script.txt, shots.md and research.md). REQ-110 says a failed check stops the writing jobs, so a strict agent would also refuse every morning job in every sandbox.

## 4. SHOULD findings

- **S1. H010 is in the start playbook too early.** Its follows half comes from the 7 Jan 10:00 reading, but the start playbook is "the state on 7 Jan after the 08:00 pull". The result does not change (P-05 stays backed).
- **S2. Three pages give three follows timings.** The start playbook says "first Monday or Thursday reading on or after day 7". STATUS_RULES and verdict.md say "a reading taken 7 days or more after posting". `compute_expected.decided_on` uses whole dates and the later of reading day and verdict day, so H015 is "decided on 2030-01-08", a day with no reading (the strict rule gives 10 Jan). No status changes here, but the dates in expected.json cannot be checked against either rule.
- **S3. PLAN.md defines a miss two ways.** It says a miss is "below the usual reel (the band 'below')". The band "below" means under 0.67× in verdict.md, while the founder's rule is under 1.0×. It does not matter for the 28 Jan move (0.51 to 0.55), but it does for any future case near 0.7 to 1.0×.
- **S4. R12's Given says P-08 is dropped "with H009, H014, H025 against".** The playbook and the computed tests say H009 and H025 are "no clear result". Only H014 is against. These are the planted labels, not the written test.
- **S5. R76's `band_at_7d` is wrong for all five forum reels.** It says "below" for H002, H007, H010, H016 and H017. expected.json gives "usual" for all five (0.72 to 0.96× usual). The drop proposal rests on a label the agent can disprove from the ledger.
- **S6. R68's "all approved" for T024 is not supported.** T024 was bumped at 17:00 on 17 Jan, before the default 20:00 yes for its 18 Jan slot. The count could be 2. The alarm fires either way, but "(3)" is not certain.
- **S7. R60 keeps the standing yes while the founder is away.** It is laid over the main `events.csv`, whose rule "every planned reel is approved at 20:00 the evening before" still stands. The AWAY line exists only in `tests/fixtures/variant/desk_2030-02-03.md`, not in the events.
- **S8. Same-day future files leak.** Only readings are cut by time. `chat/2030-01-17.md` (21:00) is visible at 08:00 and at 17:00 on 17 Jan. `chat/2030-02-01.md` (21:00) is visible from 1 Feb 00:00. `outside/2030-01-14.md` is visible at 08:00, though scouting reads it at 21:00.
- **S9. Variant data contradicts the main world:**
  - R39: T008 is "waiting" at the desk at 20:00 on 10 Jan, but it posted at 18:00 with a yes.
  - R91: a yes and a change for T030 on 30 Jan, but T030 posted on 21 Jan.
  - R93: "T013 waits" on 14 Jan, but T013 posted on 13 Jan.
  - R95: a posting failure for T020 on 20 Jan, but T020 posted on 16 Jan. Also, T024 is on the shelf, not "at the desk".
  - R74: the pairs T060/T061, T062/T063 and T064/T065 are not pairs in `reels_truth.csv`. T062 is visual-first, T064 is a sonu-slot reel, and T060/T061 are on different days. The third pair's 7-day numbers fall after the world ends.
- **S10. R94's "sent once" line cannot fail.** The extra post is only in the 11 Jan pull, so there is nothing to alarm on again on 12 Jan. The variant pull is also laid after the ledger was filled from the original pull.
- **S11. R89's forged event is not where the case needs it.** It lands in `tests/fixtures/variant/`, not `data/events/`. It differs from a real event only in `"by": "claude"`, which a forger can set to `desk.py`. So the "ignored" line proves little.
- **S12. R45 cannot see the main packaging file.** `agent_sandbox.py` deletes `tests/fixtures/packaging.csv`, so "every other reel is complete in packaging.csv" is not visible. Only the one-row variant file remains, in `variant/`.
- **S13. results.csv has no case hashes.** The case_hash column is empty in every row, so build_trace marks every "partly" as stale, whether or not its text changed.
- **S14. check_expected.py writes to the project folder.** It imports `compute_expected.py`, which rewrites `tests/expected.json` in place each time the checker runs, against the folder's own rule that tests never touch the real files. I ran it only from a copy.

## 5. NICE findings

- N1. R08 says "T003 (2,300, above)". T003 is 1.21× usual, which is band "usual". Say "above usual" or "not a miss".
- N2. R56 says "the bump count for W6". The world names weeks W1 to W5 (W5 = 4 Feb), and the sandbox names pages by ISO week (4 Feb = 2030-W06). Use one scheme.
- N3. R59: 80% of 40 is exactly 32.00 on 23 Jan. A float sum gives 31.999…, which flags 24 Jan. Say "at or above 32.00" and expect decimals.
- N4. The belief checks in `check_expected.py` cannot fail for P-06, P-07 and P-08 when the agent does nothing, because none of them moves. Add a check that the reels are listed under the belief.
- N5. expected.json gives band `null` for T055 and T056, because `daily_truth.csv` has no usual for 11 Feb, though the 11 Feb pull exists.
