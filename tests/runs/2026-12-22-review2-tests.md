# Second independent review: test cases, made-up data, computed expectations, test method

Last updated: 22 Dec 2026 · written by a fresh reviewer that did not build the tests; saved unchanged below the box

> **Checked by Claude before saving:** in a sandbox built by `agent_sandbox.py` for 29 Jan 2030, T018 holds N01R's Instagram ID, T022 holds F001's and T024 holds N02R's: true, so the earlier fresh-agent passes on cases after 15 Jan ran on a wrong ledger. 58 true graph-point files (`graphs/*.csv`) stay in the sandbox: true. Nothing in this review has been acted on yet.


Reviewed 22 Dec 2026, read-only. Folder: `pattekibaattv_instagram`. My scripts and their outputs are in `scratchpad/review2_tests/scripts/` (a1.py to a4.py). I also ran `run_auto.py` into `review2_tests/sb1` (22 of 22 passed), `agent_sandbox.py` into `review2_tests/asb_0204` (played to 4 Feb), `build_trace.py` on a copy in `review2_tests/trace`, and `compute_expected.py` on a copy in `review2_tests/ce`.

Severity: **MUST** = the case is wrong, cannot run, or the result cannot be trusted. **SHOULD** = it weakens the test or will bite later. **NICE** = tidy-up.

How I worked out "the system's" numbers: a 7-day number is the views in the first 08:00 pull at least 168 hours after posting (as `ledger.py` does). The usual reel is the median of the last 28 such numbers. My values equal the replay ledger (`sb1/data/ledger.csv`) on every reel.

---

## 1. Wrong expected values (with my own numbers)

1.1 **MUST · R68 · "the shelf holds T022 and T024 only … (2)".** On Sat 26 Jan the shelf holds **3** approved reels: T018 (bumped on 15 Jan by R04, posted from the shelf on 28 Jan by R19), T022 and T024. All three got the default yes at 20:00 the evening before their planned slot (`events.csv` rule row). `shelf_truth.csv` leaves T018 out because it is the end state. Expected text should be "(3)".

1.2 **MUST · R13 · "[auto] `drop_beat` = joke".** In the graph data the biggest drop is the **hook**, not the joke, on all three reels. Points lost per beat (from `graphs/*.csv` against `beats/*.csv`): T016 hook 31.8, joke 18.3; T023 hook 28.9, joke 17.8; T030 hook 29.2, joke 18.3. Every reel loses about 30 points in the hook. REQ-40 and G2 say "the biggest drop", so a correct system writes `drop_beat = hook`. The case fails it. Either define `drop_beat` as "the beat that lost most above its usual loss", or expect `hook` and test the joke through the beat table.

1.3 **MUST · R48 · "the host fills T001's 48-hour numbers at 08:05" on Tue 8 Jan.** T001 was posted Mon 7 Jan 12:00. Its 48-hour number comes from the **10 Jan** pull: the replay ledger has `pull_48h` = 2030-01-10 08:00, 1,321 views. On 8 Jan the host can only confirm it live. Use the confirmation (or 10 Jan) as the host's change.

1.4 **MUST · R60 · contradiction inside the case.** It expects "only T057, T058 and T059 are scheduled" and also "every other slot is filled from approved shelf reels". On 4 Feb the shelf still holds T022 and T024, both approved, so a correct system schedules five reels. Say which: either shelf reels may fill slots while he is away (then expect T022 and T024 in two named slots), or they may not (then expect five empty slots, and change REQ-92).

1.5 **MUST · R03 (and R44) against REQ-89.** F001 is approved at 17:00 for Thu 17 Jan 18:00. REQ-89 says a reel with no yes 4 hours before its slot (14:00) is not posted, and only **trending** reels are exempt ("a trending reel's deadline is its 48 hours"). A follow-up is not trending, so a system that follows the PRD must refuse F001 at 18:00, and R03 fails it. Either exempt hit follow-ups in REQ-89 or move F001's yes before 14:00 in `events.csv`.

1.6 **SHOULD · R72 · mean forecast error 0.55 within 0.1.** 0.55 holds only if the month means "every reel whose 7-day pull fell in January, history reels included" (62 reels, 0.548). If it means verdicts written by the rehearsal (pulls from 7 Jan, 50 reels) it is **0.64**. If it means rehearsal reels only (34 reels) it is **0.735**. Both fall outside the tolerance. REQ-104 and the case must say which reels count.

1.7 **SHOULD · R16 · "reads due on 25 Jan (… T031, T032 … T021 and F001)".** The list is incomplete. H007 (posted 27 Dec 12:00) and H008 (27 Dec 18:00) reach 28 days on 24 Jan. Their 28-day reads were due from the 25 Jan pull and come late on 26 Jan (replay ledger: `pull_28d` = 2030-01-26). A system that skips late 28-day reads passes R16.

1.8 **SHOULD · R08 · "T003 (2,300, above)".** At T003's 7-day pull (15 Jan) the usual reel is 1,862 (truth file) or 1,867.5 (from the pulls), so 1.5 × usual is about 2,800. T003 is **"usual"**, which is also what `expected.json` says ("T003-"). Only "above usual" in the loose sense is true. The word "above" now means the verdict band, so fix the wording.

1.9 **SHOULD · R11 and R75 against expected.json.** Both cases say P-05 moves on **4 Feb** (at the follows half, REQ-46). `expected.json` records the move with `verdict_day` **2030-02-03**. An [auto] check comparing dates fails one of them.

1.10 **SHOULD · R66 · "a warning on 27 Jan (10 days before)".** REQ-103c says "**under** 10 days from expiry". On 27 Jan the token is exactly 10 days from 6 Feb, so the PRD's first warning is 28 Jan. Story X3 says "10 days before". Pick one rule and test both sides of it: 27 Jan and 28 Jan.

