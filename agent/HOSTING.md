# Hosting on Agent37

Last updated: 22 Dec 2026 · no browser on the host: insights are read on the computer (founder, 22 Dec) · the chat link sends from the one outbox · first version: a plan, nothing is set up yet (build Phase C) · owner: the founder

**No secrets on this page, ever.** Tokens and logins live only in Agent37's private settings, entered by the founder.

## The setup (Phase C, each step needs the founder's yes)

1. **Check first,** and write the answers here: the sandbox can pull from and push to a private GitHub repo; secrets are private; cron runs on the chosen plan (the free plan sleeps after 15 minutes idle); Hermes reads `AGENTS.md` from the repo, and its own memory and skill-writing can be limited; which sources in `topics/SOURCES.md` it can read. **Plan: Basic (chat), no browser** (founder, 22 Dec 2026: the browser tasks stay on his computer; his Agent37 balance is about $96). Each cost is still proposed with its price at the desk before it starts (`decisions/PRD.md` REQ-109).
2. **The founder** creates the sandbox and enters the Instagram token (`IG_ACCESS_TOKEN`, `IG_USER_ID`) and a GitHub key limited to this one repo.
3. Clone `vaibhav0904/pattekibaattv_instagram` (private), then run `git config core.hooksPath _tools/hooks` once so every push is checked; cron each morning at 08:00: `pull_instagram.py`, then `ledger.py fill`, then `build_scoreboard.py`.
4. **Hermes:** its memory holds one line, "read AGENTS.md in the repo before anything". It writes no skills of its own for this project. Schedule the jobs in `agent/jobs/`.
5. Connect the founder's chat channel. The chat link sends every row that `python -I _tools/outbox.py unsent` lists, and records each in `reports/sent.csv`; nothing else sends. Send a test nightly update, weekly summary and change notice that way.
6. **No insights login on the host** (founder, 22 Dec 2026). The Monday and Thursday insights reading stays on the founder's computer (`agent/local/hand-reading.md`); the host only applies the files it pushes (`agent/jobs/readings.md`). Check once that a reading pushed from the computer reaches the ledger by the host's next run.
7. **The rehearsal again, on the host,** in a sandbox copy, before any live job is switched on.

**Fallback:** if Hermes does not follow the folder reliably, the same sandbox runs Claude Code on cron. The folder does not change.

## Answers found

| Question | Answer | Checked on |
|---|---|---|
| | Nothing checked yet | |
