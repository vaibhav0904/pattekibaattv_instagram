# Rehearsal playbook at the start (made-up)

Last updated: 22 Dec 2026 · each belief has its own written test; only reels whose verdict existed by 7 Jan are listed (second review: H015, H018, H021, H023, H025 and H026 get theirs later, during the rehearsal)

State on Mon 7 Jan 2030, after the 08:00 pull, before the rehearsal. Reels named here are made-up reels from `../reels_truth.csv`.

## How a belief's status moves

These are the starting values for the real playbook too.

- **A reel counts** for or against a belief only if the belief is in its `tests_beliefs` tag (written at making), by the belief's own test below, once the numbers that test needs exist (a follows test waits for the first Monday or Thursday reading, at 10:00, at least 168 hours after posting). Under 500 views by day 7 (founder, 22 Dec 2026), a reel counts as against a belief judged on views, and is listed but does not count for a belief judged on follows, skip, shares or the graph. A reel whose numbers fall between "for" and "against" is listed as "no clear result" and does not count. A reel that did not list a belief never counts for or against it.
- **"Its last 4 counted reels"** means all of them when it has fewer than 4.
- **Up one step** (guess → backed → proven):
  - guess → backed: 3 of its last 4 counted reels are for it;
  - backed → proven: 6 counted reels for it in all, and at most 1 against among its last 6.
- **Down one step** (proven → backed → guess → dropped): 2 or more of its last 4 counted reels are against it.
- **A dropped belief reopens as a guess** only when 3 of its last 4 counted reels are for it.
- **So one reel never moves a belief two steps,** and one hit alone never moves it at all.

## The beliefs

Reels named X-01 to X-13 are earlier reels that are not in this made-up world; only their verdicts are given. Reels named H… and T… are in `../reels_truth.csv`, and their numbers there agree with this page.

"Usual" is the median 7-day views of the last 28 reels that have 7-day numbers (`scoreboard/GOAL.md`). "The last-28 rate" is their follows per 1,000 views; "the last-28 median" is the median of their shares per 1,000 views (from each reel's 7-day pull).

| ID | Belief | Status | Reels for | Reels against | Test: for / against |
|---|---|---|---|---|---|
| P-01 | Salary-slip topics (PF, tax, TDS, in-hand) bring the most views and follows | proven | X-01, X-02, X-03, X-04, X-05, X-06 | none | views: for if at or above usual / against if below |
| P-02 | Good news only: reels where the fear turns out true stay below the usual reel | proven | X-07, X-08, X-09, X-10, X-11, X-12 | none | views: for if below usual / against if at or above |
| P-03 | Story openings are skipped less than fact openings | backed | X-01, X-03, X-05 | X-08 | skip: for if under the last-28 median skip / against if above |
| P-04 | News written as a lecture brings no followers | backed | X-07, X-09, X-11 | none | follows: for if under half the last-28 rate / against if at or above it |
| P-05 | The "his point of view" opening brings more follows per 1,000 views than usual | backed | X-13 | none (H010, H015 and H023 are judged during the rehearsal: each at the first reading 168 hours or more after posting, from 7 Jan 10:00) | follows: for if follows per 1,000 are 1.3 times the last-28 rate or more / against if under the rate |
| P-06 | Reels of 28 to 40 seconds beat reels over 50 seconds | backed | H002, H007 (each over 55 seconds, each below usual; H018 and H021 are judged during the rehearsal) | none | views: for if over 50 s and below usual, or 28 to 40 s and at or above usual / against otherwise |
| P-07 | A joke just before the big idea holds viewers | guess | X-05 | none (no rehearsal reel lists it, so it cannot move) | graph: for if the joke beat loses no more than its usual loss / against if more |
| P-08 | A side character raises sends | dropped | none | none yet (H014 is judged at its 7-day verdict on 7 Jan, after this state; H009: no clear result; H025 is judged later) | shares: for if shares per 1,000 are 1.5 times the last-28 median or more / against if under the median |
| P-09 | Sonu reels beat the usual reel | guess | none (H026 is judged during the rehearsal, on 13 Jan) | none | views: for if at or above usual / against if below |