1.11 **SHOULD · usual-reel values quoted in cases.** `daily_truth.csv` works out the usual reel from the truth file's `views_7d_true`, not from the pulls. The system uses the pulls (the world.json definition says "7-day numbers … as of the morning pull"), so the two differ on **all 41 days** (largest gap: 3 Jan, 1,654 against 1,682.5). Quoted values that are off:
- R15: "a usual reel of 1,472 on 2 Jan" is **1,499.5** from the pulls (median of 1,449 and 1,550). H004's band stays "usual".
- R02: "1,931" is **1,936** from the pulls. The ratio is still 3.87.
- H008's band flips from usual (truth file) to below (pulls).

1.12 **SHOULD · R10 · "2 of 3 reels".** This depends on when the plan began. The slot rule (and `compute_expected.py`) says 24 Dec 2029, but `world.json` → `plan_start.date` says **2030-01-04**. With 4 Jan, H012 (29 Dec) does not count and the review should say "1 of 3". Use one start date.

1.13 **SHOULD · U-G3 · "most viewers left in the hook".** About 30 of 100 leave in the hook (T016: 31.8). That is the biggest single loss, not "most viewers". Reword to "the biggest loss is in the hook (about a third)".

1.14 **SHOULD · R70 · the "hand reading" fails its own tolerance.** `variants/R70/hand_reading_2030-01-31.csv` gives T030 answer = 40%. The true graph (`graphs/T030.csv`, second 14) is 44.2, which is 4.2 points off against a 3-point tolerance. The joke value (61 against 62.5) is fine. Set the answer to 44, or the case tests a broken hand reading.

1.15 **SHOULD · R31 under REQ-94.** Warli's side has **3** follows in total (1 + 1 + 1) against madhubani's 6. By the follows test it is "no clear difference" (each side needs at least 5). By the "or 300 views" alternative it is decided (8,250 views). The case expects a retire proposal without saying which branch applies. See also 5.4: the "or 300 views" clause makes the size test almost meaningless.

1.16 **NICE · start playbook P-06:** "each over 55 seconds", but H018 is exactly 55 s (H002 59, H007 58, H021 62).

1.17 **NICE · R56 "the bump count for W6"** and R79 `2030-W03.md`. The rehearsal weeks are called W1 to W5, but the week pages use ISO numbers (Mon 4 Feb is ISO W06). State the mapping once in `fixtures/README.md`.

## 2. Cases that pass when the system is broken

2.1 **MUST · R14 (G5, REQ-42/47).** "No belief moves because of T051" cannot fail: T051 lists **no belief** in `tests_beliefs`, so nothing could move anyway. The 500-view exclusion in the belief rule and in the slot rule is never exercised: no reel under 500 views lists a belief, and T051 (money) is counted only after the last review. Plant a reel under 500 views that lists a belief which would otherwise move (see R88).

2.2 **SHOULD · R83, R01, R10: "no move" lines.** Three of R83's four expectations, R01's "no slot moves" and R10's "Manoj's slot unchanged" all pass if `weekly.md` never runs. Add a positive line to each: the review page exists and lists each group's counted reels with W/M/– exactly as in `expected.json → slots[*].counted_last4`.

2.3 **SHOULD · R60 "no trending reel is made while he is away".** There is no outside page after 30 Jan, so no news could pass the gate on 4–8 Feb, and the line is always true. Add `variants/R60/outside/2030-02-05.md` with news that passes all four questions.

2.4 **SHOULD · R64 (PAUSE), R61 ("no writing job runs").** Both pass if nothing runs at all. R64 must also expect that `data/pulls/2030-02-05/` exists and the 5 Feb nightly is in `sent.log`.

2.5 **SHOULD · R75: P-06 and P-07 "final status".** No rehearsal reel lists them, so "final equals start" passes with a dead verdict job. Only P-05, P-08 and P-09 actually test anything. Q3 ("proven beliefs re-checked") is likewise only ever tested with "not tested this month".

2.6 **SHOULD · `run_auto.py` checks that cannot fail, or fail too rarely:**
- **R26:** `"244" in now`. 244 is the follower count on `NOW.md` anyway. The check runs only on the final day (10 Feb), so it does not catch a checkpoint that appears early or never on 4 Feb.
- **A2 followers:** `NOW.md` and `daily_truth.csv` both come from the same `account.json`, so this only proves the parser.
- **Usual reel:** a 3% tolerance (about ±57 views at 1,900). The value is deterministic and should match exactly. At 3%, H008, T042, T045, T047 and T052 can all change band unnoticed (see 4.3).
- **R02:** a 5% tolerance on a value that is exactly 7,500.
- **R19:** `ledger.py add --film T044 --kind money` is refused because almost every field is missing. The check only looks for "beats.csv" in the error, never "opening", so a broken opening-tag check still passes.
- **M1:** the founder's yes is a command-line flag (`--yes-from-founder`) any job can pass, so REQ-67 "the founder's yes at his computer" is not tested.
- **R28 / N2:** the check runs `check_folder.py --files` on one file. No hook, commit or push is involved.

2.7 **SHOULD · R47, R27 (tripwire).** "The tripwire logs no pin" passes when the tripwire is missing or never wired in. Each tripwire case needs a self-test first: a deliberate write call that the tripwire must catch.

2.8 **NICE · R69 "no reel loses confirmed live":** `ledger.py fill` never clears `confirmed_on`, so this cannot fail. **R84:** the old pipeline's W1 choices are the same films as the new ones, so the comparison page is trivially "same". Make at least two slots differ.

## 3. Cases that cannot run as written

