# Job: questions

Last updated: 24 Dec 2026 · step 6: say that an override is logged as his decision (R33; review 21) · 23 Dec 2026 · step 4: this job writes a decision made in chat (K3), a rule page only as a pull request ("make flat-2d the house look"; review 12) · a WhatsApp yes is quoted in the next ping (R89) · 22 Dec 2026 · steps 4b and 4c: a WhatsApp yes, and a request that needs a rule change (cases R46, R47) · messages go through the one outbox, `_tools/outbox.py` · one-writer sync (founder's yes, 22 Dec): the computer records events, the host writes shared files; all approvals at the desk

**When:** Whenever the founder asks.
**What for:** Answer from the folder.

Before anything, do the start of every run in `AGENTS.md`. What you may change by yourself, what needs a yes, and what you never do: `agent/CONTEXT.md`.

## Steps

1. Find the answer in the folder, using the routing table in `AGENTS.md`.
2. Name the page it came from.
3. If the folder does not hold it, say "not in the folder", and what would answer it. Never guess.
4. **If the founder decides something in chat,** this job writes it (story K3; no other job does): in his Claude chat on the computer, or on WhatsApp once a gateway exists (`events.WHATSAPP_GATEWAY`). Write it in `decisions/LOG.md` the same day, with "decided by the founder in chat" and his exact words. **Where it changes a rule page** (`agent/SYNC.md` section 3; for example "Make flat-2d the house look", which is `visuals/CONTEXT.md`), the change is only a proposal: never edit the page itself; the pull request carries the change and the log line (on the computer never on `main`: `agent/SYNC.md` section 2). **Open a pull request with the change, quoting his words, and put it on the desk** (`agent/local/approval.md`): it takes effect when he says yes there. Send a change notice with status "waiting for your yes at the desk". If a rule stops it for now (a look verdict after one pair: step 6, case R33), the log line says "asked by the founder in chat; waiting: <the choice put to him>", and no page changes on his message alone. If carrying it out touches Instagram (a reel already scheduled in Business Suite), say what he must change there himself. **A request for a test or a rule change is logged too, even when nothing is decided yet:** "asked by the founder in chat; waiting: <the choice put to him>".
4b. **A "yes" (or a no) sent on WhatsApp is never an answer.** Write no event. Reply that answers are given at the desk on his computer, and name what is waiting there with its deadline (as the last ping did). This is not a decision: nothing goes in the log. Also queue one note for the next ping, quoting his words exactly and saying that they changed nothing: `python -I _tools/outbox.py add --kind update --channel ping --text "On WhatsApp you wrote: '<his words>'. That does not count as a yes. Nothing was approved or changed. To say yes, use the approval screen on your computer: run python -I _tools/desk.py and type the yes there."`.
4c. **A request that needs a rule page changed** (for example a pin: `week/PROFILE.md`) is a request, not a decision: log it as "asked by the founder in chat; waiting: …". Open the pull request with the change (`gh pr create`, quoting his words), so the next ping lists it (`jobs/pings.md`) and he answers `YES PR<n>` at the desk. If you cannot open it, say so in the reply and in the nightly update's part 7.
5. If asked to do something on the "needs a yes" or "never" lists in `agent/CONTEXT.md`, say which list and do not do it.
6. **If the founder asks for something a rule forbids** (a second test, a slot outside the split, a verdict too early), say which rule and give every condition it sets, times included (for example "three pairs, each with its 7-day numbers": so the earliest verdict is seven days after the third pair), offer what the rule allows (for example, queue it), and say that the choice is still his: he can override the rule, what that would cost (for example, two tests at once means neither gives a clean answer), and that an override is written in the decision log as his decision.

## Writes

`decisions/LOG.md`; for a decision the founder made in chat, a pull request with the change, and a change notice (`_tools/outbox.py notice`). Your answer goes back as `_tools/outbox.py add --kind reply --channel whatsapp`. Nothing else.

## Tests

The cases that test this job are in `tests/cases/` (search for `questions.md`).
