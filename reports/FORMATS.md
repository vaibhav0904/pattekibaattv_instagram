# Report formats

Last updated: 24 Dec 2026 · the nightly update is drafted and checked by a script (`_tools/nightly.py`) · 23 Dec 2026 · a make request's notice: "To be made", no yes asked before the reel exists (review 12) · every report follows `PLAIN.md`; the reel numbers have their own morning email; the change notice says what to do (founder: the messages were too short to understand) · nightly part 6 names each slot's reel (host rehearsal: the agent wrote only the kind) · the learning-health line in the weekly summary (REQ-61) · part 3: 'moved' only for a status change; a freak reel is worth watching (batch 4) · first version, from the build plan · owner: the founder

Each report is sent on the founder's chat channel and saved here, so the record survives the chat. Every report is written the way `PLAIN.md` says: it stands alone, in plain words, names each reel by its number and title, says what each number is compared to, and ends with what he must do.

## The morning reel email

After the 08:00 numbers, written by `_tools/reel_report.py` (a script: every number is counted, none is written by the AI). The page (followers, change in a day and a week, all views), then each reel of the last 7 days in full (views, change since the last numbers, against a normal reel's first week in words, the share who swiped away, the average watch, likes, comments, shares, saves, the link), then the 7 days before in one line each, then a short summing-up. It needs nothing from him.

## The nightly update

About 10 PM. Short enough to read on a phone. Saved as `daily/<date>.md`. Always these seven parts, in this order; a part with nothing says so.

A script counts every fact in it and writes the draft (`_tools/nightly.py`); the agent only adds lines to parts 3, 4 and 7, and nothing goes out before the script's check passes. Job notes and a page's own history line are never in it. Its first line starts "Needs your decision:" when something waits, and its last line says what he must do; the two and part 5 always agree.

1. **Today's reels:** what was posted, by number and title, with first numbers and what they are compared to. The full numbers are in the morning reel email; this part says what changed since.
2. **The page:** followers now, change today, pace against the next milestone.
3. **Reels that crossed a mark today:** a 48-hour read, a 7-day verdict, a 28-day check, a hit flag. Say "moved" only when a belief's status changed; a reel only added under a belief is "added under P-xx (still <status>)". A reel far above usual on any number that counts for a dropped belief is **worth watching, not a change**.
4. **What the agent did today:** numbers pulled, topics added or dropped, anything rewritten.
5. **What it needs from you:** each decision waiting, with what it is, the choices and what each leads to, the deadline, what happens if he does nothing, and how to answer (`PLAIN.md`). If nothing: "Nothing needs your decision."
6. **Tomorrow:** the two slots (noon and 6 PM) under the right weekday and date and, for each, the reel in it by its film number and title from the week page (for example "12:00 S191 · Salary day"), or "empty" with why. A kind alone ("money") is not enough.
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

Written by `_tools/outbox.py notice` from the agent's plain sentences (before, after, because, an optional "why it matters", the page) and the status, in the four parts of `PLAIN.md`:

```
Changed: <after>            (or "Needs your decision: <after>"; or "To be made: <after>" for a reel still to be made)

What happened: <after> (before: <before>). Changed on <day, time>; written in <page>.
Why it matters: <one plain sentence>
What it is based on: <the reels and numbers that caused it, each compared in words>
What you need to do: nothing, it is done (and how to undo it) | your yes is needed, and how to give it | nothing yet: it is made, then offered for your yes (a make request, `--status request`; never "type YES" before the reel exists)
```

Routine re-ranking of the topic bank is summed up in the nightly update instead.

Every notice is also one line in `CHANGES.md`:

`<date time> | <page> | <before> → <after> | <because> | done or waiting`
