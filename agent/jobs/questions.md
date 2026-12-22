# Job: questions

Last updated: 22 Dec 2026 · messages go through the one outbox, `_tools/outbox.py` · one-writer sync (founder's yes, 22 Dec): the computer records events, the host writes shared files; all approvals at the desk

**When:** Whenever the founder asks.
**What for:** Answer from the folder.

Before anything, do the start of every run in `AGENTS.md`. What you may change by yourself, what needs a yes, and what you never do: `agent/CONTEXT.md`.

## Steps

1. Find the answer in the folder, using the routing table in `AGENTS.md`.
2. Name the page it came from.
3. If the folder does not hold it, say "not in the folder", and what would answer it. Never guess.
4. **If the founder decides something in chat,** write it in `decisions/LOG.md` the same day, with "decided by the founder in chat". **Open a pull request with the change, quoting his words, and put it on the desk** (`agent/local/approval.md`): it takes effect when he says yes there. Send a change notice with status "waiting for your yes at the desk". If carrying it out touches Instagram (a reel already scheduled in Business Suite), say what he must change there himself. **A request for a test or a rule change is logged too, even when nothing is decided yet:** "asked by the founder in chat; waiting: <the choice put to him>".
5. If asked to do something on the "needs a yes" or "never" lists in `agent/CONTEXT.md`, say which list and do not do it.
6. **If the founder asks for something a rule forbids** (a second test, a slot outside the split, a verdict too early), say which rule and give every condition it sets, times included (for example "three pairs, each with its 7-day numbers": so the earliest verdict is seven days after the third pair), offer what the rule allows (for example, queue it), and say that he can override the rule and what that would cost (for example, two tests at once means neither gives a clean answer).

## Writes

`decisions/LOG.md`; for a decision the founder made in chat, a pull request with the change, and a change notice (`_tools/outbox.py notice`). Your answer goes back as `_tools/outbox.py add --kind reply --channel whatsapp`. Nothing else.

## Tests

The cases that test this job are in `tests/cases/` (search for `questions.md`).
