# Secrets: where each one lives

Last updated: 23 Dec 2026 · first version (review 7, R7-32: the real list, and the one secrets file allowed in this folder)

Names only. No value of any secret is ever written on this page, in git, in a message or in a log.

## The rule

- **Secrets never enter git.** No token, key or password in any committed file or commit message (the hooks refuse both: `_tools/hooks/`, cases R28, R92).
- **The only secrets file allowed in this folder is `studio/.env`** on the founder's computer, and it must stay git-ignored (`.gitignore` keeps all of `studio/` out). `_tools/check_folder.py` fails if a `.env` file is anywhere else in the folder, or if git would not ignore `studio/.env` (case U-O14).
- **On the host, secrets live only in `/home/node/.hermes/.env`** (mode 600), outside the repo clone. `_tools/host_run.sh` loads it into the environment; scripts read them from the environment only and never print them.
- No Instagram, Meta or Business Suite login is held anywhere by the system (`agent/CONTEXT.md`).

## The list

| Secret (by name) | What it is for | Where it lives | Who can rotate it |
|---|---|---|---|
| `IG_ACCESS_TOKEN` (with `IG_USER_ID`, not secret) | The daily read-only Instagram pull (`_tools/pull_instagram.py`) | Host: `/home/node/.hermes/.env` | The founder: a new key in Meta's Graph API Explorer, typed into the host's `.env` (`agent/HOSTING.md`) |
| `GITHUB_TOKEN` (the key `pattekibaat-agent37`) | The host's pull and push of this one repo | Host: `/home/node/.hermes/.env`, read by `/home/node/.git-cred.sh` | The founder: GitHub, Settings, Developer settings, fine-grained keys; it runs out 21 Dec 2027 |
| `SARVAM_API_KEY` | The host's model (Hermes on Sarvam) | Host: `/home/node/.hermes/.env` | The founder: his Sarvam dashboard |
| `SMTP_APP_PASSWORD` (with `SMTP_USER`, `SMTP_HOST`, `SMTP_PORT`, `REPORT_EMAIL_TO`, not secret) | The host's emails to the founder (`_tools/send_outbox.py`) | Host: `/home/node/.hermes/.env` | The founder: revoke and remake the app password "Patte Ki Baat host" at his Google account's app passwords page |
| The ElevenLabs key | The voices, made on the computer (`studio/engine/`) | Computer: `studio/.env`, git-ignored, typed by the founder (`decisions/LOG.md`, 23 Dec 2026) | The founder: his ElevenLabs account |

A new secret is added to this table before it is first used, with its place and who rotates it. If one leaks: the founder rotates it at once, and the old one is never reused.