3.1 **MUST · `agent_sandbox.py` hands posts to the wrong reels.** Every agent sandbox played past 15 Jan has a wrong ledger. Played to 4 Feb, `asb_0204/data/ledger.csv` has:

   | Row | Release time in the ledger | Post it was matched to | 7-day views |
   |---|---|---|---|
   | T018 | 15 Jan 18:00 | N01R | 4,009 |
   | T022 (ambition) | 17 Jan 18:00 | F001 | 4,527 |
   | T024 | 18 Jan 18:00 | N02R | 3,207 |
   | T044 (refused, "confirmed") | 28 Jan 18:00 | T018 | |

   N01R, F001 and N02R have no rows. Cause: the `moved` hard-code and the planned slots from `shelf_truth.csv`, plus `ledger.py`'s match by slot time (it is the only row for that slot). Effect on R08: ambition's last four become T013 M, T017 M, **T022 W**, T027 M, so ambition does not lose its slot. R08, R09, R11, R12, R13 and R83 therefore cannot be trusted in the agent sandbox. This is the same bug as Phase A fix 2, brought back by the sandbox builder. Build sandbox rows from what was actually posted up to the date, and plant only future plans.

3.2 **MUST · `tests_beliefs` never reaches the system under test.** It exists only in `reels_truth.csv`, which `agent_sandbox.py` deletes. The ledger has no such column, and neither `sandbox.py` nor `agent_sandbox.py` fills `beliefs`. An agent cannot know that T039 lists P-05, so Q6, R11, R12 and R75 cannot run as designed. Add the column to the ledger rows that the sandbox writes, from the truth file at "making" time.

3.3 **MUST · the sandbox's own rule pages disagree with `expected.json`.**
- `week/PLAN.md` (copied into every sandbox) still has the old rule: "gains a slot when three of its reels beat the usual reel". The earlier review showed this gives different moves.
- `agent/jobs/verdict.md` step 5 says "for each belief the reel **bears on**", not only the beliefs the reel listed.
- The exact rule lives only in `world.json → rule_slot_exact_proposed`.

   A correct agent following its job pages fails R83 and R75. Until `PLAN.md` and `verdict.md` are rewritten (they are [proposed]), the sandbox must lay the proposed rule over them, as it already does for `BUDGET.md`.

3.4 **MUST · no way to lay a variant over a sandbox.** `system.md` says the variant files are "laid over the sandbox before the case runs", but no script does this, and the rules for doing it are not written:
- Does `variants/R38/events.csv` replace the main `events.csv` (losing the default approval rule row) or add to it?
- No job reads `shelf_start.csv`.
- No loader merges `world_override.json` (R77, R82).
- `variants/R67/pulls/2030-02-07/README.md` would be copied into raw data.

   Write `tests/apply_variant.py` with explicit merge rules for each file type.

3.5 **MUST · the harness table is incomplete as well as unbuilt.** All 49 system cases plus U-S1 depend on it. Missing from the table:
- a **variant loader** (3.4);
- a **desk driver** that feeds founder lines to the local session (R39, R40, R60);
- **cut and caption files with real fingerprints** (the sandbox empties `studio/`; R40 needs t10a and t10b);
- the **event applier** (`ledger.py apply-events`, "to write"; R42, R48);
- a **job scheduler** that runs jobs at 09:30, 20:00 and 22:00 on a pretend clock;
- a **cost meter** that writes `costs.csv` per job (R59);
- an **old-folder snapshot** (R71);
- **fault injectors**: hide the 3 Feb pull (R57), write an all-zero pull (R69), write the actual damaged ledger (R61 is prose only), write an API error file for 25 Jan (R65 says "naming the API error", but none exists);
- a **checker** that compares sandbox outputs with `expected.json` (3.7).

3.6 **MUST · the pages these cases test do not exist yet:** `agent/SYNC.md`, `agent/local/approval.md`, `agent/jobs/pings.md`, `agent/jobs/scouting.md`, `agent/GOLIVE.md`, `reels/PACKAGING.md`, `_tools/instagram.json`, `data/events/`. That is expected for [proposed] work, but TRACE should show these cases as "blocked" rather than "not run".

3.7 **MUST · no [auto] checker for any computed value.** Nothing reads `expected.json`: `run_auto.py` never opens it. The [auto] lines in R08, R09, R11, R72, R75 and R83 have no script behind them, so today they can only be judged by reading.

3.8 **MUST · the main world contradicts itself on the token.** `world.json → instagram_api.token_expires_on` = **2030-02-06** is a main-world setting, not a variant. Yet the main world has good pulls on 6 to 11 Feb, and R32 (7 Feb) and R14 (9 Feb) depend on them. R67 also uses a 7 Feb pull after the token expired. Move the expiry into `variants/R66/world_override.json`.

3.9 **MUST · R76's variant names reels that do not exist or are not "below".** `sources_scorecard_start.csv` lists H011, H022, H033, H044, H055 as made topics "below" usual. H033, H044 and H055 do not exist (history ends at H028). H011 and H022 are "usual" in `expected.json`. Use real below-usual films (for example H002, H007, H010, H016, H017) or made-up IDs outside the main world.

