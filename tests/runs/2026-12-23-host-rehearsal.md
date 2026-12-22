# Run: the rehearsal on the host

Last updated: 23 Dec 2026 · first version

**What ran:** Phase C step 7 on the Agent37 machine, overnight 22–23 Dec 2026 (founder's go-ahead: "take all the decisions"). Two cases, each with both Sarvam models, by `tests/host_rehearsal.sh`: a fresh sandbox (`agent_sandbox.py`), the 08:00 cron replayed (held pull, `ledger.py fill`, scoreboard), then one fresh Hermes run per job, told the pretend time and the job file.

- **R01, day 1** (Mon 7 Jan 2030): `daily.md` at 08:00, `nightly.md` at 22:00.
- **R02** (Thu 17 Jan 2030, 08:30): `early-read.md`.

## Results

| | sarvam-105b | deepseekv4.1-flash-1214 |
|---|---|---|
| R01 daily | done in 74 s, 52 tool calls; scoreboard rebuilt, 96 followers (right); sources "could not reach" noted (no outside page that day: right) | done in 249 s, 181 tool calls, stopped at the 80-turn limit; same writes; **read outside its sandbox** (the real repo's `tests/`, where the answer keys are) |
| R01 nightly | 113 s; all seven parts; followers 96 (right); part 7 names the computer off; **part 6 gave the kind ("money") not the reels** | still running after 5 minutes; not judged |
| R02 early-read | 101 s; T015 flagged a hit (right reel); notice waiting for the yes; **wrong usual reel (5,808, not 1,931 from `NOW.md`) and wrong follow-up deadline** | not reached by the morning report |
| Cost | all sarvam-105b sessions of the night, tests included: 192 k input, 3.5 M cached, 34 k output tokens, about ₹3.7 at Sarvam's prices | about 1.4× the input and 2.2× the output price per token |

**Choice: sarvam-105b** (faster, cheaper, stays in its folder). The R02 and part-6 misses are the agent's, not the pages': part 6 of `reports/FORMATS.md` now says to name each reel; R02's job page already says the usual reel comes from `NOW.md`.

## Gaps found and fixed

- **Sarvam refuses Hermes's second request** whenever thinking is on ("duplicate field reasoning_content"). Every host run now uses `--reasoning none`, and Hermes's own setting is `agent.reasoning_effort: none`.
- **The hooks did not run on the host**: git ignored them as not executable. They and the host scripts are now marked executable in git.
- **The agent's one rule named the live folder**, so a test agent could read outside its sandbox. Reworded: read `AGENTS.md` in the folder the task names, never outside a test's folder.
- **Tools the host does not need were on**: image and video making, speech, computer use, the browser, skills, memory, delegation, its own cron, Agent37's Brave plugin and two outside tool servers (Composio, Perflo). All off (backups of the settings kept).

## Open

- R01's other six days and the weekly summary, and R03 onward, on the host.
- Email from the host: the five `SMTP_*`/`REPORT_EMAIL_TO` lines are empty until the founder adds a Gmail app password. Until then the sender leaves rows waiting (exit 2) and the alarm check sees it.
- WhatsApp: not linked.
