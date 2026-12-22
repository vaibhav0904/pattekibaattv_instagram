# Report formats

Last updated: 23 Dec 2026 · nightly part 6 names each slot's reel (host rehearsal: the agent wrote only the kind) · the learning-health line in the weekly summary (REQ-61) · part 3: 'moved' only for a status change; a freak reel is worth watching (batch 4) · first version, from the build plan · owner: the founder

Each report is sent on the founder's chat channel and saved here, so the record survives the chat.

## The nightly update

About 10 PM. Short enough to read on a phone. Saved as `daily/<date>.md`. Always these seven parts, in this order; a part with nothing says "nothing".

1. **Today's reels:** what was posted, with first numbers.
2. **The page:** followers now, change today, pace against the next milestone.
3. **Reels that crossed a mark today:** a 48-hour read, a 7-day verdict, a 28-day check, a hit flag. Say "moved" only when a belief's status changed; a reel only added under a belief is "added under P-xx (still <status>)". A reel far above usual on any number that counts for a dropped belief is **worth watching, not a change**.
4. **What the agent did today:** numbers pulled, topics added or dropped, anything rewritten.
5. **What it needs from you:** approvals waiting, each with a one-line reason.
6. **Tomorrow:** the two slots (noon and 6 PM) and, for each, the reel in it by its film number and title from the week page (for example "12:00 S191 · Salary day"), or "empty" with why. A kind alone ("money") is not enough.
7. **What failed:** a pull that did not run, a source it could not read, the computer being off, anything found and not followed. A failure is never left out.

## The weekly summary

Monday morning, after the review. Saved as `weekly/<year>-W<nn>.md`. Seven parts:

1. Followers gained, against the week before and against the milestone.
2. The best and worst reel, each with the reason from its verdict.
3. Followers per reel by kind, viewer and look.
4. Beliefs that moved, and which way.
5. Slot changes made by the fixed rules.
6. The tests running, what they showed, and the test proposed next.
7. Decisions waiting for you.

The first weekly summary after a monthly review adds one line under part 6: the month's learning health (forecast error beside last month, and any measure worse; `agent/jobs/monthly.md`).

## The change notice

Sent at once, not saved for the night, whenever the agent rewrites a page, moves a belief, changes a score or a rank outside the daily re-rank, moves a slot, drops a topic, or proposes a rule change.

```
CHANGE · <date time>
Page: <path>
Before: <what it was>
After: <what it is now>
Because: <the reels or evidence>
Status: done | waiting for your yes
```

Routine re-ranking of the topic bank is summed up in the nightly update instead.

Every notice is also one line in `CHANGES.md`:

`<date time> | <page> | <before> → <after> | <because> | done or waiting`
