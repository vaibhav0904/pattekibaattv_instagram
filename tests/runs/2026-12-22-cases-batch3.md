# Run: cases batch 3

Last updated: 22 Dec 2026 · first version

**What ran:** 11 fresh agents (Sonnet), on fuller test worlds (agent sandbox v5). R31 and R32 were each run more than once (see "What changed before this batch" and "Fixed the same day").

## What changed before this batch

- **Fuller worlds (`tests/agent_sandbox.py`):** each world now also holds what a working system would have written by its moment:
  - every past week page, every past weekly review, and the 28 Jan slot-move notice in `reports/CHANGES.md`;
  - the graph columns (`hold_*`, `drop_beat`, `drop_second`) for every reel whose graph was read before the moment (62 reels at 4 Feb);
  - the 28-day checks (H004's doubling and its notice);
  - `topics/BANK.md` written as the made-up world's own bank.
- **All 34 variant worlds** build with 0 problems at their cases' moments.
- **Founder's 22 Dec rulings:** 2 of 3 pairs; down payment is debt (TB-14 dropped); no spend without his yes; computer jobs 10:30 to 18:00; no browser on the host (insights read on his computer).

## Results

| Case | Result | Why |
|---|---|---|
| R09 | pass | P-09 backed at T026's verdict; Sonu gains a slot; the reels written under their groups |
| R10 | pass | "2 of 3 reels, so no judgement"; no slot change |
| R13 | partly | the weekly guess about wordplay jokes and the beat table are right; the graph job was not run by an agent |
| R16 | pass | late reads and verdicts marked late, with nightly rows |
| R21 | pass | 1 to 4 and 6 rejected with the rule named; 5 scored with evidence |
| R26 | pass | checkpoint notice and a line in `decisions/LOG.md` |
| R31 | partly | warli not made house; no outcome proposed for warli |
| R32 | pass | flat-2d proposed as house, waiting for his yes |
| R97 | pass | one lucky pair does not make a winner |

## Fixed the same day

- `learning/BUDGET.md`: the floor is on the number being judged (5 follows when follows are judged; 300 views when views are judged).
- `agent/jobs/verdict.md` step 8: a finished test is judged there and sends a notice. A winner gets a proposal. A finished look test always proposes the challenger's outcome (house, rotation or retired).
- `agent/jobs/daily.md` step 4: dropping a topic sends a change notice (the 29 Jan agent dropped TB-12 silently).
- After the fixes: run_desk 26/26, run_auto 24/24, selftest 36/36, check_folder 0 problems, ledger 0 problems.

## Open

- R31 needs one more run on the fixed step 8; R13's graph job needs its own run at 24, 28 and 31 Jan.
- The agents cannot open pull requests in a sandbox (no git); a proposal is a waiting notice there. On the host it is a real pull request.
- An agent noticed that `agent/CONTEXT.md` says every verdict sends a change notice, while `verdict.md` sends one only for a belief move or a finished test. `verdict.md` is the intended rule; `agent/CONTEXT.md` should be brought in line.
- Several agents wrote the half-finished `verdict` value differently ("usual / pending", "usual / follows pending until …"). `data/COLUMNS.md` should give one form.