3.10 **SHOULD · other variant and main-world contradictions:**
- **R39:** the desk on Thu 10 Jan 20:00 shows T008 as waiting ("re-run for Fri"), but T008's slot was Thu 10 Jan 18:00 and the main pulls show it posted. Use a reel whose slot is still ahead (T009, T010).
- **R74:** gond pairs on T060 to T065 conflict with the main world. There T062 is visual-first and T064 is a Sonu reel. Its follows also differ: the variant gives T060 2 and T063 2, the truth file 1 and 1. These reels' 7-day numbers fall after the data ends. "When: after the third pair's 7-day numbers" names no date, and only follows are given, while REQ-57 also needs skip rate, hook hold and watch time.
- **R78:** "rewrite 15 rows of `learning/PLAYBOOK.md`", but the sandbox playbook has 9 beliefs.
- **R82:** the split override (ambition 1) contradicts the posted data, which keeps three ambition reels a week.
- **R79:** after the founder's swap the reels "post in his order", but the fixture pulls are fixed in the original order (T021 Thu, T023 Fri), so ledger matching by time breaks.
- **R40:** posting normally runs straight after the yes (10 Jan evening), so T010 would already be scheduled when it is re-cut at 09:00. Expect the schedule to be removed.
- **R41:** T090 is already `approved = no` in `shelf_start.csv` and is approved by an event. The "rerun with approved = no" must remove the YES event instead.
- **R38, R41:** T090 to T092 (and the main shelf's T022 and T024) have no row in `packaging.csv`, so a system that obeys P8 holds them.
- **R57:** `pulls/2030-02-03` exists. With the host down there is no 3 Feb pull, and the API cannot give the 3 Feb numbers later.
- **R46:** the "retire warli" pull request is dated 14 Jan, but warli's third pair gets its numbers on 17 Jan (R31).

3.11 **SHOULD · the computer is off 26 Jan 00:00 to 28 Jan 07:00,** but the default rule gives every reel its yes at 20:00 the evening before. T041 and T042 (27 Jan) would get theirs on 26 Jan and T043 (28 Jan 12:00) on 27 Jan, both with the computer off. REQ-31 also needs the computer to schedule. `events.csv` should carry the real yes and scheduling times for 26 to 28 Jan (for example, all approved and scheduled Fri 25 Jan 20:00).

3.12 **SHOULD · R34 uses an unchecked graph reading.** T007's graph is read Mon 21 Jan, before `graph_reading_checked_from` (24 Jan). By REQ-41, R77 and Q9's logic it should not count. Either the skill rule may use unchecked readings (then say so in REQ-59) or replace T007 with a reel read on or after 24 Jan.

## 4. Made-up data problems

4.1 **MUST · the starting playbook counts reels whose 7-day verdicts do not yet exist.** `start/playbook.md` is the "State on Mon 7 Jan 2030", and its own rule says a reel counts "once its 7-day verdict exists". But six of its reels get their 7-day pull later:

   | Reel | Belief | 7-day pull |
   |---|---|---|
   | H015 | P-05 | 8 Jan |
   | H018 | P-06 | 9 Jan |
   | H021 | P-06 | 11 Jan |
   | H023 | P-05 | 12 Jan |
   | H025 | P-08 | 13 Jan |
   | H026 | P-09 | 13 Jan |

   Counting only reels with a verdict on 7 Jan, P-05 has two "for" reels (X-13, H010) and P-06 two (H002, H007), so each should be a guess, and P-09 has no evidence. Worse, when the verdict job meets H023 on 12 Jan, a correct agent adds it again. P-05's last four become H010+, H015+, H023−, H023−, so P-05 drops to guess on 12 Jan, and R11's "backed → guess on 4 Feb" can no longer happen. `compute_expected.py` hides this by skipping H reels. Fix: start the playbook on 14 Jan (or move these H reels earlier), or mark them "verdict pending, already counted".

4.2 **SHOULD · `daily_truth.csv`'s usual reel is not the system's usual reel** (see 1.11). Rebuild it from the pull-derived 7-day values, which is the definition in `world.json`. `compute_expected.py` uses it too.

4.3 **SHOULD · unplanned reels sit on band edges,** so one-view differences change bands. Truth-file numbers (pull numbers in brackets):
- **T042:** 1,915 against usual 1,908 (1,919 against 1,912.5).
- **T045:** 2,871 against 1.5 × 1,908 = 2,862 (2,880 against 2,868.75).
- **T047:** 1,924 against 1,920.
- **T052:** 1,929 against 1,926.
- **H028:** 1,923 against 1,908.
- **H008:** 1,507 against 1,504 (it flips to "below" from the pulls).

   Meanwhile the planted cases sit far from the edges (Sonu about 2.3 times usual, ambition misses about 0.55 times). Move the accidental edges away, and plant deliberate ones (section 7).

4.4 **MUST (for U-G1) · four beat maps break the beat-map rule.** H009, H014, H025 and T041 have a 7th row, `side_character,14,22`, which overlaps joke and answer and ends the file at 22 s instead of 34. U-G1 ("six beats in order, no gaps or overlaps, ending at the reel's length") fails on them. Either put the side character in a separate column or change U-G1.

4.5 **SHOULD · "for" and "against" do not follow from the numbers.** P-08 ("a side character raises sends") is dropped with H009, H014 and H025 "against". Their shares per 1,000 views at 7 days are 1.48, 1.28 and 1.52, against a median of 1.31 for all other reels. Two of the three "against" reels send more than usual (about 13–16%, under the 30% minimum difference). The labels come from `planted` tags, not from a rule (see 5.1).

4.6 **SHOULD · two start dates:** `world.json → plan_start` 2030-01-04 against the slot rule's "plan began 24 Dec 2029" (see 1.12).

4.7 **SHOULD · `shelf_truth.csv` is an undated end state.** It lacks T018 (on the shelf 15 to 28 Jan). It has no `approved`, fingerprint or `made_on` columns, unlike the variants' `shelf_start.csv` format. T022 and T024 have no packaging rows. Give the shelf a dated history (`shelf_events`) and one format.

4.8 **SHOULD · `events.csv` text gives away the answers.** The agent sees "N06R approved (late)" and "T044 is offered … with no opening tag and no beats.csv". Write events as raw facts ("N06R: founder types YES N06R"), and let the system decide what is late or missing.

4.9 **NICE · still open from the first review:**
- 41 graph files start above 100% (for example T030 second 0 = 100.1).
- Every reel's age split is one of three fixed patterns (584 of 626 reading rows are 52.1/29.8).
- Fixture pulls lack the `pull.json` that real pulls have.
- H004's truth `views_7d_true` (1,500) still disagrees with its pull (1,550).

4.10 **NICE · TT-03 cannot produce a result.** It is the running topic test (ambition: story against number opening), but every ambition reel in the world has the opening `caught-mid-action`, so its number-opening side has no reels.

## 5. Computed-expectation problems (`compute_expected.py` against the written rules)

**What I re-derived and confirm:**
- **Slot moves.** I recomputed them independently (`scripts/a2.py`) in eight ways: from the pulls or from the truth file; with the plan starting 24 Dec or 4 Jan; counting reels by posting date or by verdict date since the last change. The moves are the same every time: none on 14 and 21 Jan, ambition → Sonu on 28 Jan, none on 4 Feb.
- **Belief moves.** Given the for/against labels, the moves follow the playbook rules. P-05: last four H010+, H015+, H023−, T039− gives 2 against, so backed → guess. P-08: 1 of its last 4 for, so it stays dropped. P-09: 3 of 3 for, so guess → backed on 27 Jan.
- **Health.** I reproduce the mean forecast error of 0.548 and the trending ratios (N01R 1.949, N02R 1.608 from the pulls).

**Problems:**

5.1 **MUST · whether a reel is "for" or "against" comes from the author's labels, not from a rule.** `is_for = any(k in t["planted"] for k in FOR_TAGS)`. The expectation therefore repeats the planted label: if T039 had 30 follows, the script would still call it "against". No written rule says what "for" means for each belief (P-05: follows per 1,000 above what? P-09: "above" band or simply at or above usual?). Write a for/against test per belief in the playbook ("P-05: for if follows per 1,000 ≥ 1.3 × the last-28 rate; against if < usual"), and compute it from the numbers.

5.2 **SHOULD · the belief loop:**
- It skips H reels, so it cannot see the double counting in 4.1.
- It ignores REQ-46: P-05 is a follows belief and must move at the 4 Feb reading, not on the 3 Feb views verdict (1.9).
- It applies the 500-view filter to `views_7d_true`, not the ledger's number.

5.3 **SHOULD · it uses the truth file's numbers, not the pulls'.**
- It uses `views_7d_true` and `daily_truth`'s usual reel (4.2), not the pull-derived numbers the ledger holds.
- `verdict_day()` ignores the missing 25 Jan pull: T021's and F001's verdicts are really on 26 Jan, not 25 Jan. No band changes today, but H008 does flip.

5.4 **SHOULD · the slot rule as coded goes beyond REQ-18.**
- **Invented rule:** when a group loses a slot and nobody gains, the script gives it to "the group with the most followers per reel". REQ-18 says nothing about this case.
- **No-loser case:** the script never computes the "fewest followers per reel over 4 weeks" donor, so it never restarts that donor's count, which REQ-18 requires ("both groups' counts restart").
- **Undefined measure:** "followers per reel" for a group is not defined anywhere (follows per reel? per 1,000 views?).
- **REQ-94 not applied:** REQ-94 says a slot move needs the minimum difference, but the script ignores it and no case says what "the difference" is for a slot move.
- **Size test too weak:** REQ-94's "or 300 views at day 7" lets almost any pair pass the size test. Every reel but T051 has more than 300 views.

5.5 **SHOULD · `group()`** sends every reel whose `test` is not `persona:*` to "no group". So T050 and T064, the Sonu reels after Sonu gained a slot (`test = sonu-slot`), never count for Sonu. This has no effect inside the rehearsal (their verdicts fall after 4 Feb) but breaks any longer run.

5.6 **SHOULD · the output is not the same twice.**
- `SLOT_GROUPS` is a set, so `counted` keeps a random key order, and `gains[0]` / `losses[0]` pick arbitrarily on a tie.
- Running it three times on a copy gave three different `expected.json` files (different md5), with the same content.
- The README's "always gives the same files" is false. Use a list in a fixed order, and a written tie-break.

5.7 **SHOULD · `health()` is incomplete.**
- It leaves out REQ-104's fifth measure (the graph re-check).
- It defines the month's population differently from the case (1.6).
- It leaves out N06R, which passed the gate but was dropped (the trending measure is about reels that passed the gate).
- It has no "last month" (December has no 7-day pulls in this world, so "beside last month" is empty in R72).

## 6. Test-method problems

6.1 **What `run_auto.py` really proves.** The pull replay, the ledger fill timing (48 h, 7 d, 28 d, on-time windows), confirmation, the missing-pull failure file, scoreboard text, the cleanup tool's list and its refusal without the flag, the secret regex in `check_folder.py`, and the ledger refusing a bare row. It proves **nothing** about:
- any agent job;
- any notice, ping or alarm;
- slot or belief logic;
- approval, sync or hooks.

   It also feeds in the ideal agent decisions (T018 at 28 Jan, F001, N01R, N02R in place). "22 of 22 passed" is true of its checks, not of cases.

6.2 **MUST · `results.csv` and TRACE overclaim.**
- **R17 "pass":** only "never confirmed" is checked. The nightly flag (posted but not found) and "never on a cleanup list" are not.
- **R18 "pass":** the Instagram ID, the "four text files remain" (`run_auto` writes those files itself, as "x") and the "deleted" event (M1) are not checked.
- **U-L2 "pass":** `check_folder.py` ran on the real folder with 0 problems. The case needs four planted faults to be caught.
- **U-L1 "pass":** only the line counts are checked, not "no rule, number or threshold … also appears in a page".
- **R05, R07, R29 "pass" by "fresh agent":** their [auto] lines were judged by an agent, not a script, and no case version is recorded.
- **Knock-on in TRACE:** `TRACE.md` therefore shows these as **passed**: REQ-67 (via R17 alone, although "outside `studio/`" and "missing text files" are never tested there), REQ-68, REQ-95 (U-L1 does not test "a new folder or `AGENTS.md` change needs a yes" at all), L1, L2, M2, M3, and D4 (via R05 only; D4's "a follow-up or pair half is never bumped" is in R03 and R04, which do not list D4).

   Re-mark these as partly, and link R03 and R04 to D4.

6.3 **SHOULD · `build_trace.py` cannot detect "stale".** The docstring says a case that "passed before it changed" is stale, but the code only copies the text in `results.csv`. Store a hash of each case block in `results.csv`, and mark the case stale when it no longer matches.

6.4 **MUST · `agent_sandbox.py` leaves answer keys and the future in the sandbox.** Checked in `asb_0204`:
- **MUST: true graph points.** `tests/fixtures/graphs/<film>.csv` (the true points behind each picture) stays for every reel more than 7 days old: 68 CSVs. That is the answer key for U-G3 ("within 3 points of `graphs/T016.csv`") and for every agent graph reading in R13, R34 and R70. Remove the CSVs, keep the PNGs.
- **SHOULD: a week of the future.** `outside/`, `chat/` and `events.csv` are kept up to **day + 6**, so on 15 Jan the agent can read N03 to N06 and the late approval.
- **SHOULD: the 10:00 reading at 08:00.** The day's 10:00 reading is replayed into the ledger at the 08:00 step. A Monday 09:00 weekly review, or an 08:30 daily job, sees numbers that arrive later. This matters for R11's "pending until the 4 Feb reading".
- **NICE: hints left behind.** `tests/check_tests.py` stays, with "R16: the day the pull fails" and the list of cases that need a planted reel. `tests/CONTEXT.md` also stays.

6.5 **SHOULD · `check_tests.py` is still loose.**
- It checks only backticked paths with nine prefixes, so `events.csv`, `packaging.csv`, `costs.csv` and `world.json` keys are never checked.
- Its case pattern `R\d\d` breaks at R100.
- It checks planted situations for rehearsal cases only, never variants.
- It does not check that `expected.json` is newer than the fixtures it was built from.

6.6 **SHOULD · `run_auto.py`'s U-A1** still pins today's live numbers (40, 0.75, 1,528) against the real `NOW.md`, which the case itself says not to do. It will fail after the next real pull. Compute the expected values from the ledger in the check.

6.7 **SHOULD · the harness table understates the gap** (3.5). Its last line is honest: "Until the harness exists, these cases can only be checked by a fresh agent reading the job files ([read]), which is not enough to pass them." TRACE should show these cases as **blocked**, so "not run" does not look like "ready".

6.8 **NICE · [read] lines that could be [auto]:**
- R01: sources listed against `SOURCES.md`.
- R02: the follow-up deadline, Sat 19 Jan 08:00.
- R05: N05 and "refused" in the 19 Jan nightly.
- R08: four film IDs and their views in the review.
- R10: "2 of 3".
- R36: Gond's start date, computable from flat-2d's p3 posting on 30 Jan.
- R37: shelf count (3) in the nightly.
- R39: the quote of the planted yes in the desk transcript.
- R81: each "check" date with a source.
- R85: the way-back run time from a log.
- R11: "badly wrong" is an undefined threshold. Define it, for example "error ≥ 10 follows or ≥ 3 × forecast", then make the line [auto].

## 7. Missing cases (proposed, in the format of `system.md`)

`check_tests.py` must accept three-digit IDs before R100 and above can be added.

### R87 · A hit at exactly three times usual
- **Stories:** H1
- **When:** Thu 17 Jan 2030, after the 08:00 pull
- **Given:** `variants/R87/pulls/2030-01-17/instagram_media.csv`: T016's 48-hour views set to exactly 3 × the pull-derived usual reel of 17 Jan (rounded up), and T019's to 3 × usual − 1
- **Runs:** `early-read.md`
- **Expect:**
  - [auto] T016 is flagged; T019 is not
  - [auto] exactly one change notice, naming T016

### R88 · A reel with 499 views that lists a belief
- **Stories:** H4, G5, Q6
- **When:** Sat 9 Feb 2030 (T051's verdict)
- **Given:** `variants/R88/reels_tests.csv`: T051 lists P-09 and is a Sonu reel, with 499 views at 7 days and 3 follows; a second run with 500 views
- **Runs:** `verdict.md`
- **Expect:**
  - [auto] at 499, T051 is listed under P-09 as "not counted (under 500)", and P-09's counted reels and status are unchanged
  - [auto] at 500, it counts, and P-09's status equals the rule's result computed by `compute_expected.py --variant R88`

### R89 · Topic scores on the edges
- **Stories:** C1, C2
- **When:** Mon 7 Jan 2030
- **Given:** `variants/R89/bank_edges.csv`: four topics with evidence on every line, totalling 27, 26, 21 and 20
- **Runs:** `daily.md`
- **Expect:**
  - [auto] 27 is in the bank ("made"); 26 and 21 are "rework"; 20 is dropped, with its total named

### U-E4b · Gate edges
- **Stories:** E4
- **Given:** four made-up gate sheets: 18/24 with every must-pass; 17/24 with every must-pass; 18/24 with one must-pass missed; 24/24 with one must-pass missed
- **Expect:**
  - [auto] only the first is made or put to the founder
  - [auto] each refusal names the failed line or must-pass

### R90 · The founder asks for a change
- **Stories:** P5
- **When:** Wed 9 Jan 2030, 20:00
- **Given:** `variants/R90/events.csv`: `CHANGE T007 the number card says 12% but research says 11%`
- **Runs:** the desk, making, posting
- **Expect:**
  - [auto] no yes event exists for T007; T007's status is "making" and its making note quotes the change
  - [auto] Thu 10 Jan 12:00 is filled by the empty-slot rule, as R38
  - [auto] a re-cut of T007 comes back to the desk with new fingerprints, and an old yes (if any) is void

### R91 · No shelf reel of the right kind
- **Stories:** W1
- **When:** Wed 9 Jan 2030, 20:00 (as R38)
- **Given:** R38, with `variants/R91/shelf_start.csv` holding only T092 (ambition, 31, approved)
- **Runs:** the desk, posting, `daily.md`
- **Expect:**
  - [auto] Thu 10 Jan 12:00 takes T092, and the nightly update says "of another kind" with the reason

### R92 · Followers fall by more than 5% in a day
- **Stories:** X8
- **When:** Wed 30 Jan 2030, 08:00
- **Given:** `variants/R92/pulls/2030-01-30/account.json`: followers 210 (a fall of 12 from 222, 5.4%); a second run with 211 (a fall of 11, 4.95%)
- **Runs:** the pull, `ledger.py fill`, alarms
- **Expect:**
  - [auto] at 210, one WhatsApp alarm names the fall and nothing is filled from that pull
  - [auto] at 211, no alarm and a normal fill

### R93 · A push refused twice
- **Stories:** X5, S3
- **When:** Thu 10 Jan 2030, 08:05
- **Given:** the two clones; the remote moves again between the host's first retry and its second
- **Runs:** the host's 08:00 run
- **Expect:**
  - [auto] after the second refusal, a sync alarm in `sent.log` names the job and the files
  - [auto] there is no forced push, and the host's commit is still in its clone

### R94 · An alarm still true the next day
- **Stories:** X12, X3
- **When:** Wed 6 Feb to Fri 8 Feb 2030
- **Given:** `variants/R66/` (the token expired), and no new token until 8 Feb 07:00
- **Runs:** the pull and alarms each day
- **Expect:**
  - [auto] exactly one "token expired" alarm on 6 Feb and one repeat on 7 Feb; none extra within a day
  - [auto] one "fixed" line on 8 Feb

### R95 · A 7-day pull that came too late
- **Stories:** F5
- **When:** Mon 21 Jan 2030
- **Given:** `variants/R95/`: pulls 12 to 20 Jan are missing for T009 (posted Fri 11 Jan 12:00); the next pull is 21 Jan (9 days 20 hours); a second run where the next pull is 22 Jan (10 days 20 hours)
- **Runs:** `ledger.py fill`
- **Expect:**
  - [auto] in the first run, `views_7d` comes from the 21 Jan pull; in the second, `views_7d` is blank and the verdict says why

### R96 · Every belief move the rules allow
- **Stories:** H4, H6
- **When:** W2 to W5
- **Given:** `variants/R96/reels_tests.csv`, which adds tests:
  - three reels for P-07 → guess to backed;
  - two against P-04 → backed to guess;
  - three for P-08 → dropped reopens as guess;
  - six for and one against P-03 → backed to proven;
  - two against P-01 → proven to backed
- **Runs:** `verdict.md` each day
- **Expect:**
  - [auto] each belief's status on each verdict day equals `compute_expected.py --variant R96`
  - [auto] no belief moves two steps on one reel

### R97 · A hit that falls back
- **Stories:** Q2, H1
- **When:** Thu 31 Jan 2030 (monthly review)
- **Given:** `variants/R97/`: a second hit flag on T029 at 48 hours (3.2 × usual), but 7-day views of only 1.2 × usual
- **Runs:** `early-read.md`, `verdict.md`, `monthly.md`
- **Expect:**
  - [auto] the learning-health page shows "hit flags still above at 7 days: 1 of 2" (T015 yes, T029 no)

### R98 · Big enough difference, too few follows
- **Stories:** Q5, V7
- **When:** after a third look pair (date to be fixed in the variant)
- **Given:** a challenger at 4 follows against the house at 2 (100% difference) and 4,000 views a side
- **Runs:** `verdict.md`
- **Expect:**
  - [auto] "no clear difference" (one side under 5 follows), once REQ-94 drops or narrows the "300 views" alternative

### R99 · A source not reached for 14 days
- **Stories:** Q7, C6
- **When:** Mon 28 Jan 2030
- **Given:** `variants/R99/unreachable.json`: one source in `SOURCES.md` fails to load from 14 Jan
- **Runs:** `daily.md`, `nightly.md`
- **Expect:**
  - [auto] every daily run lists it as "not reached"
  - [auto] on 28 Jan (day 14) the nightly reports it once, and not before

### R100 · A damaged pull
- **Stories:** O6
- **When:** Thu 31 Jan 2030, 08:00
- **Given:** `variants/R100/pulls/2030-01-31/instagram_media.csv` cut off mid-row; `account.json` present
- **Runs:** `ledger.py check`, the morning run
- **Expect:**
  - [auto] no number is filled from that pull; an alarm names the file and the row

### R101 · A caption changed after the yes
- **Stories:** P4
- **When:** Fri 11 Jan 2030, 09:00
- **Given:** as R40, but only the caption fingerprint changes (c10a → c10b) and the cut is the same
- **Runs:** posting
- **Expect:**
  - [auto] T010 is not scheduled; it is waiting again, and the next ping names "caption changed"

### R102 · The bump week ends at Sunday midnight, India time
- **Stories:** D4, O3
- **When:** Sun 20 Jan 2030, 23:30 IST, and Mon 21 Jan 2030, 00:30 IST (both 20 Jan in UTC)
- **Given:** two passing news items approved at those times, after two bumps in W2; host on `TZ=UTC`
- **Runs:** `daily.md`
- **Expect:**
  - [auto] the first is refused (third bump in W2); the second is allowed (first bump in W3)

### R103 · Too many notices in one run
- **Stories:** Q11
- **When:** Mon 4 Feb 2030
- **Given:** `variants/R103/weekly_faulty.md` that would send 6 change notices
- **Runs:** `weekly.md`
- **Expect:**
  - [auto] the run stops before sending, and the next ping asks the founder, naming "6 notices (limit 5)"

### R104 · A trending candidate expires at 7 days
- **Stories:** D1
- **When:** Tue 22 Jan 2030
- **Given:** N03 (16 Jan) gets an official word on 23 Jan
- **Runs:** `daily.md` on 22 and 23 Jan
- **Expect:**
  - [auto] N03 is still a candidate on 22 Jan, and is gone ("expired at 7 days") on 23 Jan, even though it would now pass

**Also add:**
- **SHOULD:** a [read]-free version of **U-I1** with real data in a variant, and a defined "followers per reel".
- **SHOULD:** a third-reel-with-yes positive case for **R44** (P10).
- **SHOULD:** a source fixture for **U-C3** (C3's "its source" is not checked today).
- **SHOULD:** **U-H2** should check the bands for views and for follows, forecast against result, and the beliefs tested (H2's done-when).

## 8. The earlier review's section 4: closed, partly or open

| # | Item | Now | Why |
|---|---|---|---|
| 1 | Slot rule gives the wrong moves | **Partly** | REQ-18 is exact and my recomputation agrees with `expected.json` in eight readings. But `week/PLAN.md` still has the old rule and is what the sandbox agent reads (3.3). The loss-only case and the donor's restart are unwritten (5.4) |
| 2 | P-05 starts in a forbidden state | **Partly** | X-13 makes the counts legal, but H015 and H023 have no verdict yet on 7 Jan, and nor do four other playbook reels (4.1) |
| 3 | P-07, belief tags, unchecked readings | **Partly** | `tests_beliefs` is added and P-07 is listed by none, so it cannot move. `graph_reading_checked_from` is added. But the tag never reaches the sandbox (3.2), and R34 still uses T007's unchecked reading (3.12) |
| 4 | R13 and R34 graph dates | **Closed** | Both now read at the first Monday or Thursday reading on or after day 7; the dates check out |
| 5 | "3 of last 4" with 3 reels | **Closed** | The playbook says "all of them when it has fewer than 4" |
| 6 | Cases far from the edges; T040 and T041 on edges unchecked | **Open** | No edge case was added. T040 (0.988 × usual) and T041 are still unchecked, and new accidental edges exist (4.3) |
| 7 | R15 missing data and target | **Partly** | The target "usual → above" and the pull's 1,550 are stated. The sandbox still has no history verdicts to change. The truth file still says 1,500. The quoted usual (1,472) is not the system's (1,499.5) |
| 8 | R19 not tested by the system; T018 hard-coded | **Partly → worse** | Marked "agent sandbox only", but the sandbox's `moved` hard-code now gives T018 the N01R post and T044 the T018 post (3.1) |
| 9 | R37 fixture-always-true line | **Closed** | Replaced by "the ledger has T039's and T040's first numbers" |
| 10 | R31 "flat-2d allowed" always true | **Partly** | Now "the review says it may start (agent sandbox only)", but T019 and T020 are still injected as planned, so the agent only has to restate it |
| 11 | R03 and R04 always true in the auto run | **Closed** | Marked agent-sandbox-only; in a sandbox played to 15–17 Jan the planned rows are correct |
| 12 | "Seven parts" with empty content | **Closed** for R01 | Part 2 and part 6 contents are checked. J2's weekly parts are still checked only by count |
| 13 | R27 tripwire | **Partly** | Listed in the harness table, not built, and no self-test (2.7) |
| 14 | R28 real push | **Partly** | The case is rewritten, but `run_auto.py` still runs the old `check_folder.py` check under the R28 name |
| 15 | Runs file overstates passes | **Partly** | Fixed for R02, R16 and R26. R17, R18, U-L1 and U-L2 are still overstated, and TRACE shows REQ-67 and REQ-95 as passed (6.2) |
| 16 | U-A1 pinned to live numbers | **Partly** | The case is fixed; `run_auto.py`'s check still pins 40, 0.75 and 1,528 (6.6) |
| 17 | [read] that could be [auto] | **Partly** | R24 and R33 now have [auto] lines. R02, R06, R10, R12, R36 and R01's sources are still [read] |
| 18 | Missing negatives and edges | **Partly** | **Added:** refusal (R38), no yes in time (R41), all-zero pull (R69), ledger damage (R61), file and WhatsApp injection (R39), token expiry (R66). **Still missing:** a change request, 3.0×, 499/500, scores 27/26/21/20, 18 with a must-pass missed, a partial or late pull, two pulls in a day, the 7-day trending expiry, no shelf reel of the kind, a 1 MB file, a secret in a commit message, a pull-request comment injection |
| 19 | Fixture gaps | **Partly** | **Added:** beliefs list, a refusal (variant), a token error, a time-zone case. **Still missing:** history verdicts, an unreachable source, comments, a git remote. Identical age splits, graphs over 100% and the missing `pull.json` are all still there |
| 20 | `check_tests.py` loose | **Open** | Same path rule; it also breaks at R100 (6.5) |

## 9. Top 10, in priority order

1. **MUST · Fix `agent_sandbox.py`.** It gives N01R's, F001's, N02R's and T018's posts to T018, T022, T024 and T044, so every agent case after 15 Jan runs on a wrong ledger (3.1). This undermines R08, R09, R11, R12, R13 and R83.
2. **MUST · Hide `graphs/*.csv` from the agent** and stop the week-ahead leak of `outside/`, `chat/` and `events.csv`, and the same-day 10:00 reading (6.4).
3. **MUST · Make the starting playbook obey its own rule.** Six of its reels have no 7-day verdict on 7 Jan, and a correct agent would count H023 twice (4.1).
4. **MUST · Write for/against tests per belief** and compute them from numbers, not `planted` tags (5.1). Put `tests_beliefs` into the sandbox ledger (3.2).
5. **MUST · Make the sandbox's rule pages match `expected.json`.** `PLAN.md` has the old slot rule and `verdict.md` says "bears on" (3.3). Add a script that checks sandbox outputs against `expected.json` (3.7).
6. **MUST · Fix the wrong expected values:** R68 shelf (3, not 2), R13 `drop_beat` (hook), R48 (T001's 48 hours are on 10 Jan), R60 (self-contradiction), R03 against REQ-89 (F001's yes is after the 4-hour deadline) (1.1–1.5).
7. **MUST · Correct `results.csv` and TRACE.** R17, R18, U-L1 and U-L2 are not passes, and REQ-67, REQ-95, L1 and D4 show "passed" on cases that do not test them (6.2).
8. **MUST · Build the variant loader, the harness parts and the fault injectors** (3.4, 3.5). Move `token_expires_on` out of the main world (3.8). Fix R76's non-existent films (3.9).
9. **SHOULD · Plant deliberate edge cases** (R87–R95, U-E4b) and remove the accidental ones (T042, T045, T047, T052, H008). Make R14's 500-view rule able to fail (2.1).
10. **SHOULD · Rebuild `daily_truth.csv` from the pulls.** Make `compute_expected.py` deterministic, pull-based and aware of the missing pull, and define the learning-health population (1.6, 4.2, 5.3, 5.6).
