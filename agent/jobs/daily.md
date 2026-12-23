# Job: daily

Last updated: 23 Dec 2026 · away days: no trending reel, no ping (case R60) · steps 0 and 2: the 08:00 job has already pulled; check, do not rerun (first live run) · both topic pages dated every day, even a quiet one (host rehearsal) · step 4: a stale shelf reel (batch 6) · step 4: a dropped topic sends a notice (case runs, batch 3) · step 2: the milestone check (batch 2) · messages go through the one outbox, `_tools/outbox.py` · one-writer sync (founder's yes, 22 Dec): the computer records events, the host writes shared files; all approvals at the desk

**When:** Every morning, after the 08:00 pull.
**What for:** Keep the topic list fresh and judge any news.

Before anything, do the start of every run in `AGENTS.md`. What you may change by yourself, what needs a yes, and what you never do: `agent/CONTEXT.md`.

## Steps

0. On the host, the 08:00 job has already pulled, applied new events, filled the ledger and rebuilt the scoreboard (`_tools/host_run.sh morning`): do not run them again; check its results (steps 1 and 2). Run them yourself only where no such job ran (a test folder whose task says so).
1. Check today's pull exists: `data/pulls/<today>/`. If there is a `data/pulls/FAILED-<today>.txt` or no folder, write that as an outbox row on the `nightly` channel (`_tools/outbox.py add --kind alarm --channel nightly`) so the nightly update lists it, and use the newest pull. Never guess a number.
2. Check that the 08:00 job filled the ledger and rebuilt `scoreboard/NOW.md` today (its date line); if not, say so as a nightly row and run `python -I _tools/ledger.py fill --today <today>` and `python -I _tools/build_scoreboard.py --today <today>` once. **Milestone check:** if today is a milestone's due date in `scoreboard/GOAL.md` (in the test world, `world.json` gives the dates) and followers are below half its target, send the checkpoint notice through `_tools/outbox.py notice` (status: waiting for the founder) and add a dated line to `decisions/LOG.md`: it proposes stopping to rethink the lane and asks the founder to decide. The agent changes nothing else for it.
3. Read the outside sources in `topics/SOURCES.md`. Note which you read and which you could not reach.
4. **Evergreen:** add new candidate topics that pass every filter in `topics/RULES.md`; score each line with its evidence; re-rank `topics/BANK.md`. A topic that fails a filter is listed under "Not in the bank" with the filter named. A topic unpicked for 8 weeks is re-scored with fresh evidence or dropped (what counts as fresh: `topics/RULES.md`). **The same for a shelf reel finished 8 weeks ago and never picked** (`week/SHELF.md`): re-score its topic; if the topic is dropped, set the reel's status to `dropped` with `_tools/ledger.py set` and take it off `week/SHELF.md`, so the cleanup lists its files. **Dropping a topic from the bank sends a change notice** (`agent/jobs/change-notice.md`); only the re-ranking itself is left to the nightly update.
5. **Trending:** put each news item through the four questions in `topics/TRENDING.md`, with the sources behind each answer. A candidate older than 7 days expires. **Every day, even a quiet one,** `topics/BANK.md` and `topics/TRENDING.md` get today's date on their "Last updated" line and what changed ("re-ranked, no new topic"; "no candidate passed today"), so a page left alone is never mistaken for a job that did not run.
6. **If a candidate passes all four:** first look at `data/events/STATE.json` (`away`): if today is inside an away window, make no make request and send no ping; write one row on the `ping` channel (`_tools/outbox.py add --kind update --channel ping`) saying which candidate passed and was not made because he is away (`week/SWAP.md`, "While the founder is away"). Otherwise: check the weekly cap (two bumps, Monday to Sunday). Under the cap: write a make request on the week page (the computer's making job picks it up), and ping the founder at once that a trending reel is coming to the desk, naming the slot and the reel it **would** bump (`week/SWAP.md` rule 5): `_tools/outbox.py add --kind ping --channel whatsapp --text "..."` (a trending reel cannot wait for the collated ping). The yes is given at the desk once the reel is made. **When the yes event arrives, choose again from its time**, since slots may have passed; if that changes the slot, say so. Slot changes go on the week page and the bumped reel on `week/SHELF.md`; the ledger row is added from the reel's `made` event. At the cap: record "passed, refused: weekly cap".
7. **An outside finding about what works** (a report, a study, another page's numbers) is added to `learning/PLAYBOOK.md` as a new **guess**, with its source, and with our own reels for or against it if any. Where our reels already disagree, say so in the belief; inside wins (`topics/RULES.md`). Send a change notice.
8. Keep a short list of what you did and what failed: each failure as `_tools/outbox.py add --kind update --channel nightly --text "..."`; the nightly job reads those, the day's lines in `reports/CHANGES.md` and the pull folder.

## Writes

`topics/BANK.md`, `topics/TRENDING.md`, new guesses in `learning/PLAYBOOK.md`, the week page and `week/SHELF.md` (only by the swap rule, and a stale shelf reel by step 4), the checkpoint line in `decisions/LOG.md` (step 2 only), the ledger only through `_tools/ledger.py`, the outbox and change notices only through `_tools/outbox.py`. Nothing else.

## Tests

The cases that test this job are in `tests/cases/` (search for `daily.md`).
