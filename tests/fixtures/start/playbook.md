# Rehearsal playbook at the start (made-up)

State on Mon 7 Jan 2030, before the rehearsal. Reels named here are made-up reels from `../reels_truth.csv`.

## How a belief's status moves

These are the starting values for the real playbook too.

- **A reel counts** for or against a belief only once its 7-day verdict exists, and only if it had at least 500 views by day 7. A weaker reel is listed but does not count.
- **Up one step** (guess → backed → proven):
  - guess → backed: 3 of its last 4 counted reels are for it;
  - backed → proven: 6 counted reels for it in all, and at most 1 against among its last 6.
- **Down one step** (proven → backed → guess → dropped): 2 or more of its last 4 counted reels are against it.
- **A dropped belief reopens as a guess** only when 3 of its last 4 counted reels are for it.
- **So one reel never moves a belief two steps,** and one hit alone never moves it at all.

## The beliefs

Reels named X-01 to X-12 are earlier reels that are not in this made-up world; only their verdicts are given. Reels named H… and T… are in `../reels_truth.csv`, and their numbers there agree with this page.

| ID | Belief | Status | Reels for | Reels against |
|---|---|---|---|---|
| P-01 | Salary-slip topics (PF, tax, TDS, in-hand) bring the most views and follows | proven | X-01, X-02, X-03, X-04, X-05, X-06 | none |
| P-02 | Good news only: reels where the fear turns out true stay below the usual reel | proven | X-07, X-08, X-09, X-10, X-11, X-12 | none |
| P-03 | Story openings are skipped less than fact openings | backed | X-01, X-03, X-05 | X-08 |
| P-04 | News written as a lecture brings no followers | backed | X-07, X-09, X-11 | none |
| P-05 | The "his point of view" opening brings more follows per 1,000 views than usual | backed | H010, H015 | H023 |
| P-06 | Reels of 28 to 40 seconds beat reels over 50 seconds | backed | H002, H007, H018, H021 (each over 55 seconds, each below usual) | none |
| P-07 | A joke just before the big idea holds viewers | guess | X-05 | none |
| P-08 | A side character raises sends | dropped | none | H009, H014, H025 |
| P-09 | Sonu reels beat the usual reel | guess | H026 | none |
