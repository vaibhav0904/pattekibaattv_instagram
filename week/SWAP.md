# The swap rule

Last updated: 23 Dec 2026 · a slot an old booked reel holds (review 7) · while he is away (case R60) · 22 Dec 2026 · the host moves slots, posting schedules (case R41) · a bump may take a reel with no yes yet · empty slots take approved reels only

## Trending reels

1. **A trending reel bumps an evergreen reel.** The bumped reel goes back on the shelf and is posted later.
2. **If nothing trends, nothing happens.** Nobody has to decide to release a slot.
3. **At most two bumps a week** (Monday to Sunday).
4. **48 hours.** If the reel cannot be made, approved and posted within 48 hours of passing the gate, it is dropped.
5. **Which reel is bumped:** among the slots from the founder's yes until the 48-hour deadline, the evergreen reel with the **lowest topic score**, whether or not it has his yes yet. (Founder, 21 Dec 2026; "whether or not" confirmed 22 Dec: "Yes, keep the rule".)
6. **What cannot be bumped:** a follow-up to a hit, or either half of a running look pair.

The founder's yes on the trending reel is also the yes for the swap.

## Follow-ups to a hit

- A reel at **3 times the usual reel** at its 48-hour read is a hit (`agent/jobs/early-read.md`).
- Its follow-up is posted within **48 hours of the flag.**
- It takes the earliest slot it is ready for, whatever that slot's kind. The reel it displaces goes to the shelf. This does not count as a trending bump, and it does not change the split, which moves only at the Monday review (`PLAN.md`).

## When a slot holds an old booked reel

The old system booked 23 reels in Business Suite for 23 Dec 2026 to 3 Jan 2027 (`data/old_booked.csv`). Each holds its slot like any scheduled reel and counts toward the two a day.

- A reel that would take such a slot (a follow-up, a trending reel, a replacement for one rated archive) is put there on the week page as usual, noted "replaces old booked <film>".
- **The booked reel moves only after the founder's `DRAFT <film>` at the desk**, one per slot (founder, 23 Dec 2026: build the replacement first, then each swap with his yes). Then posting moves it to Business Suite's Drafts, never deletes it, and schedules the new reel in the same run.
- Without a DRAFT, the new reel waits and the booked reel posts. A DRAFT with no replacement ready moves nothing.

## When two urgent things want the same slot

1. A follow-up to a hit takes the earliest slot first.
2. Then the trending reel takes its slot by rule 5.
3. Then evergreen.

## When a slot loses its reel

If a reel fails a check, is refused, or is not ready, its slot is filled from the shelf: **the highest-scored approved reel of the same kind** (with a yes at the desk). (Founder, 21 Dec 2026.) If the shelf has none of that kind, the highest-scored reel of any kind, and the founder is told.

- **The host only moves the reel on the week page** (and `week/SHELF.md`), and sends a change notice. It never sets a reel's status to `scheduled`: that comes only from the computer's `scheduled` event, once posting has scheduled it in Business Suite (`agent/local/posting.md`).
- **With no approved reel on the shelf**, the slot is marked empty on the week page and the change notice says so.
- **A reel that lost its slot for want of a yes** stays on the shelf. A later yes makes it an approved shelf reel, which takes the next slot that loses its reel or that the Monday plan gives it (Claude's choice, 22 Dec 2026, for the founder's check).

## While the founder is away (`AWAY <from> TO <to>` at the desk; REQ-92)

- **Only reels he approved before he left, and that are already scheduled, post in those days.** A reel whose yes did not come before he left takes no slot.
- **An approved shelf reel fills an empty slot only if it was scheduled before he left.** Otherwise it stays on the shelf, even with his yes.
- **Every other slot in the away days is marked "empty: away"** on the week page, with no change notice for each (one summary waits for his return).
- **No trending reel and no follow-up is made** while he is away: the daily and early-read jobs write no make request.
- **What waited is queued, not sent:** each reel passed over, each empty slot, each trending candidate not made, and each change notice that needs his yes (`outbox.py notice` queues it itself), goes in one row on the `ping` channel (`_tools/outbox.py add --kind update --channel ping`), written in plain words (`reports/PLAIN.md`). No ping is sent on an away day (`_tools/outbox.py ping` holds it); the first ping on the day he is back carries them all as one summary.
