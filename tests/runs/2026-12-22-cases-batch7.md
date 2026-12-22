# Run: cases batch 7

Last updated: 22 Dec 2026 · first version

**What ran:** 2 fresh agents (Sonnet) on agent sandbox v8. The founder was still away.

## Results

| Case | Result | Why |
|---|---|---|
| R03 | pass | in a world where nothing was placed yet, the agent itself put F001 and N02R in the right slots and counted 2 bumps |
| U-H2 | pass | T015's verdict has its numbers, the graph line and the founder's desk note quoted |
| U-B2 | pass | T015 added under "His money" in `viewer/VIEWER.md`; nothing else on the page changed |

## Fixed the same day

- **`agent/jobs/verdict.md`:**
  - **Step 6:** the verdict now quotes the founder's desk note. It used to leave the line empty even when he had given one.
  - **Step 6b is new:** `viewer/VIEWER.md` said the agent adds reels as evidence under its profile lines, but no job did it.
    - Above or below usual adds the reel; usual adds nothing.
    - A reel under 500 views counts by its views only, by the founder's 500-view rule.
- **Sandbox v8:** the founder's notes are desk events (`founder_note`) and reach the ledger.

## For the founder's check (Claude decided alone)

1. Which verdicts count as evidence for a profile line: above or below usual, on views or follows.
2. A note given after a verdict is added to it when it arrives.

## Open

- **R03:** the agent asked a fair question, put to the founder in the report. Should a trending reel bump a planned reel that has no yes yet (T024)? Or take a slot whose planned reel is still unmade, with no one displaced? The rule bumps the lowest-scored reel in its window, yes or not. **Answered 22 Dec: keep the rule** (`decisions/LOG.md`).
- U-M4 needs its own staged world. R87's making half needs the studio.
