---
name: ek-safar
description: Use this when a reel is one unbroken journey: the camera follows one object (a ₹ leaf) and falls from one painted world into the next, each world doing one job in the story.
---

# ek-safar

Last updated: 26 Dec 2026 · S196's build scripts moved to `studio/engine/examples/` · 25 Dec 2026 · first version · status: **pilot** · owner: the founder (the making job and the agent propose changes, each with a change notice)

**One line:** no cuts. We follow one ₹ leaf through a round opening into a new hand-painted world each time the story turns.

First film: S196 "PF se ₹2,083 gayab?". Not the house look: `madhubani` stays the default until a paired test says otherwise (`visuals/TESTS.md`).

## The look, rule by rule

**The story comes first.** Each world has one job; a world with no job is cut. An art style is never the reason for a reel.

| Job | World | Light |
|---|---|---|
| The fear, in his own life | Madhubani | warm sunset, his document drawn large |
| The fear grows, and the joke | a storm in Indian folk style | cold blue |
| The truth underneath | a glowing blueprint | cyan lines on navy; the answer in gold |
| The relief | the blueprint painted over in gold | gold |
| One more case (optional) | another art form, such as a miniature painting | its own |

**Characters.** Kalu and Chinki are the kit's `Dog` with the `mad` filter, never redrawn. In the blueprint only their colour changes (a CSS colour filter). They keep the same place and size when the gold wave paints them back.

**Falls.** 20 to 30 frames each, through an opening that belongs to the scene: a torn hole, a whirlpool, a leaf. At most 6 in a reel. No line of speech that carries a number is spoken during a fall.

**Drill-down.** The number is shown inside the thing itself (a column opens, a pipe fills), not only on a card.

**Plates.** Painted locally, free. Nothing that copies a known artwork: the first storm looked like Hokusai's Great Wave and was replaced.

**Upload copy.** The falls need bits: encode in two passes, close to 10 MB.

## Where the parts are (studio)

`studio/engine/production/render/popup/src/films/S196.jsx`: `Dive` (the fall), `Paint`, `Rush`, `Hero` (the leaf) and the worlds. Copy it for a new film. Plate prompts: `studio/engine/examples/S196/paint.py`. The blueprint is the painting's own ink lines: `studio/making/LEAF1/prep.py`.

## Checklist for a finished reel

- [ ] Every rule in `visuals/SHOW.md` holds (dogs unchanged, ₹ leaves as money, Nana's voice, the fixed ending, no text over faces).
- [ ] Every world does a job in the story, and he could retell the journey.
- [ ] No square edge or empty strip shows during a fall.
- [ ] Blueprint and painting line up exactly.
- [ ] Every number is readable at phone size in the upload copy.

## Changes

| Date | Change | Because |
|---|---|---|
| 25 Dec 2026 | First version | The founder approved the look in chat after S196 (24 and 25 Dec 2026) |
