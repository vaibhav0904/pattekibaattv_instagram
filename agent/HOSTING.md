# Hosting on Agent37

Last updated: 22 Dec 2026 · the two dates the alarm check reads (cases R66, R67) · no browser on the host: insights are read on the computer (founder, 22 Dec) · the chat link sends from the one outbox · first version: a plan, nothing is set up yet (build Phase C) · owner: the founder

**No secrets on this page, ever.** Tokens and logins live only in Agent37's private settings, entered by the founder.

## The setup (Phase C, each step needs the founder's yes)

1. **Check first,** and write the answers here: the sandbox can pull from and push to a private GitHub repo; secrets are private; cron runs on the chosen plan (the free plan sleeps after 15 minutes idle); Hermes reads `AGENTS.md` from the repo, and its own memory and skill-writing can be limited; which sources in `topics/SOURCES.md` it can read. **Plan: Basic (chat), no browser** (founder, 22 Dec 2026: the browser tasks stay on his computer; his Agent37 balance is about $96). Each cost is still proposed with its price at the desk before it starts (`decisions/PRD.md` REQ-109).
2. **The founder** creates the sandbox and enters the Instagram token (`IG_ACCESS_TOKEN`, `IG_USER_ID`) and a GitHub key limited to this one repo. Beside them go two dates, which are not secrets, for the alarm check: `IG_TOKEN_EXPIRES_ON` (when the token runs out) and `IG_API_RETIRES_ON` (when Meta retires the API version the pull uses, from Meta's changelog). The alarm warns 10 days and 90 days before.
3. Clone `vaibhav0904/pattekibaattv_instagram` (private), then run `git config core.hooksPath _tools/hooks` once so every push is checked; cron each morning at 08:00: `pull_instagram.py`, then `ledger.py fill`, then `build_scoreboard.py`.
4. **Hermes:** its memory holds one line, "read AGENTS.md in the repo before anything". It writes no skills of its own for this project. Schedule the jobs in `agent/jobs/`.
5. Connect the founder's chat channel. The chat link sends every row that `python -I _tools/outbox.py unsent` lists, and records each in `reports/sent.csv`; nothing else sends. Send a test nightly update, weekly summary and change notice that way.
6. **No insights login on the host** (founder, 22 Dec 2026). The Monday and Thursday insights reading stays on the founder's computer (`agent/local/hand-reading.md`); the host only applies the files it pushes (`agent/jobs/readings.md`). Check once that a reading pushed from the computer reaches the ledger by the host's next run.
7. **The rehearsal again, on the host,** in a sandbox copy, before any live job is switched on.

**Fallback:** if Hermes does not follow the folder reliably, the same sandbox runs Claude Code on cron. The folder does not change.

## Answers found

From Agent37's own pages (agent37.com/personal, /pricing, /docs), read 22 Dec 2026. "Not stated" means the pages do not say; each is checked by hand on the sandbox itself.

| Question | Answer | Checked on |
|---|---|---|
| Plan | Basic $3.99 a month: 1 vCPU, 4 GB memory, 8 GB disk, messaging apps, **"Bring your own API keys"** and $1 a month of AI credits. Plus $9.99 adds free models; Pro $29.99 adds a browser | pages, 22 Dec 2026 |
| **The AI that does the thinking** | **Not included on Basic.** The agent's jobs need a model key the founder brings (for example an Anthropic key), paid by use, or the Plus plan's free models. A cost, so it waits for his yes with a price | pages, 22 Dec 2026 |
| Sleep and cron | "On paid plans, your agent stays up between scheduled jobs"; agents can be given "a cron schedule" and run unattended. The free plan sleeps after 15 minutes | pages, 22 Dec 2026 |
| Agents | Hermes, OpenClaw, Claude Code, Codex, OpenCode, Grok | pages, 22 Dec 2026 |
| Git and a private repo | git, Python 3 and a web terminal are in the base image; pushing to a private repo with a token is not stated (to check on the sandbox) | pages, 22 Dec 2026 |
| Secrets | provider keys live in a config file on the sandbox's own disk, which survives restarts; "your files and keys live inside your container" | pages, 22 Dec 2026 |
| Chat | WhatsApp, Telegram, Discord, Slack on Basic and above, through his own accounts; whether it may message first outside WhatsApp's 24-hour window is not stated (if not: email, founder 22 Dec). Email sending is not stated beyond a Gmail add-on | pages, 22 Dec 2026 |
| Disk | files are kept across sleep and restarts; 8 GB on Basic | pages, 22 Dec 2026 |
| Hermes memory and skills | limiting its memory or skill-writing, and reading `AGENTS.md` first, are not stated (to check; the fallback is Claude Code on cron) | pages, 22 Dec 2026 |
