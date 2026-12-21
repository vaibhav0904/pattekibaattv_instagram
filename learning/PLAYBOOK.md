# The playbook: what we believe, and why

Last updated: 21 Dec 2026 · version 1: lessons L0 to L9 from the old `instagram/analytics/LEARNINGS.md` (16 Dec 2026), plus the findings of the 21 Dec 2026 analysis · owner: the agent (status rules: the founder)

The making job reads this page before every script, and each script lists the beliefs it used.

## How a belief's status moves

- **A reel counts** for or against a belief only once its 7-day verdict exists, and only if it had at least 500 views by day 7. A weaker reel is listed but does not count.
- **Up one step** (guess → backed → proven):
  - guess → backed: 3 of its last 4 counted reels are for it;
  - backed → proven: 6 counted reels for it in all, and at most 1 against among its last 6.
- **Down one step** (proven → backed → guess → dropped): 2 or more of its last 4 counted reels are against it.
- **A dropped belief reopens as a guess** only when 3 of its last 4 counted reels are for it.
- **So one reel never moves a belief two steps,** and one hit alone never moves it at all.
- **Outside findings start as a guess** and move only on our own reels (`topics/RULES.md`, inside and outside).
- Every status move sends a change notice.

**Version 1 statuses are carried over, not earned.** No reel has a verdict from this system yet. "Fairly sure" on the old page became **backed**; "a hint" became **guess**. From the first verdict on, statuses move only by the rules above. Numbers below are from the pull of 21 Dec 2026; the usual reel is 1,528 views at 7 days.

## The beliefs

| ID | Belief | Status | Reels for | Reels against | From |
|---|---|---|---|---|---|
| P-01 | **Salary-slip topics (PF, tax, TDS, in-hand) bring the most views and follows.** Seven salary reels, 13% of output, brought 33% of views | backed | S109, S122, S186, S182, S123 | S121, S133 | L0; 21 Dec analysis |
| P-02 | **Good news only:** a reel where the fear turns out true stays below the usual reel | backed | S129 (1,323), S133 (1,314), S135 (1,302 at day 6) | S131 (1,649 at day 7: near usual) | 21 Dec analysis |
| P-03 | **Overturn the fear with a big gap** (₹61,500 → about ₹10,000; ₹60,000 → ₹0) | backed | S109, S124, S122 | S121 (small gap, no choice), S125 | L3 |
| P-04 | **No debt topics:** money he owes is not sent and does not travel | backed | S135, S125, S129, S131 (all small; S135 asked viewers to post their loan) | none | L7; 21 Dec analysis |
| P-05 | **News written as a lecture brings no followers** | backed | S110 (294 views), S046, S045, S069, S010, S108, S117, S140: 0 follows each | none | 21 Dec analysis |
| P-06 | **The skip rate is the gate, but not enough alone.** Breakouts lose about 24% at the start; ordinary reels 30 to 35% | backed | S109 24.4%, S124 24.1%, S122 24.6% | 11 low-skip leaf-money reels stayed at 1,400 to 2,000 views | L1 |
| P-07 | **The winning hook: Kalu at the moment of a choice the viewer may soon make ("don't do it!"),** with a big fear number | guess | S109, S124, S122 | S117 (not a choice; won on news) | L2 |
| P-08 | **Viewers stay when the answer is held back** past 10 seconds while they work out their own case | guess | S122 (answer at 15 s, skip 24.6%) | S135 (answer at 4 s, skip 39.5%) | L9 |
| P-09 | **Saves come when his own case decides the answer** and the rule is one he will need again | guess | S122 (4.7 saves per 1,000 views) | S124 (one idea: 1.1) | L4, L8 |
| P-10 | **Shares come when sending makes the sender look smart and kind** | guess | S122, S109, S124 | the debt reels | L7 |
| P-11 | **A "send this to…" line does not create sends;** the topic does | backed | S129, S133 (0 to 1 sends) | none | L5 |
| P-12 | **Slot and length made no difference among the winners** (noon, 6 PM, about 10 AM; 34 to 38 seconds) | backed | S109, S124, S122 | none | L6 |
| P-13 | **Story openings are skipped less than fact openings** (the first flat 2D story reels: 73.2% not skipped) | guess | S014, S010, S058, S059 | S130 (39.7%), S191 (40.3%) | 21 Dec analysis |
| P-14 | **A story with a joke before the big idea wins followers** ("as if you're not fat if you don't step on the scale") | guess | S134 (9 follows, the most) | S130 (story and joke, 412 views) | 21 Dec analysis |
| P-15 | **"His ambition" reels bring followers when told as a story** | guess | S134 | S191 (444 views) | 21 Dec analysis |

## Dropped beliefs

None yet. A dropped belief stays here, with the reels that disproved it, so the same mistake is not relearned.

## How the agent uses this page

- **Forecasts** name the belief they lean on (`forecast_reason` in the ledger).
- **A verdict** lists the beliefs the reel counted for or against (`beliefs` in the ledger: `+P-01`, `-P-07`), and updates the two reel columns here.
- **A status moves** only by the rules at the top, with a change notice.
