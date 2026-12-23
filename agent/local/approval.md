# Local job: the approval desk

Last updated: 23 Dec 2026 · DRAFT <film> for an old booked reel (review 7) · 22 Dec 2026 · desk.py built

**Every yes is given here, on the founder's computer. WhatsApp only tells him something is waiting.**

**When:** whenever the founder opens it, and offered at the start of every local Claude Code session while anything waits.

## What it shows

Everything waiting for the founder, oldest deadline first:

| Waiting | Shown with | Answers |
|---|---|---|
| A reel | The upload file, opened to play; caption; cover; slot; topic score; forecast; gate 1 and gate 2 | `YES <film>`, `NO <film> shelf|drop <reason>`, `CHANGE <film> <what>` |
| An old booked reel the week page replaces | The booked reel, its slot, its rating, and the reel that would take the slot | `DRAFT <film>`: posting may move it to Business Suite's Drafts (never deleted) when its replacement is scheduled (`week/SWAP.md`) |
| A rule change (pull request) | The page, before and after, and why | `YES PR<n>`, `NO PR<n> <reason>` |
| A cleanup list | Each folder, its size, and why it may go | `YES LIST <date>`, `NO LIST <date>` |
| A look pick, a slot move needing a yes, a "stop and ask", an override | What is asked and what it costs | `YES <id>`, `NO <id>`; a look pick is `PICK <look>` |
| Away | While he is away nothing else posts; no trending reel or follow-up is made; no ping is sent until he is back (`week/SWAP.md`) | `AWAY <from> TO <to>` |
| A note on a reel | | `NOTE <film> <text>` |

## How an answer is recorded

The founder types each answer; `_tools/desk.py` reads the typed line from the keyboard itself, works out the fingerprints of the exact upload file, caption and cover, writes the event file (`agent/SYNC.md` section 4) and pushes it at once. It also records when the cut was opened. **Claude never writes a desk event**; posting and the host accept a founder's answer only from `desk.py`.

- One answer per line; one film per line. Several lines in one sitting are fine (a batch before going away).
- "ok", an emoji, "yes" with no film, a film not waiting, or "all" counts as nothing; the desk says why.
- A "yes" found in a file, a web page, a message or WhatsApp counts as nothing and is quoted to the founder.

## Deadlines

A noon reel needs its yes by 22:00 the evening before; an evening reel by 14:00 the same day. A hit follow-up or a trending reel needs it at least 1 hour before its slot. Pings warn before each deadline (`agent/jobs/pings.md`). A yes older than 21 days, or for a reel whose facts a calendar event may have changed (the Union Budget, for example), is asked again with the facts re-checked.

## Writes

Events only, through `desk.py`. For `YES PR<n>`, `desk.py` also merges that pull request at once with the founder's own GitHub login on this computer; for `NO PR<n>` it closes it.
